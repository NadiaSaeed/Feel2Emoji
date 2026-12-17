import os
import json
import re
import html

import streamlit as st
from groq import Groq

# -------------------- Page setup --------------------
st.set_page_config(
    page_title="Feel2Emoji | Emotion to Wishes",
    page_icon="💛",
    layout="centered",
)

st.markdown(
    """
    <style>
    .main {max-width: 850px; padding-top: 2rem;}
    .hero {
        text-align: center; padding: 1.5rem 1rem;
        border-radius: 18px; background: linear-gradient(120deg, #fff1f2, #eff6ff);
        margin-bottom: 1.2rem;
    }
    .hero h1 {font-size: 2.5rem; margin-bottom: .2rem;}
    .hero p {color: #555; font-size: 1.05rem;}
    .result-card {
        border: 1px solid #e8e8e8; border-radius: 16px;
        padding: 1rem 1.2rem; margin: .7rem 0;
        background: rgba(128,128,128,.04);
    }
    .emoji-line {font-size: 2.5rem; text-align: center; padding: .5rem;}
    .urdu {
        direction: rtl; text-align: right;
        font-size: 1.25rem; line-height: 2;
        font-family: "Noto Nastaliq Urdu", "Noto Naskh Arabic", serif;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>💛 Feel2Emoji</h1>
      <p>Share what you feel. Get an emoji expression and a thoughtful wish.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write(
    "Write a feeling, a moment, or something that happened today. "
    "The AI will understand the emotion and create a short wish in English and Urdu."
)

# -------------------- API configuration --------------------
def get_api_key():
    """Read the key from Streamlit secrets first, then environment variables."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return key
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "")


with st.sidebar:
    st.subheader("⚙️ Settings")
    language_style = st.selectbox(
        "Urdu style",
        ["Natural Urdu", "Warm and heartfelt Urdu", "Simple everyday Urdu"],
    )
    tone = st.selectbox(
        "Wish tone",
        ["Kind and encouraging", "Cheerful", "Calm and comforting", "Motivational"],
    )
    st.caption("Your Groq API key is kept in Streamlit Secrets, not in this code.")

feeling = st.text_area(
    "How are you feeling today?",
    placeholder="Example: I feel nervous because my presentation is tomorrow, but I am also excited.",
    height=150,
    max_chars=1500,
)

if st.button("✨ Create my emoji & wishes", type="primary", use_container_width=True):
    if not feeling.strip():
        st.warning("Please write a feeling or a short situation first.")
    else:
        api_key = get_api_key()
        if not api_key:
            st.error(
                "Groq API key not found. Add GROQ_API_KEY in "
                "Streamlit App → Settings → Secrets."
            )
        else:
            try:
                client = Groq(api_key=api_key)

                system_prompt = """
You are Feel2Emoji, a warm, emotionally aware expression assistant.
Read the user's text and identify the main emotion without judging or diagnosing them.
Return ONLY valid JSON with exactly these keys:
{
  "emotion": "a short emotion label",
  "emojis": "3 to 5 relevant emojis",
  "english_wish": "one meaningful, natural English sentence",
  "urdu_wish": "one natural Urdu sentence written in Urdu script"
}
Rules:
- Both wishes must be single sentences and concise.
- The Urdu sentence must be genuine, fluent Urdu, not Roman Urdu.
- Make the Urdu wish culturally natural and faithful to the user's situation.
- Do not invent personal details or make unrealistic promises.
- Be gentle if the user expresses sadness, stress, grief, or difficulty.
- If the user expresses serious distress, respond compassionately and encourage reaching out to a trusted person; do not trivialize it with emojis.
- Do not provide medical or mental-health diagnoses.
"""

                user_prompt = f"""
Wish tone: {tone}
Urdu style: {language_style}
User's feeling or situation:
{feeling.strip()}
"""

                with st.spinner("Understanding your feeling and creating your wishes..."):
                    completion = client.chat.completions.create(
                        model="openai/gpt-oss-20b",
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        temperature=0.7,
                        max_completion_tokens=500,
                        response_format={"type": "json_object"},
                    )

                raw = completion.choices[0].message.content or "{}"
                # Be tolerant of occasional fenced JSON responses.
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
                result = json.loads(raw)

                emotion = str(result.get("emotion", "Your feeling"))
                emojis = str(result.get("emojis", "💛 😊 🌸"))
                english = str(result.get("english_wish", "Wishing you happiness and peace."))
                urdu = str(result.get("urdu_wish", "آپ کے لیے خوشی اور سکون کی دعا ہے۔"))

                st.markdown("---")
                st.subheader("Your emotional expression")
                st.markdown(
                    f'<div class="result-card"><h3 style="text-align:center;">{html.escape(emotion)}</h3>'
                    f'<div class="emoji-line">{html.escape(emojis)}</div></div>',
                    unsafe_allow_html=True,
                )

                st.subheader("💬 Your wishes")
                st.markdown(
                    f'<div class="result-card"><b>🇬🇧 English</b><p>{html.escape(english)}</p></div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f'<div class="result-card"><b>🇵🇰 اردو</b>'
                    f'<p class="urdu">{html.escape(urdu)}</p></div>',
                    unsafe_allow_html=True,
                )

                st.success("Your message is ready. Spread a little kindness! 💛")

            except json.JSONDecodeError:
                st.error("The AI returned an unexpected format. Please try again.")
            except Exception as exc:
                st.error(
                    "Something went wrong while contacting Groq. "
                    "Check your API key, model access, and usage limits."
                )
                st.caption(f"Technical detail: {exc}")

st.markdown("---")
st.caption("Feel2Emoji • A small tool for expressing feelings and sharing kindness.")
