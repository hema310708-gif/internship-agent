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

# Ice Slate Theme Styles
st.markdown(
    """
    <style>
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }
    section[data-testid="stSidebar"] {
        background-color: #EFF6FF;
        border-right: 1px solid #CBD5E1;
    }
    .hero-box {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-left: 6px solid #1D4ED8;
        border-radius: 14px;
        padding: 1.75rem 2rem;
        margin-bottom: 1.25rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1rem;
        color: #475569;
        margin: 0.4rem 0 0.9rem 0;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .badge {
        background-color: #EFF6FF;
        color: #0284C7;
        border: 1px solid #BAE6FD;
        border-radius: 999px;
        padding: 0.2rem 0.7rem;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .surface-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        padding: 1.2rem 1.35rem;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 3px solid #0284C7;
        border-radius: 10px;
        padding: 0.85rem 1rem;
    }
    .metric-label {
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #475569;
    }
    .metric-value {
        font-size: 1.35rem;
        font-weight: 700;
        color: #0F172A;
        margin-top: 0.2rem;
    }
    div.stButton > button {
        background-color: #FFFFFF;
        color: #0F172A;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        font-weight: 600;
    }
    div.stButton > button:hover {
        border-color: #0284C7;
        color: #0284C7;
        background-color: #EFF6FF;
    }
    div.stButton > button[kind="primary"] {
        background-color: #1D4ED8;
        color: #FFFFFF;
        border: 1px solid #1D4ED8;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #1E40AF;
        color: #FFFFFF;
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


# Hero Header
st.markdown(
    """
    <div class="hero-box">
        <p class="hero-title">🎓 Tech Event &amp; Internship Filter</p>
        <p class="hero-subtitle">
            Structured screening agent for CSE students — flags paid certificate scams, catches expired deadlines, and saves legit leads.
        </p>
        <div class="badge-row">
            <span class="badge">STATUS: READY</span>
            <span class="badge">Gemini Flash Lite</span>
            <span class="badge">Pydantic Schema</span>
            <span class="badge">CSV Tracker</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar
with st.sidebar:
    st.markdown("### Workflow")
    st.markdown(
        """
        1. **Load a sample** or paste a post.
        2. **Run Agent** to extract fields.
        3. **Review status** for scams & dates.
        4. **Export CSV** from your tracker.
        """
    )
    st.divider()
    st.caption("Palette: Ice Slate (#F8FAFC / #EFF6FF / #1D4ED8)")

# Top Metrics Row
saved_count = 0
if os.path.exists(CSV_FILE):
    saved_count = len(pd.read_csv(CSV_FILE))

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">Saved Leads</div><div class="metric-value">{saved_count}</div></div>',
        unsafe_allow_html=True,
    )
with m2:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">Model</div><div class="metric-value">Flash Lite</div></div>',
        unsafe_allow_html=True,
    )
with m3:
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">Today</div><div class="metric-value">{date.today().strftime("%d %b %Y")}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

if "post_text" not in st.session_state:
    st.session_state["post_text"] = ""

st.caption("QUICK EXAMPLES")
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

left, right = st.columns([1.15, 1], gap="large")

with left:
    st.markdown('<div class="surface-card">', unsafe_allow_html=True)
    st.markdown("#### Input Post")
    raw_text = st.text_area(
        "Paste opportunity text",
        key="post_text",
        height=190,
        placeholder="Paste a WhatsApp, Telegram, or LinkedIn announcement...",
        label_visibility="collapsed",
    )
    run_agent = st.button("Run Agent", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="surface-card">', unsafe_allow_html=True)
    st.markdown("#### Agent Output")
    if run_agent and raw_text.strip():
        with st.spinner("Running extraction..."):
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
            st.success("✅ **STATUS: COMPLETE — LEGIT & SAVED**")
            save_opportunity(data)

        st.markdown(f"**{data.title}**")
        c1, c2 = st.columns(2)
        c1.metric("Type", data.kind)
        c2.metric("Deadline", data.deadline)
        st.info(f"**Eligibility:** {data.eligibility}\n\n**Fee / Stipend:** {data.fee_or_stipend}")

        with st.expander("JSON Tool-Call Output"):
            st.json(data.model_dump())
    elif run_agent and not raw_text.strip():
        st.warning("Paste a message or pick an example above first.")
    else:
        st.info("Select an example or paste a post, then click **Run Agent**.")
    st.markdown("</div>", unsafe_allow_html=True)

st.divider()
st.markdown("#### Saved Opportunities Tracker")
if os.path.exists(CSV_FILE):
    saved_df = pd.read_csv(CSV_FILE)
    st.dataframe(saved_df, use_container_width=True)
    st.download_button(
        "Download CSV",
        data=saved_df.to_csv(index=False).encode("utf-8"),
        file_name="saved_opportunities.csv",
        mime="text/csv",
    )
else:
    st.caption("No saved opportunities yet.")
