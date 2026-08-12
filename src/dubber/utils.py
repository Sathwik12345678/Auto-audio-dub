from pathlib import Path
import shutil, subprocess, time
from datetime import timedelta


def command_exists(name: str) -> bool:
    return shutil.which(name) is not None


def run_cmd(cmd, *, capture=False):
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def format_seconds(seconds: float) -> str:
    return str(timedelta(seconds=int(seconds)))


def safe_name(name: str) -> str:
    cleaned = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in name)
    return cleaned.strip('._') or 'dubbed_video'


def timed(fn):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        return result, time.perf_counter() - start
    return wrapper
