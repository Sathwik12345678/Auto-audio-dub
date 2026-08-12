# DubForge — Automated Video Dubbing System

A production-style Python application for the Idealabs Digital Automated Video Dubbing assignment.

## What it does

```text
YouTube URL
   ↓
yt-dlp
   ↓
Video
   ↓
FFmpeg
   ↓
Audio
   ↓
Whisper
   ↓
Source transcript + detected language
   ↓
IndicTrans2 (Indic) / NLLB-200 (common non-Indic fallback)
   ↓
Natural English text
   ↓
Edge TTS
   ↓
English speech
   ↓
FFmpeg (copy original video stream)
   ↓
Final English-dubbed MP4
```

The required assignment flow is fetch/transcribe → translate → synthesize → remix/output. The project also prints progress while it runs and supports both CLI and a simple Streamlit interface.

## Requirements

- Python 3.10/3.11 recommended
- On Windows, the cross-platform NLLB-200 path is used automatically if IndicTransToolkit is unavailable.
- FFmpeg + ffprobe installed and available on PATH
- A machine with enough RAM/disk for the selected ML models
- Internet access for YouTube downloads, model downloads, and Edge TTS

Whisper itself requires FFmpeg. The first run downloads the selected Whisper/translation model weights.

## Installation — Windows

1. Install Python 3.11.
2. Install FFmpeg and ensure `ffmpeg` and `ffprobe` work in a new terminal:

```powershell
ffmpeg -version
ffprobe -version
```

3. Open this folder and create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Run the CLI:

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

Or run the UI:

```powershell
streamlit run app.py
```

## First test

Do **not** begin with a 2-hour video. Use a 2–5 minute public video first.

Recommended sequence:

1. Download works.
2. Whisper produces text and detects the source language.
3. Translation produces natural English.
4. Edge TTS creates MP3.
5. FFmpeg creates a playable final MP4.
6. Only then run the required 30-minute and 2-hour tests.

## CLI options

```text
python main.py [URL] --whisper small --voice en-US-AndrewMultilingualNeural --keep-temp
```

Whisper choices: `tiny`, `base`, `small`, `medium`, `large`.

## Translation strategy

- English source: translation is skipped.
- Supported Indic source languages: the application attempts IndicTrans2 Indic→English distilled model when IndicTransToolkit is available.
- On Windows, IndicTransToolkit may be unavailable because its current PyPI documentation says it is not built/tested for Windows; the application automatically falls back to NLLB-200.
- Common non-Indic languages such as German/French/Spanish/Italian/Japanese/Korean/Chinese/etc. use NLLB-200.

This keeps the application aligned with the assignment recommendation while remaining practical on Windows.

## Output

Final files are written to:

```text
output/<video_title>_EN_DUBBED.mp4
```

Intermediate files are kept under `temp/<job_id>/` only when `KEEP_TEMP=1` or `--keep-temp` is used.

## Assignment evidence

For the required 30-minute and 2-hour runs, record:

| Test | Source | Dubbed output | Processing time |
|---|---|---|---|
| 30 min | add link | add link | add value |
| 2 hours | add link | add link | add value |

Also record a 2-minute walkthrough covering the architecture, a live run, the output, and your technical decisions.

## Architecture decisions

### Why Whisper?
Cross-language speech recognition and automatic language detection in one component.

### Why IndicTrans2?
The assignment explicitly recommends it for Indian-language → English translation.

### Why NLLB fallback?
The assignment describes inputs such as German and French as well as Hindi; IndicTrans2 is designed for Indic languages, so a multilingual fallback is used for common non-Indic languages.

### Why Edge TTS?
It produces natural English neural speech without requiring a paid API key.

### Why FFmpeg stream copy?
The final mux uses `-c:v copy`, preserving the original video stream rather than re-encoding the visuals.

## Important limitation

The core version generates a natural English neural voice; it does **not** clone the original speaker's identity. Multi-speaker diarization and optional voice cloning are intentionally left as stretch goals, matching the assignment's guidance.

## Troubleshooting

### FFmpeg not found
Install FFmpeg and restart the terminal so PATH is refreshed.

### Model download / Hugging Face access
The IndicTrans2 model may require accepting its Hugging Face access conditions and logging in if prompted. The model is downloaded automatically on first use.

### CPU is slow
Use `--whisper tiny` or `--whisper base` for development. For final quality, use `small` or a larger model on a capable GPU.

### TTS request fails
Edge TTS requires an internet connection. Retry with a stable connection.

## Submission checklist

- [ ] GitHub repository contains clean source code
- [ ] `requirements.txt` works from a fresh environment
- [ ] README explains architecture and decisions
- [ ] 30-minute source + dubbed output + processing time
- [ ] 2-hour source + dubbed output + processing time
- [ ] 2-minute walkthrough video
- [ ] All shared links are accessible to evaluators
