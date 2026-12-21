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
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def get_api_key():
    """Read the Gemini key from Streamlit Secrets or local .env."""
    try:
        return st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
    except Exception:
        return os.getenv("GEMINI_API_KEY")


api_key = get_api_key()
client = genai.Client(api_key=api_key) if api_key else None


# ==================================================
# 2. STRUCTURED AI OUTPUT
