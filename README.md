# DubForge — Automated Video Dubbing System

**DubForge** is an end-to-end Python pipeline that downloads a YouTube video, transcribes its speech, translates it to natural English, synthesizes English narration, and exports a final English-dubbed MP4 — while preserving the original video quality.

Built for the **Idealabs Digital Automated Video Dubbing** assignment, with a production-style architecture, CLI and web UI, and detailed run summaries for evaluation evidence.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [How It Works](#how-it-works)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Sample Output](#sample-output)
- [Architecture Decisions](#architecture-decisions)
- [Troubleshooting](#troubleshooting)
- [Assignment Evidence](#assignment-evidence)
- [License](#license)

---

## Features

- **YouTube ingestion** — paste any public video URL and download automatically
- **Multilingual ASR** — Whisper transcribes speech and detects the source language
- **Smart translation** — IndicTrans2 for Indic languages, NLLB-200 fallback for German, Spanish, French, and more
- **Natural English TTS** — Microsoft Edge neural voices via `edge-tts` (no API key required)
- **Segment-aware dubbing** — aligns English speech to Whisper timestamps when segments are available
- **Lossless video mux** — FFmpeg copies the original video stream (`-c:v copy`) for fast, quality-preserving output
- **Dual interfaces** — command-line (`main.py`) and Streamlit web UI (`app.py`)
- **Run summaries** — prints source URL, durations, output path, and processing time on completion

---

## Tech Stack

| Layer | Technology | Role |
|---|---|---|
| Language | **Python 3.10 / 3.11** | Core application runtime |
| Video download | **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** | Fetch YouTube source video |
| Media processing | **[FFmpeg](https://ffmpeg.org/)** + ffprobe | Audio extraction, duration probing, final mux |
| Speech-to-text | **[OpenAI Whisper](https://github.com/openai/whisper)** | Transcription + language detection |
| Translation | **[IndicTrans2](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M)** (Indic) | Hindi, Tamil, Telugu, and other Indic → English |
| Translation fallback | **[NLLB-200](https://huggingface.co/facebook/nllb-200-distilled-600M)** | Spanish, German, French, Japanese, and more |
| ML runtime | **[PyTorch](https://pytorch.org/)** + **[Transformers](https://huggingface.co/docs/transformers)** | Model inference |
| Text-to-speech | **[edge-tts](https://github.com/rany2/edge-tts)** | Neural English voice synthesis |
| Web UI | **[Streamlit](https://streamlit.io/)** | Browser-based dubbing interface |

---

## How It Works

```
YouTube URL
    │
    ▼
 yt-dlp ──► Download MP4
    │
    ▼
 FFmpeg ──► Extract mono 16 kHz WAV
    │
    ▼
 Whisper ──► Transcript + detected language
    │
    ▼
 IndicTrans2 / NLLB-200 ──► English text
    │
    ▼
 Edge TTS ──► English speech (segment-timed or full-track)
    │
    ▼
 FFmpeg ──► Replace audio, copy video stream
    │
    ▼
 output/<title>_EN_DUBBED.mp4
```

For a detailed diagram, see [`ARCHITECTURE.md`](ARCHITECTURE.md).

---

## Prerequisites

Install these **before** setting up the Python environment:

| Requirement | Notes |
|---|---|
| **Python 3.10 or 3.11** | [python.org](https://www.python.org/downloads/) — check **"Add Python to PATH"** during install |
| **FFmpeg + ffprobe** | Must be available on system PATH. [Install guide](https://ffmpeg.org/download.html) |
| **Git** | Optional, for cloning the repository |
| **8 GB+ RAM** | Recommended for Whisper `small` and translation models |
| **Internet connection** | Required for YouTube downloads, model weights, and Edge TTS |

Verify FFmpeg after installation:

```powershell
ffmpeg -version
ffprobe -version
```

---

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Sathwik12345678/Auto-audio-dub.git
cd Auto-audio-dub
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
```

### 3. Install Python dependencies

```powershell
pip install -r requirements.txt
```

> **Note:** First run downloads Whisper, NLLB, and (on Linux) IndicTrans2 model weights automatically. This can take several minutes depending on your connection.

### 4. Verify the setup

```powershell
python verify_setup.py
```

This checks imports, FFmpeg, and core pipeline modules.

---

## Quick Start

### Option A — Command line (recommended for long runs)

```powershell
python main.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

Or use the Windows helper script:

```powershell
.\run_windows.bat "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

### Option B — Web UI

```powershell
streamlit run app.py
```

Open **http://localhost:8501**, paste a YouTube URL, choose a Whisper model, and click **Start dubbing**.

### First test recommendation

Start with a **2–5 minute** public video to confirm the full pipeline before running the required 30-minute or 2-hour assignment tests.

---

## Usage

### CLI options

```powershell
python main.py [URL] [OPTIONS]
```

| Option | Description | Default |
|---|---|---|
| `URL` | YouTube video URL (prompted if omitted) | — |
| `--whisper` | Whisper model: `tiny`, `base`, `small`, `medium`, `large` | `small` |
| `--voice` | Edge TTS English voice name | `en-US-AndrewMultilingualNeural` |
| `--keep-temp` | Keep intermediate files in `temp/<job_id>/` | off |

**Examples:**

```powershell
# Spanish video with default settings
python main.py "https://www.youtube.com/watch?v=abc123"

# Faster dev run with tiny Whisper
python main.py "https://www.youtube.com/watch?v=abc123" --whisper tiny

# Keep transcript and translation files for debugging
python main.py "https://www.youtube.com/watch?v=abc123" --keep-temp
```

### Translation routing

| Source language | Engine used |
|---|---|
| English | Skipped (already English) |
| Indic (Hindi, Tamil, Telugu, …) | IndicTrans2 on Linux; NLLB-200 on Windows |
| Non-Indic (Spanish, German, French, …) | NLLB-200 |

---

## Configuration

Copy `.env.example` to `.env` to override defaults without editing code:

```powershell
copy .env.example .env
```

| Variable | Default | Description |
|---|---|---|
| `WHISPER_MODEL` | `small` | Whisper model size |
| `INDIC_MODEL` | `ai4bharat/indictrans2-indic-en-dist-200M` | IndicTrans2 checkpoint |
| `NLLB_MODEL` | `facebook/nllb-200-distilled-600M` | NLLB fallback model |
| `TTS_VOICE` | `en-US-AndrewMultilingualNeural` | Edge TTS voice |
| `TTS_RATE` | `+0%` | Speech rate adjustment |
| `TTS_PITCH` | `+0Hz` | Pitch adjustment |
| `KEEP_TEMP` | `0` | Set to `1` to retain temp files |

---

## Project Structure

```
automated-video-dubbing/
├── main.py                  # CLI entry point
├── app.py                   # Streamlit web UI
├── verify_setup.py          # Dependency & FFmpeg checker
├── requirements.txt         # Python dependencies
├── run_windows.bat          # One-click Windows CLI runner
├── run_ui.bat               # One-click Streamlit launcher
├── src/dubber/
│   ├── pipeline.py          # Orchestrates the 6-step dubbing pipeline
│   ├── downloader.py        # yt-dlp YouTube download
│   ├── audio.py             # FFmpeg extract / mux / duration
│   ├── transcriber.py       # Whisper ASR
│   ├── translator.py        # IndicTrans2 + NLLB translation
│   ├── tts.py               # Edge TTS synthesis
│   ├── config.py            # Settings and language maps
│   └── utils.py             # Helpers and formatters
├── output/                  # Final dubbed MP4 files
├── temp/                    # Per-job intermediate files (optional)
├── logs/                    # pipeline.log
└── ARCHITECTURE.md          # Detailed system diagram
```

---

## Sample Output

When dubbing completes, the CLI prints a summary like this:

```
==============================================================
DUBBING COMPLETE
Source video     : https://www.youtube.com/watch?v=...
Source duration  : 30:45
Output           : E:\automated-video-dubbing\output\Spanish_Conversation_EN_DUBBED.mp4
Output duration  : 30:45
Processing time  : 45 minutes
Language         : es
==============================================================
```

Final videos are saved to:

```
output/<video_title>_EN_DUBBED.mp4
```

Logs are written to `logs/pipeline.log`.

---

## Architecture Decisions

| Decision | Rationale |
|---|---|
| **Whisper** | Single model handles cross-language ASR and automatic language detection |
| **IndicTrans2** | Assignment-recommended engine for Indian-language → English translation |
| **NLLB-200 fallback** | Covers German, French, Spanish, and other non-Indic languages; also used on Windows where IndicTransToolkit is unavailable |
| **Edge TTS** | High-quality neural English speech with no paid API key |
| **FFmpeg stream copy** | Preserves original video quality and avoids slow re-encoding |

### Known limitation

The pipeline produces a natural English neural voice. It does **not** clone the original speaker's voice identity. Voice cloning and multi-speaker diarization are left as stretch goals per the assignment brief.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `FFmpeg was not found on PATH` | Install FFmpeg, restart the terminal, run `ffmpeg -version` |
| Slow processing on CPU | Use `--whisper tiny` or `--whisper base` for development |
| Hugging Face model download fails | Accept model terms on Hugging Face; run `huggingface-cli login` if prompted |
| Edge TTS fails | Check internet connection and retry |
| Empty transcript | Source video may have no speech; try a different video |
| Out of memory | Use a smaller Whisper model (`tiny` / `base`) |

Run the diagnostic script for a full check:

```powershell
python verify_setup.py
```

---

## Assignment Evidence

For evaluation, record results for the required test runs:

| Test | Source video | Dubbed output | Processing time |
|---|---|---|---|
| ~30 min | _add YouTube link_ | _add output path_ | _from completion summary_ |
| ~2 hours | _add YouTube link_ | _add output path_ | _from completion summary_ |

Also prepare a **2-minute walkthrough** covering architecture, a live run, the dubbed output, and key technical decisions.

---

## License

See [`LICENSE`](LICENSE) for details.

---

**Repository:** [github.com/Sathwik12345678/Auto-audio-dub](https://github.com/Sathwik12345678/Auto-audio-dub)
