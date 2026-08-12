from pathlib import Path
import whisper

class Transcriber:
    def __init__(self, model_name='small', logger=None):
        self.logger = logger
        self.model = whisper.load_model(model_name)

    def transcribe(self, audio_path: Path):
        if self.logger: self.logger.info('Transcribing with Whisper')
        result = self.model.transcribe(str(audio_path), task='transcribe', fp16=False, verbose=False)
        return result

    def save_segments(self, result, path: Path):
        lines = []
        for s in result.get('segments', []):
            lines.append(f"[{s['start']:.2f} --> {s['end']:.2f}] {s['text'].strip()}")
        path.write_text('\n'.join(lines), encoding='utf-8')
