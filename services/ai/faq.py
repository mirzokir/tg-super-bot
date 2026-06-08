"""Keyword FAQ shortcuts before calling a paid AI provider."""

FAQ_ANSWERS = {
    "payment": (
        "Registration fee is paid via PayMe or Click in the bot. "
        "Choose a payment method during registration and upload the receipt."
    ),
    "passport": (
        "Upload a clear passport photo (jpg/png, up to 5 MB) or enter the passport number "
        "in format AA1234567 during registration."
    ),
    "exam": "Select an available exam date during registration in the bot.",
    "documents": (
        "Typically required: passport, school diploma, English certificate (if any), "
        "and a 3x4 photo. See the Document Guide section in the bot."
    ),
    "contact": "For detailed questions, contact the admissions office via the Consultation section.",
}


def find_faq_answer(message: str) -> str | None:
    text = message.lower().strip()

    if any(w in text for w in ("payme", "payment", "pay", "оплата", "оплатить", "to'lov", "tolov", "тўлов")):
        return FAQ_ANSWERS["payment"]

    if any(w in text for w in ("passport", "паспорт", "pasport")):
        return FAQ_ANSWERS["passport"]

    if any(w in text for w in ("exam", "экзамен", "imtihon")):
        return FAQ_ANSWERS["exam"]

    if any(w in text for w in ("documents", "документы", "hujjat", "hujjatlar", "document")):
        return FAQ_ANSWERS["documents"]

    if any(w in text for w in ("contact", "admin", "админ", "оператор", "operator", "help")):
        return FAQ_ANSWERS["contact"]

    return None
