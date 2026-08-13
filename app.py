from pathlib import Path
import sys
import streamlit as st

# Add src directory to path so dubber package can be imported
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dubber.config import Settings
from dubber.logger import get_logger
from dubber.pipeline import DubbingPipeline, format_completion_summary

st.set_page_config(page_title='DubForge | Video Dubbing', page_icon='🎙️', layout='wide')

st.markdown('''
<style>
.block-container {max-width: 1180px; padding-top: 2rem;}
.hero {padding: 28px 30px; border-radius: 22px; background: linear-gradient(135deg,#101827,#18243a); color:white; margin-bottom:22px;}
.hero h1 {font-size: 2.5rem; margin-bottom: 6px;}
.card {padding:18px; border:1px solid #e5e7eb; border-radius:16px; background:#fff;}
.small {color:#6b7280; font-size:.9rem;}
</style>
<div class="hero">
<h1>🎙️ DubForge</h1>
<div>Automated YouTube → English video dubbing with Whisper, IndicTrans2/NLLB, Edge TTS and FFmpeg.</div>
</div>
''', unsafe_allow_html=True)

left, right = st.columns([1.35, .65])
with left:
    st.subheader('Create a Dub')
    url = st.text_input('YouTube URL', placeholder='https://www.youtube.com/watch?v=...')
    start = st.button('🚀 Start dubbing', type='primary', use_container_width=True)
with right:
    st.subheader('Engine settings')
    whisper = st.selectbox('Whisper model', ['tiny','base','small','medium','large'], index=2)
    voice = st.text_input('English voice', 'en-US-AndrewMultilingualNeural')
    st.caption('For the assignment, start with small on CPU or medium/large on a suitable GPU.')

st.divider()
st.subheader('Pipeline')
cols = st.columns(6)
for c, text in zip(cols, ['Download','Transcribe','Translate','Synthesize','Remix','Output']):
    c.metric(text, 'Ready')

if start:
    if not url.strip():
        st.error('Please enter a YouTube URL.')
        st.stop()
    settings = Settings(); settings.whisper_model = whisper; settings.tts_voice = voice
    logger = get_logger(settings.log_dir)
    progress_bar = st.progress(0)
    status = st.empty()
    def progress(step, total, message):
        progress_bar.progress(step / total)
        status.info(message)
    try:
        result = DubbingPipeline(settings, logger, progress).run(url.strip())
        progress_bar.progress(1.0)
        status.success('Dubbing completed successfully.')
        st.code(format_completion_summary(result), language=None)
        st.success(f'Output ready: {Path(result.output_video).name}')
        st.video(result.output_video)
        with open(result.output_video, 'rb') as f:
            st.download_button('⬇️ Download dubbed video', f, file_name=Path(result.output_video).name, mime='video/mp4', use_container_width=True)
        a, b, c, d = st.columns(4)
        a.metric('Source duration', result.source_duration)
        b.metric('Output duration', result.output_duration)
        c.metric('Detected language', result.source_language)
        d.metric('Job ID', result.job_id)
    except Exception as exc:
        status.empty(); progress_bar.empty()
        st.error(f'Pipeline failed: {exc}')
        st.info('Check logs/pipeline.log for the full traceback.')
