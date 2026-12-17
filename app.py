import os
import html
import streamlit as st
from groq import Groq

# ============================================================
# Feel2Emoji — Emotion to Emoji & Multilingual Wishes
# ============================================================

MODEL_NAME = "openai/gpt-oss-20b"

st.set_page_config(page_title="Feel2Emoji", page_icon="💛", layout="centered")

st.markdown("""
<style>
.main .block-container {max-width: 850px; padding-top: 2rem; padding-bottom: 3rem;}
.hero {text-align:center; padding:1.8rem 1rem; border-radius:20px;
background:linear-gradient(120deg,#fff1f2,#eff6ff); margin-bottom:1.3rem;}
.hero h1 {font-size:2.6rem; margin:0; color:#242424;}
.hero p {color:#555; font-size:1.05rem; margin-top:.5rem;}
.result-card {border:1px solid rgba(128,128,128,.25); border-radius:16px;
padding:1rem 1.2rem; margin:.7rem 0; background:rgba(128,128,128,.04);}
.emoji-line {font-size:2.6rem; text-align:center; padding:.5rem; letter-spacing:.15rem;}
.urdu {direction:rtl; text-align:right; font-size:1.35rem; line-height:2;
font-family:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif;}
.small-note {text-align:center; color:#777; font-size:.85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
<h1>💛 Feel2Emoji</h1>
<p>Share your feelings. Express emotions. Spread happiness.</p>
</div>
""", unsafe_allow_html=True)

st.write(
    "Tell us how you feel or describe a moment from your day. "
    "Feel2Emoji will identify the main emotion and create relevant emojis "
    "with thoughtful wishes in English and Urdu."
)

with st.sidebar:
    st.header("⚙️ Personalize your wishes")
    wish_tone = st.selectbox(
        "Choose the wish tone",
        ["Kind and encouraging", "Cheerful and positive",
         "Calm and comforting", "Motivational", "Heartfelt and caring"],
    )
    urdu_style = st.selectbox(
        "Choose Urdu writing style",
        ["Natural Urdu", "Simple everyday Urdu", "Warm and heartfelt Urdu"],
    )
    st.divider()
    st.caption("Powered by Groq AI")
    st.caption(f"Model: {MODEL_NAME}")
    st.caption("API key is read from Streamlit Secrets.")

def get_api_key():
    """Read Groq API key from Streamlit Secrets or environment."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return str(key).strip()
