from dataclasses import dataclass, asdict
from pathlib import Path
import json, shutil, time, uuid
from .config import Settings
from .downloader import download_video
from .audio import extract_audio, replace_audio, get_duration, assemble_dubbed_audio, fit_audio_to_duration
from .transcriber import Transcriber
from .translator import Translator
from .tts import Synthesizer
from .utils import format_seconds, format_media_duration, format_processing_minutes, safe_name

@dataclass
class PipelineResult:
    job_id: str
    source_url: str
    source_video: str
    output_video: str
    source_language: str
    source_duration: str
    output_duration: str
    processing_seconds: float
    processing_time: str
    transcript_file: str
    translation_file: str


def format_completion_summary(result: PipelineResult) -> str:
    lines = [
        'DUBBING COMPLETE',
        f'Source video     : {result.source_url}',
        f'Source duration  : {result.source_duration}',
        f'Output           : {result.output_video}',
        f'Output duration  : {result.output_duration}',
        f'Processing time  : {format_processing_minutes(result.processing_seconds)}',
    ]
    return '\n'.join(lines)

class DubbingPipeline:
    def __init__(self, settings: Settings, logger, progress=None):
        self.s = settings
        self.logger = logger
        self.progress = progress or (lambda *_: None)
        self.s.ensure_dirs()

    def _step(self, n, total, message):
        self.progress(n, total, message)
        self.logger.info('[%d/%d] %s', n, total, message)

    def _build_dubbed_audio(self, transcript, source_lang, english, translator, tts, work, video):
        video_duration = get_duration(video)
        segments = transcript.get('segments') or []
        dubbed_wav = work / 'english_audio.wav'

        if segments:
            self.logger.info('Building timed English dub from %d Whisper segments', len(segments))
            timeline = tts.synthesize_segments(segments, lambda text: translator.translate(text, source_lang), work)
            assemble_dubbed_audio(timeline, video_duration, dubbed_wav, self.logger)
        else:
            self.logger.info('No Whisper segments found; using full translated transcript')
            english_mp3 = work / 'english_audio.mp3'
            tts.synthesize(english, english_mp3)
            fit_audio_to_duration(english_mp3, video_duration, dubbed_wav, self.logger)

        dubbed_duration = get_duration(dubbed_wav)
        if dubbed_duration <= 0:
            raise RuntimeError('Generated dubbed audio has zero duration.')
        self.logger.info('Final dubbed audio duration: %.2fs (video: %.2fs)', dubbed_duration, video_duration)
        return dubbed_wav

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
            if not english.strip():
                raise RuntimeError('Translation returned empty English text.')
            translation_file = work / 'english_translation.txt'
            translator.save(english, translation_file)
            self._step(5, 6, 'Generating natural English speech...')
            tts = Synthesizer(self.s.tts_voice, self.s.tts_rate, self.s.tts_pitch, self.logger)
            english_audio = self._build_dubbed_audio(transcript, source_lang, english, translator, tts, work, video)
            self._step(6, 6, 'Replacing original audio and exporting MP4...')
            output = self.s.output_dir / f'{title}_EN_DUBBED.mp4'
            replace_audio(video, english_audio, output, self.logger)
            elapsed = time.perf_counter() - started
            source_duration = format_media_duration(get_duration(video))
            output_duration = format_media_duration(get_duration(output))
            result = PipelineResult(
                job_id, url, str(video), str(output), source_lang,
                source_duration, output_duration, elapsed, format_seconds(elapsed),
                str(transcript_file), str(translation_file),
            )
            (work / 'result.json').write_text(json.dumps(asdict(result), indent=2), encoding='utf-8')
            self.logger.info('Completed in %s', result.processing_time)
            self.logger.info('\n%s', format_completion_summary(result))
            if not self.s.keep_temp:
                shutil.rmtree(work, ignore_errors=True)
            return result
        except Exception:
            self.logger.exception('Pipeline failed')
            raise
