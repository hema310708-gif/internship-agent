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


st.title("🎓 Tech Event & Internship Filter")
st.caption(
    "AI agent powered by Gemini & Pydantic — filters out paid certificate scams and expired deadlines in seconds."
)

with st.sidebar:
    st.header("How it works")
    st.markdown(
        """
        1. **Paste** any WhatsApp, Telegram, or LinkedIn forward (or click a sample).
        2. **Analyze** to extract clean, structured fields.
        3. **Filter** paid scams & expired deadlines automatically.
        4. **Save** legit opportunities to your CSV tracker.
        """
    )
    st.divider()
    st.markdown("**Tech Stack:** Python • Streamlit • Gemini • Pydantic • Pandas")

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

left, right = st.columns([1.15, 1], gap="large")

with left:
    raw_text = st.text_area(
        "Paste opportunity text here:",
        key="post_text",
        height=190,
        placeholder="Paste an internship, hackathon, or workshop message...",
    )
    analyze = st.button("🔍 Analyze Post", type="primary", use_container_width=True)

with right:
    st.subheader("Analysis Result")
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
