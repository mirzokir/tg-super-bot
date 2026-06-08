"""
news_service.py — multilingual news post helpers and categories.
"""
import json

from database.models import Language, NewsPost


FALLBACK_ORDER = (Language.RU, Language.UZ, Language.EN)

NEWS_CATEGORIES = {
    "general":      {"emoji": "📢", "uz": "Umumiy yangiliklar",      "ru": "Общие новости",        "en": "General news"},
    "exams":        {"emoji": "📝", "uz": "Imtihonlar",              "ru": "Экзамены",             "en": "Exams"},
    "payment":      {"emoji": "💳", "uz": "To'lov",                  "ru": "Оплата",               "en": "Payment"},
    "documents":    {"emoji": "📄", "uz": "Hujjatlar",               "ru": "Документы",            "en": "Documents"},
    "deadlines":    {"emoji": "⏰", "uz": "Muddatlar",               "ru": "Дедлайны",             "en": "Deadlines"},
    "exam_results": {"emoji": "🎓", "uz": "Imtihon natijalari",      "ru": "Результаты экзаменов", "en": "Exam results"},
    "events":       {"emoji": "🎉", "uz": "Tadbirlar",               "ru": "Мероприятия",          "en": "Events"},
    "important":    {"emoji": "⚠️", "uz": "Muhim e'lonlar",          "ru": "Важные объявления",    "en": "Important announcements"},
}


def category_label(key: str, lang: Language) -> str:
    cat = NEWS_CATEGORIES.get(key, NEWS_CATEGORIES["general"])
    name = cat.get(lang.value) or cat.get("ru", key)
    return f"{cat.get('emoji', '📰')} {name}"


def category_button_text(key: str, lang: Language) -> str:
    cat = NEWS_CATEGORIES.get(key, NEWS_CATEGORIES["general"])
    name = cat.get(lang.value) or cat.get("ru", key)
    return f"{cat.get('emoji', '📰')} {name[:28]}"


def _load_json(raw: str | None, default: dict | None = None) -> dict:
    default = default or {"uz": "", "ru": "", "en": ""}
    if not raw:
        return default.copy()
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return {**default, **data}
    except (json.JSONDecodeError, TypeError):
        pass
    return default.copy()


def localized_field(raw_json: str | None, lang: Language) -> str:
    data = _load_json(raw_json)
    val = (data.get(lang.value) or "").strip()
    if val:
        return val
    for fb in FALLBACK_ORDER:
        val = (data.get(fb.value) or "").strip()
        if val:
            return val
    return ""


def news_field(post: NewsPost, field: str, lang: Language) -> str:
    mapping = {
        "title": post.title_json,
        "short_desc": post.short_desc_json,
        "body": post.body_json,
    }
    return localized_field(mapping.get(field), lang)


def has_lang_content(post: NewsPost, lang: Language) -> bool:
    return bool(news_field(post, "title", lang) or news_field(post, "body", lang))


def format_news_message(post: NewsPost, lang: Language) -> str:
    title = news_field(post, "title", lang)
    short = news_field(post, "short_desc", lang)
    body = news_field(post, "body", lang)
    cat = category_label(getattr(post, "category", "general") or "general", lang)
    lines = [f"📰 <b>{title}</b>"]
    lines.append(f"\n🏷 <i>{cat}</i>")
    if short:
        lines.append(f"\n<i>{short}</i>")
    if body:
        lines.append(f"\n{body}")
    if post.published_at:
        dt = post.published_at.strftime("%d.%m.%Y %H:%M")
        lines.append(f"\n\n🕒 {dt}")
    if post.attachment_type == "link":
        meta = _load_json(post.attachment_meta, {})
        link = meta.get("url", "")
        if link:
            lines.append(f"\n🔗 <a href=\"{link}\">{link}</a>")
    return "".join(lines)


def dumps_localized(data: dict) -> str:
    return json.dumps(
        {k: (data.get(k) or "") for k in ("uz", "ru", "en")},
        ensure_ascii=False,
    )


def build_news_preview(post: NewsPost, lang: Language) -> str:
    status = "✅" if post.is_active else "🚫"
    pin = "📌 " if post.is_pinned else ""
    imp = "⚠️ " if post.is_important and not post.is_pinned else ""
    cat = NEWS_CATEGORIES.get(getattr(post, "category", "general") or "general", {})
    emoji = cat.get("emoji", "📰")
    title = news_field(post, "title", lang) or f"#{post.id}"
    return f"{status} {pin}{imp}{emoji} {title[:36]}"


def attachment_meta_from_message(message) -> tuple[str | None, str | None]:
    import json as _json
    if message.photo:
        return "photo", _json.dumps({"file_id": message.photo[-1].file_id}, ensure_ascii=False)
    if message.document:
        return "document", _json.dumps({
            "file_id": message.document.file_id,
            "file_name": message.document.file_name or "file",
        }, ensure_ascii=False)
    return None, None
