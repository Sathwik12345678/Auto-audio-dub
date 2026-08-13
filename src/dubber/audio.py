from pathlib import Path
import subprocess
from .utils import command_exists


def check_ffmpeg():
    if not command_exists('ffmpeg'):
        raise RuntimeError('FFmpeg was not found on PATH. Install FFmpeg and restart the terminal.')


def _run_ffmpeg(cmd, logger=None, action='FFmpeg'):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or 'Unknown FFmpeg error').strip()
        if logger:
            logger.error('%s failed: %s', action, detail)
        raise RuntimeError(f'{action} failed: {detail}')


def extract_audio(video: Path, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    logger.info('Extracting mono 16 kHz WAV audio')
    _run_ffmpeg([
        'ffmpeg', '-y', '-i', str(video), '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', str(output)
    ], logger, 'Audio extraction')
    return output


def get_duration(path: Path) -> float:
    check_ffmpeg()
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', str(path)
    ], check=True, capture_output=True, text=True)
    return float(result.stdout.strip())


def fit_audio_to_duration(audio: Path, target_duration: float, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    audio_duration = get_duration(audio)
    if audio_duration <= 0:
        raise RuntimeError(f'Generated audio has zero duration: {audio}')
    if abs(audio_duration - target_duration) <= 0.25:
        logger.info('Dubbed audio already matches video duration (%.2fs)', target_duration)
        _run_ffmpeg(['ffmpeg', '-y', '-i', str(audio), '-c:a', 'pcm_s16le', '-ar', '24000', '-ac', '1', str(output)], logger, 'Audio conversion')
        return output
    tempo = audio_duration / target_duration
    filters = []
    remaining = tempo
    while remaining < 0.5:
        filters.append('atempo=0.5')
        remaining /= 0.5
    while remaining > 2.0:
        filters.append('atempo=2.0')
        remaining /= 2.0
    filters.append(f'atempo={remaining:.6f}')
    filter_chain = ','.join(filters) + f',apad=pad_dur={target_duration},atrim=0:{target_duration}'
    logger.info('Stretching dubbed audio from %.2fs to %.2fs', audio_duration, target_duration)
    _run_ffmpeg([
        'ffmpeg', '-y', '-i', str(audio), '-af', filter_chain, '-ar', '24000', '-ac', '1', str(output)
    ], logger, 'Audio stretch')
    return output


def assemble_dubbed_audio(timeline, total_duration: float, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    if not timeline:
        raise RuntimeError('No dubbed audio clips to assemble.')
    if len(timeline) == 1:
        start, clip = timeline[0]
        delay_ms = max(int(start * 1000), 0)
        logger.info('Placing single dubbed clip at %.2fs and padding to %.2fs', start, total_duration)
        _run_ffmpeg([
            'ffmpeg', '-y', '-i', str(clip),
            '-af', f'adelay={delay_ms}|{delay_ms},apad=pad_dur={total_duration},atrim=0:{total_duration}',
            '-ar', '24000', '-ac', '1', str(output)
        ], logger, 'Timeline assembly')
        return output
    inputs = []
    filter_parts = []
    for index, (start, clip) in enumerate(timeline):
        inputs.extend(['-i', str(clip)])
        delay_ms = max(int(start * 1000), 0)
        filter_parts.append(f'[{index}:a]adelay={delay_ms}|{delay_ms}[a{index}]')
    mix_inputs = ''.join(f'[a{i}]' for i in range(len(timeline)))
    filter_parts.append(
        f'{mix_inputs}amix=inputs={len(timeline)}:duration=longest:dropout_transition=0:normalize=0,'
        f'apad=pad_dur={total_duration},atrim=0:{total_duration}[out]'
    )
    cmd = ['ffmpeg', '-y', *inputs, '-filter_complex', ';'.join(filter_parts), '-map', '[out]', '-ar', '24000', '-ac', '1', str(output)]
    logger.info('Assembling %d dubbed clips across %.2fs timeline', len(timeline), total_duration)
    _run_ffmpeg(cmd, logger, 'Timeline assembly')
    return output


def replace_audio(video: Path, audio: Path, output: Path, logger):
    check_ffmpeg()
    output.parent.mkdir(parents=True, exist_ok=True)
    video_duration = get_duration(video)
    audio_duration = get_duration(audio)
    if audio_duration <= 0:
        raise RuntimeError('Dubbed audio track is empty; cannot mux into video.')
    working_audio = audio
    if audio_duration + 0.25 < video_duration:
        logger.info('Dubbed audio (%.2fs) is shorter than video (%.2fs); padding to full length', audio_duration, video_duration)
        padded = output.parent / f'{output.stem}_padded.wav'
        fit_audio_to_duration(audio, video_duration, padded, logger)
        working_audio = padded
    elif audio_duration > video_duration + 0.25:
        logger.info('Trimming dubbed audio from %.2fs to match video %.2fs', audio_duration, video_duration)
        trimmed = output.parent / f'{output.stem}_trimmed.wav'
        _run_ffmpeg([
            'ffmpeg', '-y', '-i', str(audio), '-t', str(video_duration), '-ar', '24000', '-ac', '1', str(trimmed)
        ], logger, 'Audio trim')
        working_audio = trimmed
    logger.info('Muxing English audio without re-encoding video')
    _run_ffmpeg([
        'ffmpeg', '-y', '-i', str(video), '-i', str(working_audio),
        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
        '-shortest', str(output)
    ], logger, 'Audio mux')
    return output
