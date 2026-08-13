from pathlib import Path
import asyncio
import concurrent.futures
import edge_tts
import os
import re
import subprocess

MAX_TTS_CHARS = 900


def _split_for_tts(text: str, max_chars: int = MAX_TTS_CHARS) -> list[str]:
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r'(?<=[.!?।])\s+', text)
    chunks, current = [], ''
    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= max_chars:
            current = (current + ' ' + sentence).strip()
        else:
            if current:
                chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    return chunks


class Synthesizer:
    def __init__(self, voice='en-US-AndrewMultilingualNeural', rate='+0%', pitch='+0Hz', logger=None):
        self.voice = voice
        self.rate = rate
        self.pitch = pitch
        self.logger = logger

    async def _save(self, text, output):
        communicate = edge_tts.Communicate(text, voice=self.voice, rate=self.rate, pitch=self.pitch)
        await communicate.save(str(output))
        if not os.path.exists(output):
            raise RuntimeError(f'Edge TTS failed to create audio file: {output}')
        if os.path.getsize(output) == 0:
            raise RuntimeError(f'Edge TTS created empty audio file: {output}')
        if self.logger:
            self.logger.info('Audio synthesis completed: %s bytes', os.path.getsize(output))

    def _run_async(self, text, output):
        if os.name == 'nt':
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self._save(text, output))
        finally:
            loop.close()

    def synthesize(self, text: str, output: Path):
        text = text.strip()
        if not text:
            raise RuntimeError('Cannot synthesize empty text.')
        if self.logger:
            self.logger.info('Synthesizing English speech with %s', self.voice)
            self.logger.info('Text to synthesize: %s characters', len(text))
        output.parent.mkdir(parents=True, exist_ok=True)
        chunks = _split_for_tts(text)
        if len(chunks) == 1:
            try:
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                    pool.submit(self._run_async, chunks[0], output).result()
            except Exception as exc:
                if self.logger:
                    self.logger.error('Synthesis error: %s', exc)
                raise RuntimeError(f'Failed to synthesize audio: {exc}') from exc
            if self.logger:
                self.logger.info('Synthesize complete: %s', output)
            return output
        chunk_dir = output.parent / 'tts_chunks'
        chunk_dir.mkdir(parents=True, exist_ok=True)
        chunk_files = []
        for index, chunk in enumerate(chunks):
            chunk_path = chunk_dir / f'chunk_{index:04d}.mp3'
            if self.logger:
                self.logger.info('Synthesizing chunk %d/%d (%d chars)', index + 1, len(chunks), len(chunk))
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(self._run_async, chunk, chunk_path).result()
            chunk_files.append(chunk_path)
        self._concat_mp3(chunk_files, output)
        if self.logger:
            self.logger.info('Synthesize complete: %s (%d chunks)', output, len(chunks))
        return output

    def _concat_mp3(self, files: list[Path], output: Path):
        list_file = output.parent / 'tts_concat.txt'
        list_file.write_text('\n'.join(f"file '{path.as_posix()}'" for path in files), encoding='utf-8')
        subprocess.run([
            'ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', str(list_file),
            '-c', 'copy', str(output)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def synthesize_segments(self, segments, translate_fn, work_dir: Path):
        timeline = []
        for index, segment in enumerate(segments):
            source_text = segment.get('text', '').strip()
            if not source_text:
                continue
            translated = translate_fn(source_text).strip()
            if not translated:
                continue
            clip_path = work_dir / f'seg_{index:04d}.mp3'
            self.synthesize(translated, clip_path)
            timeline.append((float(segment['start']), clip_path))
        if not timeline:
            raise RuntimeError('No speech segments were synthesized.')
        if self.logger:
            self.logger.info('Synthesized %d timed speech segments', len(timeline))
        return timeline
