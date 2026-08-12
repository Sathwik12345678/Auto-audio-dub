from pathlib import Path
import yt_dlp
from .utils import safe_name


def download_video(url: str, output_dir: Path, logger):
    output_dir.mkdir(parents=True, exist_ok=True)
    opts = {
        'format': 'bv*+ba/b',
        'merge_output_format': 'mp4',
        'outtmpl': str(output_dir / '%(title)s.%(ext)s'),
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
    }
    logger.info('Downloading YouTube video')
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        path = Path(ydl.prepare_filename(info))
        if path.suffix.lower() != '.mp4':
            mp4 = path.with_suffix('.mp4')
            if mp4.exists(): path = mp4
    if not path.exists():
        candidates = list(output_dir.glob('*'))
        if not candidates:
            raise FileNotFoundError('yt-dlp completed but no video file was found')
        path = max(candidates, key=lambda p: p.stat().st_mtime)
    logger.info('Downloaded: %s', path.name)
    return path, info
