from fastapi import FastAPI
import gspread
from google.oauth2.service_account import Credentials
import json
import os

app = FastAPI()

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets"
]

CREDS = Credentials.from_service_account_file(
    os.getenv("GOOGLE_CREDS_PATH"),
    scopes=SCOPES
)

client = gspread.authorize(CREDS)

RAW_SHEET_ID = os.getenv("RAW_SHEET_ID")
TLL_SHEET_ID = os.getenv("TLL_SHEET_ID")


@app.get("/")
def home():
    return {"status": "Lead Router Running"}


@app.get("/test")
def test_lead_processing():

    raw_spreadsheet = client.open_by_key(RAW_SHEET_ID)
    raw_tab = raw_spreadsheet.worksheet("Forms")

    tll_spreadsheet = client.open_by_key(TLL_SHEET_ID)
    viatical_tab = tll_spreadsheet.worksheet("Viatical")

    rows = raw_tab.get_all_values()

    if len(rows) < 2:
        return {"message": "No leads found"}

    latest_row = rows[-1]

    raw_json = latest_row[1]

    lead = json.loads(raw_json)

    full_name = lead.get("name", "").split(" ")

    first_name = full_name[0] if len(full_name) > 0 else ""
    last_name = full_name[-1] if len(full_name) > 1 else ""

    new_row = [
        lead.get("timestamp", ""),
        lead.get("lead_id", ""),
        lead.get("site", ""),
        first_name,
        last_name,
        lead.get("email", ""),
        lead.get("cell_phone_number", ""),
        lead.get("diagnosis", ""),
        lead.get("stage", ""),
        lead.get("diagnosis_date", ""),
        lead.get("policy_value", ""),
        lead.get("best_time_to_discuss_potential_claim", ""),
        "",
        lead.get("xxTrustedFormCertUrl", ""),
        lead.get("ip_address", ""),
        lead.get("utm_source", ""),
        lead.get("utm_medium", ""),
        lead.get("utm_campaign", ""),
        lead.get("utm_content", ""),
        lead.get("utm_term", ""),
        lead.get("utm_id", ""),
        lead.get("gclid", ""),
        lead.get("ttclid", ""),
        lead.get("fbclid", "")
    ]

    viatical_tab.append_row(new_row)

    return {
        "success": True,
        "lead_id": lead.get("lead_id")
    }
