import os
from datetime import date, datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field


# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="OpportunityScout",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSV_FILE = "saved_opportunities.csv"
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def get_api_key():
    """Read the Gemini key from Streamlit Secrets or local .env."""
    try:
        return st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
    except Exception:
        return os.getenv("GEMINI_API_KEY")


api_key = get_api_key()
client = genai.Client(api_key=api_key) if api_key else None


# ==================================================
# 2. DARK NEON / GLASSMORPHISM THEME CSS
# ==================================================

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }
    .stApp {
        background-color: #060914;
        background-image:
            radial-gradient(circle at 12% 12%, rgba(124, 58, 237, 0.22), transparent 36%),
            radial-gradient(circle at 88% 8%, rgba(59, 130, 246, 0.18), transparent 34%),
            radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.08), transparent 40%);
        color: #F8FAFC;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    /* Top Navbar */
    .topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 0.2rem 0 1.4rem 0;
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        margin-bottom: 2rem;
    }
    .brand {
        font-size: 1.25rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        color: #FFFFFF;
    }
    .brand span {
        color: #A78BFA;
    }
    .nav-pill {
        background: rgba(124, 58, 237, 0.16);
        border: 1px solid rgba(167, 139, 250, 0.38);
        color: #DDD6FE;
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    /* Hero Section */
    .hero {
        text-align: center;
        padding: 1.2rem 1rem 2rem 1rem;
    }
    .eyebrow {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #60A5FA;
        background: rgba(59, 130, 246, 0.12);
        border: 1px solid rgba(96, 165, 250, 0.3);
        padding: 0.3rem 0.9rem;
        border-radius: 999px;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: 2.75rem;
        font-weight: 800;
        line-height: 1.15;
        letter-spacing: -0.03em;
        background: linear-gradient(180deg, #FFFFFF 30%, #C4B5FD 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 auto 0.85rem auto;
        max-width: 780px;
    }
    .hero-sub {
        font-size: 1.02rem;
        color: #94A3B8;
        max-width: 640px;
        margin: 0 auto;
        line-height: 1.6;
    }
    /* Glowing Stat Cards */
    .stat-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 1.15rem 1.3rem;
        backdrop-filter: blur(12px);
    }
    .stat-num {
        font-size: 1.7rem;
        font-weight: 800;
        line-height: 1.2;
        margin-bottom: 0.25rem;
    }
    .stat-label {
        font-size: 0.78rem;
        color: #94A3B8;
        font-weight: 500;
        letter-spacing: 0.02em;
    }
    .purple-text { color: #C084FC; }
    .green-text { color: #4ADE80; }
    .amber-text { color: #FACC15; }
    /* Glass Containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: rgba(13, 19, 38, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        border-radius: 16px !important;
        padding: 0.5rem 0.75rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
    }
    /* Inputs */
    textarea {
        background-color: #070B19 !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 12px !important;
    }
    textarea:focus {
        border-color: #7C3AED !important;
        box-shadow: 0 0 0 1px #7C3AED !important;
    }
    /* Buttons */
    div.stButton > button {
        background: rgba(15, 23, 42, 0.85);
        color: #E2E8F0;
        border: 1px solid rgba(148, 163, 184, 0.24);
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border-color: #8B5CF6;
        color: #FFFFFF;
        background: rgba(124, 58, 237, 0.18);
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #6D28D9 0%, #4F46E5 50%, #2563EB 100%);
        color: #FFFFFF;
        border: none;
        box-shadow: 0 4px 20px rgba(109, 40, 217, 0.45);
    }
    div.stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 26px rgba(124, 58, 237, 0.65);
        transform: translateY(-1px);
    }
    /* Metric text */
    [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
    }
    [data-testid="stMetricLabel"] {
        color: #94A3B8 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# 3. STRUCTURED AI OUTPUT
# ==================================================

class Opportunity(BaseModel):
    title: str = Field(description="Short, clean title of the event or internship")
    kind: str = Field(description="Hackathon, Internship, Workshop, Competition, or Other")
    deadline: str = Field(description="Deadline in YYYY-MM-DD format, or 'Unknown'")
    eligibility: str = Field(description="Who can apply")
    fee_or_stipend: str = Field(description="Fee to pay or stipend/prizes offered")
    is_paid_scam: bool = Field(
        description="True if it charges a registration fee for a guaranteed internship/certificate"
    )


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


# ==================================================
# 4. UI LAYOUT
# ==================================================

st.markdown(
    """
    <div class="topbar">
        <div class="brand">OPPORTUNITY<span>SCOUT</span> ✦</div>
        <div class="nav-pill">● Gemini Live</div>
    </div>

    <div class="hero">
        <div class="eyebrow">AI SCREENING AGENT</div>
        <div class="hero-title">Find real tech opportunities. Skip the noise.</div>
        <div class="hero-sub">
            Paste any WhatsApp, Telegram, or LinkedIn forward. OpportunityScout extracts clean details,
            catches expired deadlines, and flags paid certificate scams instantly.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Stat Row
saved_count = len(pd.read_csv(CSV_FILE)) if os.path.exists(CSV_FILE) else 0
s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(
        f'<div class="stat-card"><div class="stat-num purple-text">{saved_count}</div><div class="stat-label">Verified Leads Saved</div></div>',
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f'<div class="stat-card"><div class="stat-num green-text">Active</div><div class="stat-label">Scam &amp; Deadline Filter</div></div>',
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f'<div class="stat-card"><div class="stat-num amber-text">{MODEL_NAME}</div><div class="stat-label">Powered by Google GenAI</div></div>',
        unsafe_allow_html=True,
    )

st.write("")
st.write("")

# Quick Example Pills
if "post_text" not in st.session_state:
    st.session_state["post_text"] = ""

st.caption("TRY A QUICK CHALLENGE")
ex1, ex2, ex3 = st.columns(3)
with ex1:
    if st.button("✦ Legit Hackathon", use_container_width=True):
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

# Main Two-Column Workspace
left, right = st.columns([1.15, 1], gap="large")

with left:
    with st.container(border=True):
        st.markdown("#### Input Announcement")
        raw_text = st.text_area(
            "Paste post",
            key="post_text",
            height=205,
            placeholder="Paste an internship, hackathon, or workshop message here...",
            label_visibility="collapsed",
        )
        run_btn = st.button("✦ Scan Opportunity", type="primary", use_container_width=True)

with right:
    with st.container(border=True):
        st.markdown("#### Intelligence Report")
        if run_btn:
            if not client:
                st.error("Missing `GEMINI_API_KEY`. Add it in Streamlit Cloud Secrets or your `.env` file.")
            elif not raw_text.strip():
                st.warning("Paste a post or click one of the examples above first.")
            else:
                with st.spinner("Scanning with Gemini..."):
                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=f"Extract structured details from this post:\n{raw_text}",
                        config={
                            "response_mime_type": "application/json",
                            "response_schema": Opportunity,
                        },
                    )
                    data = Opportunity.model_validate_json(response.text)

                if data.is_paid_scam:
                    st.error(f"🚩 **SKIP — POSSIBLE PAID SCAM** ({data.fee_or_stipend})")
                elif is_expired(data.deadline):
                    st.warning(f"⏰ **EXPIRED** — Deadline was {data.deadline}")
                else:
                    st.success("✅ **VERIFIED & OPEN** — Saved to your tracker!")
                    save_opportunity(data)

                st.markdown(f"### {data.title}")
                c1, c2 = st.columns(2)
                c1.metric("Category", data.kind)
                c2.metric("Deadline", data.deadline)
                st.info(
                    f"**Eligibility:** {data.eligibility}\n\n"
                    f"**Fee / Stipend:** {data.fee_or_stipend}"
                )

                with st.expander("View Structured JSON"):
                    st.json(data.model_dump())
        else:
            st.info("Click an example above or paste a message, then hit **✦ Scan Opportunity**.")

st.write("")
st.divider()
st.markdown("#### Saved Opportunities Tracker")
if os.path.exists(CSV_FILE):
    saved_df = pd.read_csv(CSV_FILE)
    st.dataframe(saved_df, use_container_width=True)
    st.download_button(
        "⬇ Download CSV",
        data=saved_df.to_csv(index=False).encode("utf-8"),
        file_name="saved_opportunities.csv",
        mime="text/csv",
    )
else:
    st.caption("No verified opportunities saved yet. Scan a legit post above to populate this table.")
