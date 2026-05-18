# =========================================================
# NEURO-SYNC — FINAL WORKING LUXURY UI
# =========================================================

import streamlit as st
import requests
import time
import json
import os
import base64
from datetime import datetime
from collections import Counter

# =========================================================
# CONFIG
# =========================================================

st.set_page_config(
    page_title="Neuro-Sync",
    page_icon="🖤",
    layout="wide",
    initial_sidebar_state="collapsed"
)

API_URL = "http://localhost:8000/analyze"

# =========================================================
# FILES
# =========================================================

MOOD_FILE = "data/mood_history.json"
JOURNAL_FILE = "data/journal.json"
SLEEP_FILE = "data/sleep_history.json"
PROFILE_PIC_FILE = "data/profile_pic.txt"

# =========================================================
# SESSION
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "messages" not in st.session_state:
    st.session_state.messages = []

# =========================================================
# HELPERS
# =========================================================

def load_json(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return []

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def get_profile_pic():
    if os.path.exists(PROFILE_PIC_FILE):
        with open(PROFILE_PIC_FILE, "r") as f:
            return f.read().strip()
    return None

def save_profile_pic(data):
    os.makedirs(os.path.dirname(PROFILE_PIC_FILE), exist_ok=True)
    with open(PROFILE_PIC_FILE, "w") as f:
        f.write(data)

# =========================================================
# PROFILE PIC
# =========================================================

if "profile_pic" not in st.session_state:
    st.session_state.profile_pic = get_profile_pic()

# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: white;
}

.stApp {
    background:
        linear-gradient(rgba(10,0,0,0.85), rgba(10,0,0,0.92)),
        url('https://images.unsplash.com/photo-1519741497674-611481863552?q=80&w=2070&auto=format&fit=crop');

    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

header, footer, #MainMenu {
    visibility: hidden;
}

section.main > div {
    padding-top: 120px;
}

/* =========================================================
NAVBAR
========================================================= */

.navbar {
    position: fixed;
    top: 15px;
    left: 50%;
    transform: translateX(-50%);

    width: 95%;

    background: rgba(40, 8, 8, 0.72);

    backdrop-filter: blur(18px);

    border-radius: 28px;

    padding: 18px 28px;

    z-index: 999999;

    border: 1px solid rgba(255,255,255,0.08);

    box-shadow:
        0 8px 32px rgba(0,0,0,0.35),
        0 0 18px rgba(178,58,72,0.18);

    display: flex;
    align-items: center;
    justify-content: space-between;
}

.brand-wrap {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-img {
    width: 58px;
    height: 58px;

    border-radius: 50%;

    object-fit: cover;

    border: 2px solid #B23A48;

    box-shadow:
        0 0 18px rgba(178,58,72,0.4);
}

.brand-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.5rem;
    color: white;
}

.brand-sub {
    font-size: 11px;
    color: #D9C7B8;
    letter-spacing: 2px;
}

/* =========================================================
BUTTONS
========================================================= */

.stButton > button {

    width: 100%;

    background: rgba(122,28,28,0.8);

    color: white;

    border: 1px solid rgba(255,255,255,0.08);

    border-radius: 18px;

    padding: 0.7rem 1rem;

    transition: 0.3s ease;
}

.stButton > button:hover {

    background: #B23A48;

    transform: translateY(-3px);

    box-shadow:
        0 0 20px rgba(178,58,72,0.4);
}

/* =========================================================
CARDS
========================================================= */

.card {

    background: rgba(40, 8, 8, 0.72);

    border-radius: 28px;

    padding: 30px;

    backdrop-filter: blur(18px);

    border: 1px solid rgba(255,255,255,0.08);

    margin-bottom: 24px;

    box-shadow:
        0 8px 32px rgba(0,0,0,0.32);
}

.hero-title {

    font-family: 'Playfair Display', serif;

    font-size: 4rem;

    line-height: 1;

    margin-bottom: 18px;
}

.hero-sub {

    color: #D9C7B8;

    font-size: 1.1rem;

    line-height: 1.8;
}

.section-title {

    font-family: 'Playfair Display', serif;

    font-size: 2rem;

    margin-bottom: 16px;
}

/* =========================================================
CHAT
========================================================= */

[data-testid="stChatMessage"] {

    background: rgba(40,8,8,0.72);

    border-radius: 24px;

    border: 1px solid rgba(255,255,255,0.08);

    backdrop-filter: blur(18px);
}

/* =========================================================
INPUTS
========================================================= */

.stTextInput input,
.stTextArea textarea,
div[data-baseweb="select"] {

    background: rgba(255,255,255,0.06) !important;

    border: 1px solid rgba(255,255,255,0.08) !important;

    border-radius: 18px !important;

    color: white !important;
}

/* =========================================================
PROFILE STATS
========================================================= */

.profile-stat {

    background: rgba(255,255,255,0.04);

    border-radius: 18px;

    padding: 18px;

    text-align: center;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# NAVBAR
# =========================================================

if st.session_state.profile_pic:
    image_url = f"data:image/png;base64,{st.session_state.profile_pic}"
else:
    image_url = "https://i.pinimg.com/736x/53/89/76/538976eae4ef2eb4ca4ef9dd5f8fd4dc.jpg"

st.markdown(
    f"""
    <div class="navbar">

        <div class="brand-wrap">

            <img src="{image_url}" class="brand-img">

            <div>
                <div class="brand-title">Neuro-Sync</div>
                <div class="brand-sub">CINEMATIC WELLNESS</div>
            </div>

        </div>

    </div>
    """,
    unsafe_allow_html=True
)

# =========================================================
# NAVIGATION
# =========================================================

nav1, nav2, nav3, nav4, nav5, nav6, nav7, nav8 = st.columns(8)

with nav1:
    if st.button("Home"):
        st.session_state.page = "Home"

with nav2:
    if st.button("Chat"):
        st.session_state.page = "Chat"

with nav3:
    if st.button("Mood"):
        st.session_state.page = "Mood"

with nav4:
    if st.button("Journal"):
        st.session_state.page = "Journal"

with nav5:
    if st.button("Sleep"):
        st.session_state.page = "Sleep"

with nav6:
    if st.button("Breathe"):
        st.session_state.page = "Breathe"

with nav7:
    if st.button("Reports"):
        st.session_state.page = "Reports"

with nav8:
    if st.button("Profile"):
        st.session_state.page = "Profile"

st.markdown("<br><br>", unsafe_allow_html=True)

# =========================================================
# HOME
# =========================================================

if st.session_state.page == "Home":

    st.markdown(
        """
        <div class="card">

            <div class="hero-title">
                Your mind deserves luxury healing.
            </div>

            <div class="hero-sub">
                Neuro-Sync is a cinematic emotional wellness space designed
                for reflection, emotional balance, softness, calmness,
                and beautiful healing.
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="card">
                <div class="section-title">Mood Energy</div>
                <h1>84%</h1>
                <p>Stable emotional rhythm today.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="card">
                <div class="section-title">Sleep Quality</div>
                <h1>8.2h</h1>
                <p>Your nervous system is recovering beautifully.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="card">
                <div class="section-title">Daily Reflection</div>
                <p>You are becoming softer without becoming weaker.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# =========================================================
# CHAT
# =========================================================

elif st.session_state.page == "Chat":

    st.markdown(
        "<div class='section-title'>Luxury Wellness Chat</div>",
        unsafe_allow_html=True
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Tell me how you feel today...")

    if prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner("Listening..."):

                try:
                    response = requests.post(
                        API_URL,
                        json={"text": prompt},
                        timeout=30
                    )

                    data = response.json()

                    ai_response = data.get(
                        "response",
                        "I'm here with you."
                    )

                except:
                    ai_response = "I'm here with you."

            output = ""
            placeholder = st.empty()

            for char in ai_response:
                output += char
                placeholder.markdown(output)
                time.sleep(0.01)

        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_response
        })

# =========================================================
# MOOD
# =========================================================

elif st.session_state.page == "Mood":

    st.markdown(
        "<div class='section-title'>Mood Tracker</div>",
        unsafe_allow_html=True
    )

    mood = st.selectbox(
        "Current Mood",
        ["happy", "neutral", "sad", "anxious", "overwhelmed"]
    )

    note = st.text_input("Mood Note")

    if st.button("Save Mood"):

        moods = load_json(MOOD_FILE)

        moods.append({
            "date": str(datetime.now()),
            "emotion": mood,
            "note": note
        })

        save_json(MOOD_FILE, moods)

        st.success("Mood Saved")

    moods = load_json(MOOD_FILE)

    if moods:
        counts = Counter(m["emotion"] for m in moods)
        st.bar_chart(dict(counts))

# =========================================================
# JOURNAL
# =========================================================

elif st.session_state.page == "Journal":

    st.markdown(
        "<div class='section-title'>Journal</div>",
        unsafe_allow_html=True
    )

    entry = st.text_area(
        "Write your thoughts...",
        height=250
    )

    if st.button("Save Entry"):

        entries = load_json(JOURNAL_FILE)

        entries.append({
            "date": str(datetime.now()),
            "text": entry
        })

        save_json(JOURNAL_FILE, entries)

        st.success("Journal Saved")

# =========================================================
# SLEEP
# =========================================================

elif st.session_state.page == "Sleep":

    st.markdown(
        "<div class='section-title'>Sleep Tracker</div>",
        unsafe_allow_html=True
    )

    hours = st.slider(
        "Hours Slept",
        0.0,
        12.0,
        7.0
    )

    if st.button("Save Sleep"):

        sleep = load_json(SLEEP_FILE)

        sleep.append({
            "date": str(datetime.now()),
            "hours": hours
        })

        save_json(SLEEP_FILE, sleep)

        st.success("Sleep Saved")

# =========================================================
# BREATHE
# =========================================================

elif st.session_state.page == "Breathe":

    st.markdown(
        "<div class='section-title'>Breathing Space</div>",
        unsafe_allow_html=True
    )

    rounds = st.slider(
        "Rounds",
        1,
        10,
        3
    )

    if st.button("Start Breathing"):

        for i in range(rounds):

            st.markdown(
                f"""
                <div class="card">
                    <h2>Round {i+1}</h2>
                    <p>Breathe in... Hold... Breathe out...</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            time.sleep(2)

# =========================================================
# REPORTS
# =========================================================

elif st.session_state.page == "Reports":

    st.markdown(
        "<div class='section-title'>Wellness Reports</div>",
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Mood Stability", "84%")
    c2.metric("Sleep Quality", "8.1h")
    c3.metric("Stress Recovery", "Good")

    st.area_chart({
        "Wellness": [3, 5, 6, 8, 7, 9, 10]
    })

# =========================================================
# PROFILE
# =========================================================

elif st.session_state.page == "Profile":

    left, right = st.columns([1, 1.2])

    with left:

        uploaded = st.file_uploader(
            "Upload Profile Picture",
            type=["png", "jpg", "jpeg"]
        )

        if uploaded:

            b64 = base64.b64encode(uploaded.read()).decode()

            st.session_state.profile_pic = b64

            save_profile_pic(b64)

            st.rerun()

        st.image(
            "https://i.pinimg.com/736x/53/89/76/538976eae4ef2eb4ca4ef9dd5f8fd4dc.jpg",
            use_container_width=True
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.markdown(
                """
                <div class="profile-stat">
                    <h3>208</h3>
                    <p>Followers</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c2:
            st.markdown(
                """
                <div class="profile-stat">
                    <h3>138</h3>
                    <p>Following</p>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c3:
            st.markdown(
                """
                <div class="profile-stat">
                    <h3>87%</h3>
                    <p>Wellness</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    with right:

        st.markdown(
            """
            <div class="card">

                <div class="section-title">
                    Eleanor Merriweather
                </div>

                <p>
                Emotional wellness explorer.
                Luxury healing enthusiast.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="card">

                <div class="section-title">
                    Wellness Insights
                </div>

                <p>
                Your emotional balance has improved significantly this month.
                Your nervous system recovery score is rising beautifully.
                </p>

            </div>
            """,
            unsafe_allow_html=True
        )

# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <br><br>

    <center>
    <p style="color:#D9C7B8;">
    Neuro-Sync — Cinematic Luxury Wellness Experience
    </p>
    </center>
    """,
    unsafe_allow_html=True
)