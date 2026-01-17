import streamlit as st
import edge_tts
import asyncio
import tempfile

# --- 1. PAGE CONFIG ---
st.set_page_config(page_title="TTS Voice Studio", page_icon="🎧", layout="centered")

# --- CUSTOM DESIGN (FONT + ORANGE THEME) ---
st.markdown("""
    <style>
    /* IMPORT GOOGLE FONT (Poppins) */
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap');

    /* APPLY FONT TO EVERYTHING */
    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }
    
    /* 1. ORANGE BUTTON */
    .stButton>button {
        width: 100%;
        height: 60px;
        background-color: #FF6600 !important; /* Bright Orange */
        color: white !important;
        font-size: 20px !important;
        font-weight: 600 !important;
        border-radius: 12px !important;
        border: none !important;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background-color: #CC5200 !important; /* Darker Orange on hover */
        transform: scale(1.02); /* Slight pop effect */
    }

    /* 2. INPUTS & DROPDOWNS (Orange Glow) */
    .stTextArea textarea:focus, .stSelectbox div[data-baseweb="select"] > div:focus-within {
        border-color: #FF6600 !important;
        box-shadow: 0 0 0 2px rgba(255, 102, 0, 0.5) !important;
    }
    
    /* 3. TEXT SIZE ADJUSTMENTS */
    .stTextArea textarea { font-size: 16px !important; }
    div[data-baseweb="select"] { font-size: 16px !important; }
    h1 { color: #FF6600 !important; } /* Make the Main Title Orange too */
    
    </style>
""", unsafe_allow_html=True)

# --- CHANGED TITLE HERE ---
st.title("🎧 TTS Voice Studio")
st.write("Generate high-quality speech in Hindi, Bengali & English.")

# --- 2. VOICE LIBRARY ---
VOICE_MAP = {
    "🇮🇳 Hindi: Deep Male (Madhur)": "hi-IN-MadhurNeural",
    "🇮🇳 Hindi: Soft Female (Swara)": "hi-IN-SwaraNeural",
    "🇮🇳 Bengali: Natural Male (Bashkar)": "bn-IN-BashkarNeural",
    "🇮🇳 Bengali: Sweet Female (Tanishaa)": "bn-IN-TanishaaNeural",
    "🇧🇩 Bengali: Deep Male (Pradeep)": "bn-BD-PradeepNeural",
    "🇧🇩 Bengali: Formal Female (Yasmin)": "bn-BD-YasminNeural",
    "🇮🇳 English: Male (Prabhat)": "en-IN-PrabhatNeural",
    "🇮🇳 English: Female (Neerja)": "en-IN-NeerjaNeural"
}

# --- 3. UI CONTROLS ---
voice_label = st.selectbox("🗣️ Select Voice:", list(VOICE_MAP.keys()))
selected_voice_id = VOICE_MAP[voice_label]

text_input = st.text_area("📝 Enter Text:", height=150, placeholder="Type your text here...")

with st.expander("🎚️ Audio Controls (Speed & Pitch)"):
    col1, col2 = st.columns(2)
    with col1:
        speed = st.slider("Speed", -50, 50, -10, help="Negative is slower")
    with col2:
        pitch = st.slider("Pitch (Hz)", -20, 20, -5, help="Negative is deeper")

# --- 4. ENGINE LOGIC ---
async def generate_audio(text, voice, rate_val, pitch_val):
    communicate = edge_tts.Communicate(text, voice, rate=f"{rate_val:+d}%", pitch=f"{pitch_val:+d}Hz")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        await communicate.save(fp.name)
        return fp.name

# --- 5. ACTION ---
if st.button("🔊 Generate & Listen"):
    if not text_input:
        st.warning("Please type something first!")
    else:
        with st.spinner("Processing..."):
            try:
                audio_path = asyncio.run(generate_audio(text_input, selected_voice_id, speed, pitch))
                st.success("Audio Ready!")
                
                # Audio Player & Download
                st.audio(audio_path, format="audio/mp3")
                
                with open(audio_path, "rb") as file:
                    st.download_button(
                        label="⬇️ Download Audio",
                        data=file,
                        file_name="voice_output.mp3",
                        mime="audio/mp3"
                    )
            except Exception as e:
                st.error(f"Error: {e}")
