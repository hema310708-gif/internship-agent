import os
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

class Opportunity(BaseModel):
    title: str
    kind: str              # e.g., internship, hackathon, workshop
    deadline: str          # YYYY-MM-DD or "Unknown"
    eligibility: str       # e.g., 2nd year CSE, all years
    fee_or_stipend: str    # e.g., Free, Paid, asks for fee
    is_paid_scam: bool

sample_post = """
Urgent!! Summer AI Intern opening for CSE students. Apply before 2027-01-15.
Pay Rs 499 registration fee to confirm your seat and certificate.
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"Extract structured details from this post:\n{sample_post}",
    config={
        "response_mime_type": "application/json",
        "response_schema": Opportunity,
    },
)

print(response.text)