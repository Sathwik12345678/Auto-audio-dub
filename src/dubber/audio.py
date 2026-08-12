from pathlib import Path
import subprocess
from .utils import command_exists


def check_ffmpeg():
    if not command_exists('ffmpeg'):
        raise RuntimeError('FFmpeg was not found on PATH. Install FFmpeg and restart the terminal.')


def extract_audio(video: Path, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    logger.info('Extracting mono 16 kHz WAV audio')
    subprocess.run([
        'ffmpeg', '-y', '-i', str(video), '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(output)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output


def get_duration(path: Path) -> float:
    check_ffmpeg()
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(path)
    ], check=True, capture_output=True, text=True)
    return float(result.stdout.strip())


def replace_audio(video: Path, audio: Path, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    logger.info('Muxing English audio without re-encoding video')
    subprocess.run([
        'ffmpeg', '-y', '-i', str(video), '-i', str(audio),
        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
        '-shortest', str(output)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output
