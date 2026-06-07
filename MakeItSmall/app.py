import streamlit as st
import yt_dlp
import os
import imageio_ffmpeg
import subprocess

# Link the system to the local FFmpeg engine
ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
os.environ["IMAGEIO_FFMPEG_EXE"] = ffmpeg_path

# 1. Math Helper to convert timestamps to raw seconds
def parse_time_to_seconds(time_str):
    parts = list(map(int, time_str.split(':')))
    if len(parts) == 2:  # MM:SS
        return parts[0] * 60 + parts[1]
    elif len(parts) == 3:  # HH:MM:SS
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return int(time_str)

# 2. THE DESIGN & FACE OF THE APP
st.set_page_config(page_title="SliceTube - Instant HD Clips", page_icon="🎬", layout="centered")

# Custom CSS for Premium UI Design
st.markdown("""
    <style>
    /* Main Background Vibe */
    .stApp {
        background-color: #0E1117;
    }
    
    /* Clean Title Styling */
    h1 {
        color: #FFFFFF !important;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        text-align: center;
        letter-spacing: -1px;
        margin-bottom: 5px !important;
    }
    
    /* Subtitle Text */
    .subtitle-text {
        text-align: center;
        color: #9CA3AF !important;
        font-size: 1.1rem;
        margin-bottom: 30px;
    }
    
    /* Input Fields Styling */
    div[data-baseweb="input"] {
        background-color: #1F2937 !important;
        border: 1px solid #374151 !important;
        border-radius: 8px !important;
    }
    
    div[data-baseweb="input"] input {
        color: #FFFFFF !important;
    }
    
    /* Field Labels */
    label p {
        color: #E5E7EB !important;
        font-weight: 600 !important;
    }
    
    /* Premium Action Button styling */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #FF0055 0%, #7000FF 100%);
        color: white !important;
        border: none !important;
        padding: 14px 28px !important;
        font-size: 16px !important;
        font-weight: bold !important;
        border-radius: 8px !important;
        width: 100% !important;
        box-shadow: 0 4px 15px rgba(255, 0, 85, 0.3) !important;
        transition: all 0.3s ease-in-out !important;
        margin-top: 15px;
    }
    
    div.stButton > button:first-child:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(112, 0, 255, 0.5) !important;
        color: white !important;
    }
    
    /* Horizontal Rule */
    hr {
        border-color: #27272A !important;
    }
    </style>
""", unsafe_allow_html=True)

# App Header Layout
st.title("🎬 SliceTube")
st.markdown('<p class="subtitle-text">The ultra-fast, high-res YouTube downloader optimized for video editors.</p>', unsafe_allow_html=True)
st.markdown("---")

# Organized Input Fields
url = st.text_input("🔗 Paste YouTube URL here:")
col1, col2 = st.columns(2)
with col1:
    start_time = st.text_input("⏱️ Start Time:", value="00:15")
with col2:
    end_time = st.text_input("⏱️ End Time:", value="00:45")

st.markdown("<br>", unsafe_allow_html=True)

# 3. The Kitchen (The Logic)
if st.button("⚡ Cut & Download Clip"):
    if url:
        with st.spinner("Slicing high-res streams directly from source..."):
            output_filename = "final_hd_clip.mp4"
            
            ydl_opts = {
                'format': 'bestvideo[height<=1080]+bestaudio/best',
                'quiet': True,
            }
            
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)
                    
                    if 'requested_formats' in info:
                        video_url = info['requested_formats'][0]['url']
                        audio_url = info['requested_formats'][1]['url']
                        
                        cmd = [
                            ffmpeg_path, '-y',
                            '-ss', start_time, '-to', end_time, '-i', video_url,
                            '-ss', start_time, '-to', end_time, '-i', audio_url,
                            '-map', '0:v:0', '-map', '1:a:0',
                            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
                            '-c:a', 'aac', '-b:a', '192k',
                            output_filename
                        ]
                    else:
                        video_url = info['url']
                        cmd = [
                            ffmpeg_path, '-y',
                            '-ss', start_time, '-to', end_time, '-i', video_url,
                            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
                            '-c:a', 'aac', '-b:a', '192k',
                            output_filename
                        ]
                
                subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
                
                with open(output_filename, "rb") as file:
                    st.download_button(
                        label="💾 Save Clip to Your Computer",
                        data=file,
                        file_name="sliced_clip.mp4",
                        mime="video/mp4"
                    )
                st.success("Success! Your high-res clip is compiled.")
                
                if os.path.exists(output_filename):
                    os.remove(output_filename)
                    
            except Exception as e:
                st.error(f"Stream configuration issue: {e}. YouTube may be throttling this video ID.")
    else:
        st.warning("Please paste a valid YouTube URL first!")