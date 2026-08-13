from pathlib import Path
import shutil, subprocess, time
from datetime import timedelta


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def run_cmd(cmd, *, capture=False):
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def format_seconds(seconds: float) -> str:
    return str(timedelta(seconds=int(seconds)))


def format_media_duration(seconds: float) -> str:
    total = int(round(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f'{hours}:{minutes:02d}:{secs:02d}'
    return f'{minutes}:{secs:02d}'


def format_processing_minutes(seconds: float) -> str:
    minutes = int(round(seconds / 60))
    if minutes < 1:
        return 'less than 1 minute'
    return f'{minutes} minute{"s" if minutes != 1 else ""}'


def safe_name(name: str) -> str:
    cleaned = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in name)
    return cleaned.strip('._') or 'dubbed_video'


def timed(fn):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        return result, time.perf_counter() - start
    return wrapper
