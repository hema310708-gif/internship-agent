import os
from datetime import date, datetime
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()

st.set_page_config(
    page_title="Tech Event & Internship Filter",
    page_icon="🎓",
    layout="wide",
)

# Custom Blue Theme CSS
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #f0f6ff 0%, #e6f0ff 100%);
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1f4b 0%, #102e6b 100%);
        color: #f8fafc;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }
    .hero-box {
        background: linear-gradient(135deg, #0f2c67 0%, #1d4ed8 55%, #3b82f6 100%);
        padding: 2rem 2.2rem;
        border-radius: 18px;
        color: white;
        box-shadow: 0 10px 25px rgba(29, 78, 216, 0.22);
        margin-bottom: 1.5rem;
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #dbeafe;
        margin-top: 0.45rem;
        margin-bottom: 0;
    }
    .hero-badges {
        margin-top: 1rem;
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .badge {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.28);
        color: #ffffff;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .card {
        background: #ffffff;
        border: 1px solid #bfdbfe;
        border-radius: 16px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 6px 18px rgba(30, 64, 175, 0.08);
        margin-bottom: 1rem;
    }
    .stat-card {
        background: #ffffff;
        border-left: 5px solid #2563eb;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 4px 12px rgba(30, 64, 175, 0.07);
    }
    .stat-label {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .stat-value {
        font-size: 1.45rem;
        color: #0f2c67;
        font-weight: 800;
        margin-top: 0.15rem;
    }
    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #93c5fd;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%);
        color: white;
        border: none;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #1e40af 0%, #1d4ed8 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

api_key = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

CSV_FILE = "saved_opportunities.csv"


class Opportunity(BaseModel):
    title: str
    kind: str
    deadline: str
    eligibility: str
    fee_or_stipend: str
    is_paid_scam: bool


def is_expired(deadline_str: str) -> bool:
    try:
        return datetime.strptime(deadline_str, "%Y-%m-%d").date() < date.today()
    except ValueError:
        return False


def save_opportunity(data: Opportunity):
    row = data.model_dump()
    row["saved_on"] = date.today().isoformat()
    df_new = pd.DataFrame([row])
    if os.path.exists(CSV_FILE):
        df = pd.concat([pd.read_csv(CSV_FILE), df_new], ignore_index=True)
    else:
        df = df_new
    df.to_csv(CSV_FILE, index=False)


# Hero Banner
st.markdown(
    """
    <div class="hero-box">
        <p class="hero-title">🎓 Tech Event & Internship Filter</p>
        <p class="hero-subtitle">
            AI-powered screening agent that flags paid certificate scams, spots expired deadlines, and saves legit opportunities to your tracker.
        </p>
        <div class="hero-badges">
            <span class="badge">⚡ Gemini AI</span>
            <span class="badge">🧩 Pydantic Schema</span>
            <span class="badge">🛡️ Scam Detection</span>
            <span class="badge">📊 CSV Tracker</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar
with st.sidebar:
    st.header("ℹ️ How it works")
    st.markdown(
        """
        1. **Paste** any WhatsApp, Telegram, or LinkedIn post.
        2. **Analyze** to extract clean, structured fields.
        3. **Verify** deadlines and paid-scam signals automatically.
        4. **Save** verified opportunities to your CSV tracker.
        """
    )
    st.divider()
    st.markdown("**Tech Stack**")
    st.markdown("Python • Streamlit • Gemini • Pydantic • Pandas")
    st.divider()
    st.caption("Built for CSE students & hackathon hunters 💙")

# Summary Stats Row
saved_count = 0
if os.path.exists(CSV_FILE):
    saved_df_preview = pd.read_csv(CSV_FILE)
    saved_count = len(saved_df_preview)

s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Saved Opportunities</div><div class="stat-value">{saved_count}</div></div>',
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        '<div class="stat-card"><div class="stat-label">AI Engine</div><div class="stat-value">Gemini Flash Lite</div></div>',
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-label">Today\'s Date</div><div class="stat-value">{date.today().strftime("%d %b %Y")}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# Quick sample buttons
if "post_text" not in st.session_state:
    st.session_state["post_text"] = ""

st.markdown("**Try a quick example:**")
ex1, ex2, ex3 = st.columns(3)
with ex1:
    if st.button("✅ Legit Hackathon", use_container_width=True):
        st.session_state["post_text"] = (
            "Free 2-day National Hackathon on AI & Cybersecurity for all B.E./B.Tech CSE students "
            "(2nd year and above). Prizes up to Rs 50,000! No registration fee. Register before 2027-01-20."
        )
with ex2:
    if st.button("⏰ Expired Workshop", use_container_width=True):
        st.session_state["post_text"] = (
            "Free hands-on AI & Python Workshop for CSE students. Register before 2026-10-01."
        )
with ex3:
    if st.button("🚩 Paid Scam Post", use_container_width=True):
        st.session_state["post_text"] = (
            "Limited seats! Guaranteed Python Internship with Certificate. Open to all students. "
            "Apply before 2027-01-10. Pay Rs 799 registration fee to confirm your slot."
        )

st.write("")

# Main Two-Column Layout
left, right = st.columns([1.15, 1], gap="large")

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📥 Paste Opportunity Post")
    raw_text = st.text_area(
        "Message content:",
        key="post_text",
        height=195,
        placeholder="Paste an internship, hackathon, or workshop message...",
        label_visibility="collapsed",
    )
    analyze = st.button("🔍 Analyze Post", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("🔎 Analysis Result")
    if analyze and raw_text.strip():
        with st.spinner("Analyzing with Gemini..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Extract structured details from this post:\n{raw_text}",
                config={
                    "response_mime_type": "application/json",
                    "response_schema": Opportunity,
                },
            )
            data = Opportunity.model_validate_json(response.text)

        if data.is_paid_scam:
            st.error(f"🚩 **SKIP:** Possible paid scam ({data.fee_or_stipend})")
        elif is_expired(data.deadline):
            st.warning(f"⏰ **EXPIRED:** Deadline was {data.deadline}")
        else:
            st.success("✅ **LOOKS LEGIT & OPEN** — Saved to tracker!")
            save_opportunity(data)

        st.markdown(f"### {data.title}")
        c1, c2 = st.columns(2)
        c1.metric("Type", data.kind)
        c2.metric("Deadline", data.deadline)
        st.info(f"**Eligibility:** {data.eligibility}\n\n**Fee / Stipend:** {data.fee_or_stipend}")

        with st.expander("View raw JSON output"):
            st.json(data.model_dump())
    elif analyze and not raw_text.strip():
        st.warning("Please paste some text or click one of the example buttons above.")
    else:
        st.info("Click an example button or paste a message on the left, then hit **Analyze Post**.")
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()
st.subheader("📋 Saved Opportunities Tracker")
if os.path.exists(CSV_FILE):
    saved_df = pd.read_csv(CSV_FILE)
    st.dataframe(saved_df, use_container_width=True)
    st.download_button(
        "⬇️ Download Tracker as CSV",
        data=saved_df.to_csv(index=False).encode("utf-8"),
        file_name="saved_opportunities.csv",
        mime="text/csv",
    )
else:
    st.caption("No saved opportunities yet. Analyze a legit post above to add it here!")
