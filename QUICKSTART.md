# 🎬 QUICK START GUIDE - DubForge

**Status**: ✅ READY TO USE  
**Test**: All systems verified and working  

---

## 📍 TL;DR - Run It Now

### Option A: Interactive CLI (Simplest)
```powershell
cd e:\automated-video-dubbing
python main.py
# Follow the prompt to paste YouTube URL
```

### Option B: Direct Command
```powershell
cd e:\automated-video-dubbing
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Option C: Web Interface (Most Visual)
```powershell
cd e:\automated-video-dubbing
streamlit run app.py
# Opens http://localhost:8501 automatically
```

---

## ⚙️ Settings to Try

```powershell
# Fastest (tiny model, ~5 min transcription time)
python main.py "URL" --whisper tiny

# Balanced (small model, ~15 min, RECOMMENDED)
python main.py "URL" --whisper small

# Best quality (medium model, ~30 min, requires 16GB+ RAM)
python main.py "URL" --whisper medium

# Different voice
python main.py "URL" --voice en-GB-RyanMultilingualNeural

# Keep intermediate files for debugging
python main.py "URL" --keep-temp
```

---

## 🎥 What Happens

**For a 30-minute video:**
1. Download from YouTube: ~5 min
2. Transcribe to text: ~20 min  
3. Translate to English: ~5 min
4. Generate speech: ~10 min
5. Replace audio: ~2 min
6. **Total: ~42 minutes**

**Output**: `output/VIDEO_NAME_EN_DUBBED.mp4` (same quality as original)

---

## ✅ Verification

Check everything is working:
```powershell
cd e:\automated-video-dubbing
python verify_setup.py
```

Should show: `✅ ALL CHECKS PASSED`

---

## 📝 Testing Videos to Try

Public YouTube videos for testing (short videos work best):
- Any short clip (2-5 min) to test first
- Then try longer videos once you're confident

**Command template:**
```powershell
python main.py "https://www.youtube.com/watch?v=PASTE_VIDEO_ID_HERE"
```

---

## 📂 Where Are Results?

- **Dubbed videos**: `output/` folder
- **Processing logs**: `logs/pipeline.log`
- **Temp files**: `temp/` folder (auto-deleted unless `--keep-temp`)

---

## 🆘 Issues?

### "FFmpeg not found"
→ Install from: https://ffmpeg.org/download.html  
→ Or run: `ffmpeg -version` to test

### "Module not found"  
→ Run: `pip install -r requirements.txt`

### "Out of memory"
→ Use smaller Whisper model: `--whisper tiny`

### "Very slow"
→ Use `--whisper tiny` or `base`  
→ Or get a GPU (CUDA automatically detected)

---

## 📖 More Info

- Full guide: `COMPLETE_SETUP_GUIDE.md`
- Project summary: `PROJECT_COMPLETION_SUMMARY.md`
- Architecture: `ARCHITECTURE.md`
- Documentation: `README.md`

---

## 🎉 That's It!

Pick one command above and start dubbing videos! 🚀

```powershell
# The easiest way:
cd e:\automated-video-dubbing
python main.py
```

Paste a YouTube URL when prompted and watch the magic happen! ✨
