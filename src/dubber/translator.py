from pathlib import Path
import re

class TranslationError(RuntimeError):
    pass


def _split_text(text, max_chars=700):
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= max_chars:
        return [text] if text else []
    sentences = re.split(r'(?<=[.!?।])\s+', text)
    chunks, cur = [], ''
    for s in sentences:
        if len(cur) + len(s) + 1 <= max_chars:
            cur = (cur + ' ' + s).strip()
        else:
            if cur: chunks.append(cur)
            cur = s
    if cur: chunks.append(cur)
    return chunks

class Translator:
    def __init__(self, logger=None, indic_model='ai4bharat/indictrans2-indic-en-dist-200M', nllb_model='facebook/nllb-200-distilled-600M'):
        self.logger = logger
        self.indic_model_name = indic_model
        self.nllb_model_name = nllb_model
        self._indic = None
        self._nllb = None

    def translate(self, text: str, source_language: str):
        if source_language.startswith('en'):
            return text
        lang = source_language.lower().split('-')[0]
        from .config import SUPPORTED_INDIC
        if lang in SUPPORTED_INDIC:
            try:
                return self._translate_indic(text, SUPPORTED_INDIC[lang])
            except (ImportError, ModuleNotFoundError) as exc:
                if self.logger: self.logger.warning('IndicTransToolkit is unavailable; using NLLB fallback (%s)', exc)
            except Exception as exc:
                if self.logger: self.logger.warning('IndicTrans2 failed (%s); trying NLLB fallback', exc)
        return self._translate_nllb(text, lang)

    def _load_indic(self):
        if self._indic: return
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        from IndicTransToolkit.processor import IndicProcessor
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        dtype = torch.float16 if device == 'cuda' else torch.float32
        tokenizer = AutoTokenizer.from_pretrained(self.indic_model_name, trust_remote_code=True)
        model = AutoModelForSeq2SeqLM.from_pretrained(self.indic_model_name, trust_remote_code=True, torch_dtype=dtype)
        model = model.to(device)
        self._indic = (model, tokenizer, IndicProcessor(inference=True), device)

    def _translate_indic(self, text, src_lang):
        self._load_indic()
        import torch
        model, tokenizer, processor, device = self._indic
        outputs = []
        for chunk in _split_text(text):
            batch = processor.preprocess_batch([chunk], src_lang=src_lang, tgt_lang='eng_Latn')
            inputs = tokenizer(batch, padding='longest', truncation=True, max_length=512, return_tensors='pt').to(device)
            with torch.no_grad():
                generated = model.generate(**inputs, max_length=512, num_beams=5, num_return_sequences=1)
            decoded = tokenizer.batch_decode(generated, skip_special_tokens=True)
            outputs.extend(processor.postprocess_batch(decoded, lang='eng_Latn'))
        return ' '.join(outputs).strip()

    def _load_nllb(self):
        if self._nllb: return
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        tokenizer = AutoTokenizer.from_pretrained(self.nllb_model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(self.nllb_model_name)
        model = model.to(device)
        self._nllb = (model, tokenizer, device)

    def _translate_nllb(self, text, source_language):
        from .config import NLLB_LANG
        if source_language not in NLLB_LANG:
            raise TranslationError(f'No configured translation model for source language: {source_language}. Supported common languages: {sorted(NLLB_LANG)}')
        self._load_nllb()
        import torch
        model, tokenizer, device = self._nllb
        src = NLLB_LANG[source_language]
        tokenizer.src_lang = src
        results = []
        for chunk in _split_text(text):
            inputs = tokenizer(chunk, return_tensors='pt', padding=True, truncation=True, max_length=512).to(device)
            with torch.no_grad():
                generated = model.generate(**inputs, forced_bos_token_id=tokenizer.convert_tokens_to_ids('eng_Latn'), max_length=512, num_beams=4)
            results.append(tokenizer.batch_decode(generated, skip_special_tokens=True)[0])
        return ' '.join(results).strip()

    @staticmethod
    def save(text: str, path: Path):
        path.write_text(text, encoding='utf-8')
