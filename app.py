import os
from datetime import date, datetime
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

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

st.title("Tech Event & Internship Filter")
raw_text = st.text_area("Paste opportunity text here:", height=150)

if st.button("Analyze Post") and raw_text.strip():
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
        st.error(f"SKIP: Possible paid scam ({data.fee_or_stipend})")
    elif is_expired(data.deadline):
        st.warning(f"EXPIRED: Deadline was {data.deadline}")
    else:
        st.success("LOOKS LEGIT & OPEN — Saved to tracker!")
        save_opportunity(data)

    st.json(data.model_dump())

if os.path.exists(CSV_FILE):
    st.subheader("Saved Opportunities")
    st.dataframe(pd.read_csv(CSV_FILE), use_container_width=True)