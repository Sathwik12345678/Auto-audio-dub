from dataclasses import dataclass, asdict
from pathlib import Path
import json, shutil, time, uuid
from .config import Settings
from .downloader import download_video
from .audio import extract_audio, replace_audio, get_duration
from .transcriber import Transcriber
from .translator import Translator
from .tts import Synthesizer
from .utils import format_seconds, safe_name

@dataclass
class PipelineResult:
    job_id: str
    source_video: str
    output_video: str
    source_language: str
    processing_seconds: float
    processing_time: str
    transcript_file: str
    translation_file: str

class DubbingPipeline:
    def __init__(self, settings: Settings, logger, progress=None):
        self.s = settings
        self.logger = logger
        self.progress = progress or (lambda *_: None)
        self.s.ensure_dirs()

    def _step(self, n, total, message):
        self.progress(n, total, message)
        self.logger.info('[%d/%d] %s', n, total, message)

    def run(self, url: str):
        job_id = uuid.uuid4().hex[:10]
        work = self.s.temp_dir / job_id
        work.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        try:
            self._step(1, 6, 'Downloading video...')
            video, info = download_video(url, work, self.logger)
            title = safe_name(info.get('title', 'dubbed_video'))
            self._step(2, 6, 'Extracting audio...')
            audio = extract_audio(video, work / 'source_audio.wav', self.logger)
            self._step(3, 6, f"Transcribing speech with Whisper ({self.s.whisper_model})...")
            transcriber = Transcriber(self.s.whisper_model, self.logger)
            transcript = transcriber.transcribe(audio)
            source_lang = transcript.get('language', 'unknown')
            transcript_file = work / 'transcript.txt'
            transcriber.save_segments(transcript, transcript_file)
            text = transcript.get('text', '').strip()
            if not text:
                raise RuntimeError('Whisper returned an empty transcript.')
            self._step(4, 6, f'Translating {source_lang} → English...')
            translator = Translator(self.logger, self.s.indic_model, self.s.nllb_model)
            english = translator.translate(text, source_lang)
            translation_file = work / 'english_translation.txt'
            translator.save(english, translation_file)
            self._step(5, 6, 'Generating natural English speech...')
            tts = Synthesizer(self.s.tts_voice, self.s.tts_rate, self.s.tts_pitch, self.logger)
            english_audio = tts.synthesize(english, work / 'english_audio.mp3')
            self._step(6, 6, 'Replacing original audio and exporting MP4...')
            output = self.s.output_dir / f'{title}_EN_DUBBED.mp4'
            replace_audio(video, english_audio, output, self.logger)
            elapsed = time.perf_counter() - started
            result = PipelineResult(job_id, str(video), str(output), source_lang, elapsed, format_seconds(elapsed), str(transcript_file), str(translation_file))
            (work / 'result.json').write_text(json.dumps(asdict(result), indent=2), encoding='utf-8')
            self.logger.info('Completed in %s', result.processing_time)
            if not self.s.keep_temp:
                shutil.rmtree(work, ignore_errors=True)
            return result
        except Exception:
            self.logger.exception('Pipeline failed')
            raise
