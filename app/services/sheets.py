# Google Sheets service (optional export — SQLite is source of truth)

import os

import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", "")


SHEET_HEADERS = [
    "UUID",
    "Name",
    "Address",
    "Phone",
    "Website",
    "Email",
    "Latitude",
    "Longitude",
    "Query",
    "Created At",
]

_sheet = None
_headers_initialized = False


def sheets_export_enabled() -> bool:
    return os.getenv("ENABLE_SHEETS_EXPORT", "false").lower() in {"1", "true", "yes"}


def get_sheet():
    global _sheet
    if _sheet is not None:
        return _sheet

    if not SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID is not set in environment")

    creds_path = os.path.join(os.path.dirname(__file__), "..", "..", "credentials.json")
    if not os.path.exists(creds_path):
        creds_path = "credentials.json"

    if not os.path.exists(creds_path):
        raise FileNotFoundError(f"credentials.json not found at {creds_path}")

    creds = Credentials.from_service_account_file(
        creds_path,
        scopes=SCOPES,
    )
    client = gspread.authorize(creds)
    _sheet = client.open_by_key(SPREADSHEET_ID).sheet1
    return _sheet


def ensure_headers(sheet) -> None:
    """Ensure Google Sheet has the full 10-column header row."""
    global _headers_initialized
    if _headers_initialized:
        return

    try:
        first_row = sheet.row_values(1)
        if not first_row:
            sheet.insert_row(SHEET_HEADERS, index=1)
        elif len(first_row) < len(SHEET_HEADERS):
            sheet.update(range_name=f"A1:J1", values=[SHEET_HEADERS])
        _headers_initialized = True
    except Exception as e:
        print(f"⚠️ Could not verify/update sheet headers: {e}")


def append_row(row):
    global _sheet
    if not sheets_export_enabled():
        return False

    try:
        sheet = get_sheet()
        ensure_headers(sheet)
        sheet.append_row(row)
        print(f"✅ Successfully appended row to Google Sheets: {row[1] if len(row) > 1 else 'N/A'}")
        return True
    except Exception as e:
        _sheet = None  # Reset client cache on failure to allow clean reconnection
        print(f" Error appending row to Google Sheets: {e}")
        print(f"   Row data: {row}")
        raise


def read_all():
    global _sheet
    try:
        sheet = get_sheet()
        ensure_headers(sheet)
        return sheet.get_all_records()
    except Exception as e:
        _sheet = None
        print(f" Error reading from Google Sheets: {e}")
        return []

