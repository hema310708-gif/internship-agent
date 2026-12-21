
import os
from datetime import date, datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

load_dotenv()

st.set_page_config(
    page_title="OpportunityScout",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSV_FILE = "saved_opportunities.csv"
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY") or os.getenv(
            "GEMINI_API_KEY"
        )
    except Exception:
        return os.getenv("GEMINI_API_KEY")


api_key = get_api_key()

client = genai.Client(api_key=api_key) if api_key else None


# --------------------------------------------------
# 2. DATA MODEL
# --------------------------------------------------

class Opportunity(BaseModel):
    title: str = "Unknown"
    kind: str = "Unknown"
    deadline: str = "Unknown"
    eligibility: str = "Not specified"
    fee_or_stipend: str = "Not specified"
    payment_status: str = "unknown"
    risk_flags: list[str] = Field(default_factory=list)
    needs_verification: bool = False
    verification_reason: str = "No additional information"


# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def check_deadline(deadline_str):
    """Check whether an opportunity deadline has passed."""

    try:
        deadline = datetime.strptime(
            deadline_str, "%Y-%m-%d"
        ).date()

        return "Expired" if deadline < date.today() else "Active"

    except (ValueError, TypeError):
        return "Unknown"


def load_saved_opportunities():
    """Read saved opportunities from CSV."""

    if os.path.exists(CSV_FILE):
        try:
            return pd.read_csv(CSV_FILE)
        except (pd.errors.EmptyDataError, pd.errors.ParserError):
            return pd.DataFrame()

    return pd.DataFrame()


def save_opportunity(data):
    """Save an opportunity without adding duplicates."""

    df = load_saved_opportunities()
    row = data.model_dump()

    row["saved_on"] = date.today().isoformat()

    new_df = pd.DataFrame([row])

    if not df.empty:
        duplicate = (
            df["title"].astype(str).str.strip().str.lower()
            == str(data.title).strip().lower()
        ) & (
            df["deadline"].astype(str)
            == str(data.deadline)
        )

        if duplicate.any():
            return False

        df = pd.concat([df, new_df], ignore_index=True)
    else:
        df = new_df

    df.to_csv(CSV_FILE, index=False)
    return True


def extract_opportunity(raw_text):
    """Ask Gemini to extract structured opportunity information."""

    prompt = f"""
You are OpportunityScout, an assistant that analyses
technology internships, hackathons and workshops.

Extract information from the announcement below.

Rules:
1. Do not invent missing information.
2. Use YYYY-MM-DD for known deadlines.
3. If the deadline is missing or unclear, use Unknown.
4. Identify the type: Internship, Hackathon, Workshop,
   or another suitable category.
5. Set payment_status to one of:
   paid, unpaid, stipend, unknown.
6. Do not automatically label an opportunity as a scam
   just because it charges a fee.
7. Add risk_flags only when the announcement contains
   concerning or unclear indicators.
8. Set needs_verification to true when important claims
   cannot be confirmed from the supplied announcement.
9. Do not claim that an organisation is verified unless
   the announcement provides evidence.

Announcement:

{raw_text}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": Opportunity,
        },
    )

    return Opportunity.model_validate_json(response.text)


# --------------------------------------------------
# 4. CUSTOM DESIGN
# --------------------------------------------------

st.markdown(
    """
    <style>

    .stApp {
        background: #F8FAFC;
        color: #172033;
    }

    .block-container {
        max-width: 1120px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    header {
        visibility: hidden;
    }

    .brand {
        font-size: 1.65rem;
        font-weight: 750;
        letter-spacing: -0.8px;
        color: #172033;
    }

    .brand span {
        color: #2563EB;
    }

    .hero {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 2rem;
        margin: 1.5rem 0;
    }

    .hero h1 {
        font-size: 2.3rem;
        font-weight: 750;
        color: #172033;
        letter-spacing: -1.3px;
        margin-bottom: 0.5rem;
    }

    .hero p {
        color: #64748B;
        font-size: 1rem;
        margin-bottom: 0;
    }

    .eyebrow {
        color: #2563EB;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 0.6rem;
    }

    .section-label {
        font-size: 0.75rem;
        color: #64748B;
        font-weight: 700;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .metric-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 13px;
        padding: 1.1rem;
    }

    .metric-label {
        color: #64748B;
        font-size: 0.8rem;
        font-weight: 600;
    }

    .metric-number {
        color: #172033;
        font-size: 1.7rem;
        font-weight: 750;
        margin-top: 0.25rem;
    }

    .result-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.4rem;
        margin: 0.8rem 0;
    }

    .stTextArea textarea {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        color: #172033;
    }

    .stButton button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 2.7rem;
    }

    .stButton button[kind="primary"] {
        background: #2563EB;
        border: 1px solid #2563EB;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 5. HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="brand">Opportunity<span>Scout.</span></div>

    <div class="hero">
        <div class="eyebrow">AI-powered opportunity screening</div>
        <h1>Find opportunities.<br>Skip the uncertainty.</h1>
        <p>
            Analyse internships, hackathons and tech events.
            Extract important details and identify opportunities
            that need further verification.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# 6. DASHBOARD METRICS
# --------------------------------------------------

saved_df = load_saved_opportunities()

total_saved = len(saved_df)

if not saved_df.empty and "deadline" in saved_df.columns:
    active_count = sum(
        check_deadline(str(x)) == "Active"
        for x in saved_df["deadline"]
    )
else:
    active_count = 0

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown(
        f"""
        <div class="metric-box">
            <div class="metric-label">Saved opportunities</div>
            <div class="metric-number">{total_saved}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m2:
    st.markdown(
        f"""
        <div class="metric-box">
            <div class="metric-label">Active deadlines</div>
            <div class="metric-number">{active_count}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m3:
    st.markdown(
        f"""
        <div class="metric-box">
            <div class="metric-label">Today's date</div>
            <div class="metric-number">
                {date.today().strftime("%d %b")}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# 7. MAIN INPUT SECTION
# --------------------------------------------------

st.write("")
st.markdown("### Analyse an opportunity")
st.caption(
    "Paste an internship, hackathon or workshop announcement below."
)

EXAMPLES = {
    "Free Hackathon": (
        "National AI Hackathon for B.E./B.Tech students. "
        "Open to second-year and above CSE students. "
        "No registration fee. Prizes up to Rs 50,000. "
        "Register before 2027-01-20."
    ),

    "Expired Workshop": (
        "Free hands-on Python and AI workshop for CSE students. "
        "Register before 2026-10-01."
    ),

    "Paid Internship": (
        "Python internship with certificate. "
        "Open to all students. Registration fee Rs 799. "
        "Apply before 2027-01-10."
    ),
}

if "post_text" not in st.session_state:
    st.session_state.post_text = ""

st.markdown(
    '<div class="section-label">TRY AN EXAMPLE</div>',
    unsafe_allow_html=True,
)

example_cols = st.columns(3)

for col, (label, content) in zip(example_cols, EXAMPLES.items()):
    with col:
        if st.button(label, use_container_width=True):
            st.session_state.post_text = content

raw_text = st.text_area(
    "Opportunity announcement",
    key="post_text",
    height=190,
    placeholder="Paste the complete opportunity announcement here...",
)

run_agent = st.button(
    "✦ Analyse opportunity",
    type="primary",
    use_container_width=True,
)


# --------------------------------------------------
# 8. AGENT OUTPUT
# --------------------------------------------------

if run_agent:

    if not raw_text.strip():
        st.warning("Please paste an announcement first.")

    elif not api_key:
        st.error(
            "Gemini API key not found. Add GEMINI_API_KEY "
            "to Streamlit Secrets or your .env file."
        )

    else:
        try:
            with st.spinner("Gemini is analysing the announcement..."):

                data = extract_opportunity(raw_text)

            deadline_status = check_deadline(data.deadline)

            st.divider()
            st.markdown("### Analysis results")

            st.markdown(f"#### {data.title}")

            # Status
            if deadline_status == "Expired":
                st.warning(
                    f"Deadline expired on {data.deadline}."
                )

            elif deadline_status == "Unknown":
                st.warning(
                    "Deadline could not be confirmed."
                )

            elif data.needs_verification or data.risk_flags:
                st.warning(
                    "This opportunity needs further verification."
                )

            else:
                st.success(
                    "No immediate warning identified from the supplied text."
                )

            # Details
            c1, c2, c3 = st.columns(3)

            c1.metric("Opportunity type", data.kind)
            c2.metric("Deadline", data.deadline)
            c3.metric("Payment status", data.payment_status.title())

            st.markdown("#### Opportunity details")

            with st.container(border=True):
                st.markdown("**Eligibility**")
                st.write(data.eligibility)

                st.divider()

                st.markdown("**Fee / Stipend**")
                st.write(data.fee_or_stipend)

                st.divider()

                st.markdown("**Verification notes**")
                st.write(data.verification_reason)

                if data.risk_flags:
                    st.markdown("**Risk indicators**")
                    for flag in data.risk_flags:
                        st.markdown(f"- {flag}")
                else:
                    st.write("No specific risk indicators extracted.")

            # Save only active opportunities without flagged concerns.
            can_save = (
                deadline_status == "Active"
                and not data.needs_verification
                and not data.risk_flags
            )

            if can_save:
                if st.button("＋ Save to my tracker"):
                    if save_opportunity(data):
                        st.success("Opportunity saved successfully!")
                    else:
                        st.info("This opportunity is already saved.")

            else:
                st.info(
                    "This opportunity was not automatically saved. "
                    "Review its deadline and verification details first."
                )

            with st.expander("View structured AI output"):
                st.json(data.model_dump())

        except Exception as e:
            st.error(
                "Something went wrong while analysing the announcement."
            )
            st.caption(str(e))


# --------------------------------------------------
# 9. SAVED OPPORTUNITIES TRACKER
# --------------------------------------------------

st.divider()

st.markdown("### Your opportunity tracker")

st.caption(
    "Keep track of the opportunities you have saved."
)

saved_df = load_saved_opportunities()

if not saved_df.empty:

    search = st.text_input(
        "Search saved opportunities",
        placeholder="Search by title..."
    )

    display_df = saved_df.copy()

    if search:
        display_df = display_df[
            display_df["title"].astype(str).str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = saved_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "↓ Download opportunities CSV",
        data=csv_data,
        file_name="saved_opportunities.csv",
        mime="text/csv",
    )

else:
    st.info(
        "Your tracker is empty. Analyse and save an opportunity "
        "to see it here."
    )


# --------------------------------------------------
# 10. FOOTER
# --------------------------------------------------

st.write("")

st.markdown(
    """
    <div style="
        text-align:center;
        padding: 1.5rem 0;
        color:#94A3B8;
        font-size:0.8rem;
        border-top:1px solid #E2E8F0;
    ">
        OpportunityScout · Built with Python, Gemini AI & Streamlit
        <br><br>
        AI-generated information should always be independently verified.
    </div>
    """,
    unsafe_allow_html=True,
)
