import argparse
import sys
from pathlib import Path

# Add src directory to path so dubber package can be imported
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dubber.config import Settings
from dubber.logger import get_logger
from dubber.pipeline import DubbingPipeline


def main():
    parser = argparse.ArgumentParser(description='Automated YouTube Video Dubbing → English')
    parser.add_argument('url', nargs='?', help='YouTube video URL')
    parser.add_argument('--whisper', default=None, help='Whisper model: tiny/base/small/medium/large')
    parser.add_argument('--voice', default=None, help='edge-tts English voice')
    parser.add_argument('--keep-temp', action='store_true', help='Keep intermediate files')
    args = parser.parse_args()
    url = args.url or input('Paste YouTube URL: ').strip()
    if not url:
        raise SystemExit('A YouTube URL is required.')
    s = Settings()
    if args.whisper: s.whisper_model = args.whisper
    if args.voice: s.tts_voice = args.voice
    if args.keep_temp: s.keep_temp = True
    logger = get_logger(s.log_dir)
    print('\n' + '='*62)
    print('        AUTOMATED VIDEO DUBBING SYSTEM')
    print('='*62 + '\n')
    def progress(step, total, msg):
        print(f'[{step}/{total}] {msg}')
    result = DubbingPipeline(s, logger, progress).run(url)
    print('\n' + '='*62)
    print('DUBBING COMPLETE')
    print('='*62)
    print(f'Output : {result.output_video}')
    print(f'Language: {result.source_language}')
    print(f'Time   : {result.processing_time}')
    print('='*62)

if __name__ == '__main__':
    main()
