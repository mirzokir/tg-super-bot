import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
from loguru import logger

from config import settings
from database.models import Application

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

HEADERS = [
    "ID", "Sana", "Ism Familiya", "Telefon", "Yosh", "Ta'lim", "Yo'nalish",
    "Pasport", "Sertifikat", "Sertifikat ball", "Imtihon sanasi",
    "Bog'lanish vaqti", "Email", "To'lov usuli", "Holat", "Operator ID",
    "Telegram user ID", "Telegram username", "Telegram ism", "Telegram familiya",
]

STATUS_COLUMN = 15


def _get_sheet():
    if not settings.GOOGLE_CREDENTIALS_FILE or not settings.GOOGLE_SHEET_ID:
        return None
    try:
        creds = Credentials.from_service_account_file(settings.GOOGLE_CREDENTIALS_FILE, scopes=SCOPES)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(settings.GOOGLE_SHEET_ID).sheet1
        return sheet
    except Exception as e:
        logger.warning(f"Google Sheets connection failed: {e}")
        return None


async def save_to_sheets(app: Application, user=None):
    """Save or update application row in Google Sheets."""
    from utils.telegram_profile import telegram_row_for_sheets

    sheet = _get_sheet()
    if not sheet:
        return

    try:
        # Ensure headers (extend existing sheet with Telegram columns if needed)
        first_row = sheet.row_values(1)
        if not first_row or first_row[0] != "ID":
            sheet.insert_row(HEADERS, 1)
        elif "Telegram user ID" not in first_row:
            end_col = chr(ord("A") + len(HEADERS) - 1)
            sheet.update(f"A1:{end_col}1", [HEADERS])

        cert_info = app.cert_type or "Yo'q"
        if app.cert_level:
            cert_info += f" ({app.cert_level})"

        passport_info = app.passport_number or "—"
        if not passport_info or passport_info == "—":
            if app.passport_file_ids:
                try:
                    import json
                    ids = json.loads(app.passport_file_ids)
                    passport_info = f"Rasm ({len(ids)} ta)" if ids else "Rasm"
                except (json.JSONDecodeError, TypeError):
                    passport_info = "Rasm"

        tg_cols = telegram_row_for_sheets(user)
        row_data = [
            str(app.id),
            app.created_at.strftime("%d.%m.%Y %H:%M") if app.created_at else "",
            app.full_name or "",
            app.phone or "",
            str(app.age or ""),
            app.education or "",
            app.direction or "",
            passport_info,
            cert_info,
            app.cert_result or app.cert_level or "",
            app.exam_date or "",
            app.contact_time or "",
            app.email or "",
            app.payment_method or "",
            app.status.value if app.status else "",
            str(app.operator_id or ""),
            *tg_cols,
        ]

        # Check if row with this ID exists
        try:
            cell = sheet.find(str(app.id))
            if cell:
                end_col = chr(ord("A") + len(row_data) - 1)
                sheet.update(f"A{cell.row}:{end_col}{cell.row}", [row_data])
                return
        except Exception:
            pass

        # Append new row
        sheet.append_row(row_data)
        logger.info(f"✅ Application #{app.id} saved to Google Sheets")

    except Exception as e:
        logger.error(f"Google Sheets error: {e}")


async def update_status_in_sheets(app_id: int, new_status: str):
    """Update just the status column for an application."""
    sheet = _get_sheet()
    if not sheet:
        return
    try:
        cell = sheet.find(str(app_id))
        if cell:
            sheet.update_cell(cell.row, STATUS_COLUMN, new_status)
    except Exception as e:
        logger.error(f"Sheets status update error: {e}")
