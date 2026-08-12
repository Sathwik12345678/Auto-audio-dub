#!/usr/bin/env python3
"""
DubForge - Automated Video Dubbing System
Quick Verification & Test Script

This script verifies all components are installed and working correctly.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_imports():
    """Test all critical dependencies."""
    print("Testing critical dependencies...")
    failures = []
    
    tests = [
        ("whisper", "Whisper (speech transcription)"),
        ("yt_dlp", "yt-dlp (video download)"),
        ("edge_tts", "Edge TTS (text-to-speech)"),
        ("transformers", "Transformers (translation models)"),
        ("torch", "PyTorch (deep learning)"),
        ("streamlit", "Streamlit (web UI)"),
    ]
    
    for module_name, display_name in tests:
        try:
            __import__(module_name)
            print(f"  ✓ {display_name}")
        except ImportError as e:
            print(f"  ✗ {display_name}: {e}")
            failures.append((module_name, display_name))
    
    return failures

def test_ffmpeg():
    """Test FFmpeg availability."""
    print("\nTesting FFmpeg...")
    from dubber.utils import command_exists
    
    if command_exists('ffmpeg'):
        print("  ✓ ffmpeg")
    else:
        print("  ✗ ffmpeg NOT FOUND - Please install FFmpeg")
        return False
    
    if command_exists('ffprobe'):
        print("  ✓ ffprobe")
    else:
        print("  ✗ ffprobe NOT FOUND - Please install FFmpeg")
        return False
    
    return True

def test_dubber_package():
    """Test dubber package imports."""
    print("\nTesting DubForge package modules...")
    failures = []
    
    modules = [
        ("dubber.config", "Configuration"),
        ("dubber.logger", "Logger"),
        ("dubber.downloader", "Video Downloader"),
        ("dubber.audio", "Audio Handler"),
        ("dubber.transcriber", "Transcriber"),
        ("dubber.translator", "Translator"),
        ("dubber.tts", "Text-to-Speech"),
        ("dubber.pipeline", "Pipeline Orchestrator"),
    ]
    
    for module_name, display_name in modules:
        try:
            __import__(module_name)
            print(f"  ✓ {display_name}")
        except ImportError as e:
            print(f"  ✗ {display_name}: {e}")
            failures.append((module_name, display_name))
    
    return failures

def test_configuration():
    """Test configuration setup."""
    print("\nTesting configuration...")
    try:
        from dubber.config import Settings
        settings = Settings()
        settings.ensure_dirs()
        
        print(f"  ✓ Configuration loaded")
        print(f"    - Root: {settings.root}")
        print(f"    - Output: {settings.output_dir}")
        print(f"    - Whisper Model: {settings.whisper_model}")
        print(f"    - TTS Voice: {settings.tts_voice}")
        
        return True
    except Exception as e:
        print(f"  ✗ Configuration failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 70)
    print("DubForge - Automated Video Dubbing System")
    print("Verification & Component Test")
    print("=" * 70)
    
    # Run tests
    import_failures = test_imports()
    ffmpeg_ok = test_ffmpeg()
    dubber_failures = test_dubber_package()
    config_ok = test_configuration()
    
    # Summary
    print("\n" + "=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    all_ok = not (import_failures or dubber_failures) and ffmpeg_ok and config_ok
    
    if all_ok:
        print("✅ ALL CHECKS PASSED - System is ready to use!")
        print("\nNext steps:")
        print("  1. CLI:  python main.py 'https://youtube.com/watch?v=...'")
        print("  2. Web:  streamlit run app.py")
        print("  3. Test: python main.py --help")
        return 0
    else:
        print("❌ SOME CHECKS FAILED - Please fix issues above")
        
        if import_failures:
            print(f"\nMissing imports ({len(import_failures)}):")
            for module, display in import_failures:
                print(f"  - {module}: {display}")
            print("\nFix: pip install -r requirements.txt")
        
        if dubber_failures:
            print(f"\nPackage errors ({len(dubber_failures)}):")
            for module, display in dubber_failures:
                print(f"  - {module}: {display}")
        
        if not ffmpeg_ok:
            print("\nFFmpeg missing - Download from: https://ffmpeg.org/download.html")
        
        if not config_ok:
            print("\nConfiguration error - Check paths and permissions")
        
        return 1

if __name__ == '__main__':
    sys.exit(main())
