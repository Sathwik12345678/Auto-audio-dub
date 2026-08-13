from dataclasses import dataclass
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[2]

@dataclass
class Settings:
    root: Path = ROOT
    input_dir: Path = ROOT / 'input'
    output_dir: Path = ROOT / 'output'
    temp_dir: Path = ROOT / 'temp'
    log_dir: Path = ROOT / 'logs'
    whisper_model: str = os.getenv('WHISPER_MODEL', 'small')
    indic_model: str = os.getenv('INDIC_MODEL', 'ai4bharat/indictrans2-indic-en-dist-200M')
    nllb_model: str = os.getenv('NLLB_MODEL', 'facebook/nllb-200-distilled-600M')
    tts_voice: str = os.getenv('TTS_VOICE', 'en-US-AndrewMultilingualNeural')
    tts_rate: str = os.getenv('TTS_RATE', '+0%')
    tts_pitch: str = os.getenv('TTS_PITCH', '+0Hz')
    keep_temp: bool = os.getenv('KEEP_TEMP', '0') == '1'

    def ensure_dirs(self):
        for p in (self.input_dir, self.output_dir, self.temp_dir, self.log_dir, self.root / 'demo'):
            p.mkdir(parents=True, exist_ok=True)

SUPPORTED_INDIC = {
    'asm': 'asm_Beng', 'as': 'asm_Beng', 'ben': 'ben_Beng', 'bn': 'ben_Beng',
    'brx': 'brx_Deva', 'doi': 'doi_Deva', 'gom': 'gom_Deva', 'gu': 'guj_Gujr',
    'guj': 'guj_Gujr', 'hi': 'hin_Deva', 'hin': 'hin_Deva', 'kn': 'kan_Knda',
    'kan': 'kan_Knda', 'ks': 'kas_Deva', 'mai': 'mai_Deva', 'ml': 'mal_Mlym',
    'mlt': 'mal_Mlym', 'mr': 'mar_Deva', 'mar': 'mar_Deva', 'mni': 'mni_Beng',
    'ne': 'npi_Deva', 'npi': 'npi_Deva', 'or': 'ory_Orya', 'ori': 'ory_Orya',
    'pa': 'pan_Guru', 'pan': 'pan_Guru', 'sa': 'san_Deva', 'sat': 'sat_Olck',
    'sd': 'snd_Arab', 'ta': 'tam_Taml', 'te': 'tel_Telu', 'tel': 'tel_Telu',
    'ur': 'urd_Arab'
}

NLLB_LANG = {
    'en': 'eng_Latn', 'de': 'deu_Latn', 'fr': 'fra_Latn', 'es': 'spa_Latn',
    'it': 'ita_Latn', 'pt': 'por_Latn', 'ru': 'rus_Cyrl', 'ja': 'jpn_Jpan',
    'ko': 'kor_Hang', 'zh': 'zho_Hans', 'ar': 'arb_Arab', 'tr': 'tur_Latn',
    'nl': 'nld_Latn', 'pl': 'pol_Latn', 'uk': 'ukr_Cyrl', 'vi': 'vie_Latn',
    'th': 'tha_Thai', 'id': 'ind_Latn', 'ms': 'zsm_Latn', 'sw': 'swh_Latn',
    'he': 'heb_Hebr',
    # Indic languages (NLLB-200 fallback support for Windows compatibility)
    'hi': 'hin_Deva', 'hin': 'hin_Deva', 'te': 'tel_Telu', 'tel': 'tel_Telu',
    'ta': 'tam_Taml', 'tam': 'tam_Taml', 'kn': 'kan_Knda', 'kan': 'kan_Knda',
    'ml': 'mal_Mlym', 'mlt': 'mal_Mlym', 'mr': 'mar_Deva', 'mar': 'mar_Deva',
    'gu': 'guj_Gujr', 'guj': 'guj_Gujr', 'bn': 'ben_Beng', 'ben': 'ben_Beng',
    'pa': 'pan_Guru', 'pan': 'pan_Guru', 'ur': 'urd_Arab', 'ne': 'npi_Deva'
}
