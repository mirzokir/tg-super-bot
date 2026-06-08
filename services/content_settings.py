"""
content_settings.py — runtime-configurable bot content (no code changes needed).

All institution-specific content is stored in BotSettings as JSON strings.
Super Admin edits values via Telegram; consumers read through helpers here.
"""
import json
import re
from typing import Any, Optional

from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Language
from database.repository import get_setting, set_setting

# ── Default content (used on first run and as fallback) ───────────────────────

DEFAULT_UNIVERSITY_NAME = {
    "uz": "Universitet",
    "ru": "Университет",
    "en": "University",
}

DEFAULT_WELCOME = {
    "uz": (
        "👋 Assalomu alaykum!\n\n"
        "Siz <b>{university_name}</b>ning rasmiy Telegram botiga xush kelibsiz.\n\n"
        "Quyidagi bo'limlardan birini tanlang:"
    ),
    "ru": (
        "👋 Добро пожаловать!\n\n"
        "Вы находитесь в официальном Telegram-боте <b>{university_name}</b>.\n\n"
        "Выберите один из разделов:"
    ),
    "en": (
        "👋 Welcome!\n\n"
        "You are in the official Telegram bot of <b>{university_name}</b>.\n\n"
        "Please choose a section:"
    ),
}

DEFAULT_DESCRIPTION = {
    "uz": "Rasmiy qabul boti — ariza topshirish, FAQ va konsultatsiya.",
    "ru": "Официальный admission-бот — подача заявки, FAQ и консультация.",
    "en": "Official admission bot — apply, FAQ, and consultation.",
}

DEFAULT_CONTACTS = {
    "phone": "+998 71 XXX-XX-XX",
    "email": "admission@university.uz",
    "address": {"uz": "Toshkent", "ru": "Ташкент", "en": "Tashkent"},
    "hours": {"uz": "Du-Ju 09:00-18:00", "ru": "Пн-Пт 09:00-18:00", "en": "Mon-Fri 09:00-18:00"},
    "telegram_url": "",
    "website_url": "",
}

DEFAULT_PROGRAMS = [
    {"id": "it", "emoji": "💻", "name": {"uz": "IT", "ru": "IT", "en": "IT"}},
    {"id": "ai_ds", "emoji": "🤖", "name": {"uz": "AI & Data Science", "ru": "AI & Data Science", "en": "AI & Data Science"}},
    {"id": "cyber", "emoji": "🔐", "name": {"uz": "Cybersecurity & Blockchain", "ru": "Cybersecurity & Blockchain", "en": "Cybersecurity & Blockchain"}},
    {"id": "business", "emoji": "📊", "name": {"uz": "Business Administration", "ru": "Business Administration", "en": "Business Administration"}},
    {"id": "economics", "emoji": "💰", "name": {"uz": "Economics", "ru": "Economics", "en": "Economics"}},
    {"id": "tourism", "emoji": "✈️", "name": {"uz": "Tourism", "ru": "Tourism", "en": "Tourism"}},
    {"id": "english", "emoji": "🇬🇧", "name": {"uz": "English Language", "ru": "English Language", "en": "English Language"}},
]

DEFAULT_EXAM_DATES = ["13.05.2026", "10.06.2026", "24.06.2026", "15.07.2026"]

DEFAULT_FAQ = {
    "uz": [
        ("🎓 Qaysi yo'nalishlar bor?", "Universitetda bir nechta yo'nalish mavjud. Ro'yxatdan o'tishda yo'nalishlarni ko'rishingiz mumkin."),
        ("📊 Ballar qanday?", "Qabul imtihoni ingliz tili va asosiy fan bo'yicha o'tkaziladi. Minimal ball: 50/100."),
        ("💰 Narxi qancha?", "O'quv yili narxi yo'nalishga qarab farq qiladi. To'liq ma'lumot uchun qabul komissiyasiga murojaat qiling."),
        ("📄 Qanday hujjatlar kerak?", "Pasport, IELTS/CEFR sertifikati (agar bo'lsa), maktab attestati, 3x4 fotosurat."),
        ("📅 Qabul muddatlari qachon?", "Imtihon sanalari Super Admin panel orqali yangilanadi."),
        ("📝 Imtihon qanday o'tadi?", "Imtihon test shaklida o'tkaziladi. Davomiyligi: 2 soat."),
        ("📞 Qabul komissiyasi bilan qanday bog'lanish?", "Kontaktlar bo'limida telefon, email va manzil ko'rsatilgan."),
    ],
    "ru": [
        ("🎓 Какие специальности есть?", "В университете доступно несколько направлений. Полный список — при подаче заявки."),
        ("📊 Какие проходные баллы?", "Вступительный экзамен по английскому и профильному предмету. Минимальный балл: 50/100."),
        ("💰 Сколько стоит обучение?", "Стоимость зависит от специальности. Подробности — в приёмной комиссии."),
        ("📄 Какие документы нужны?", "Паспорт, сертификат IELTS/CEFR (при наличии), аттестат, фото 3x4."),
        ("📅 Когда дедлайны?", "Даты экзаменов обновляются через панель Super Admin."),
        ("📝 Как проходит экзамен?", "Экзамен в формате теста. Продолжительность: 2 часа."),
        ("📞 Как связаться с приёмной комиссией?", "Контакты указаны в разделе «Консультация»."),
    ],
    "en": [
        ("🎓 What programs are available?", "Several programs are available. See the full list when applying."),
        ("📊 What are the passing scores?", "Entrance exam covers English and a core subject. Minimum score: 50/100."),
        ("💰 How much does it cost?", "Tuition varies by program. Contact admissions for details."),
        ("📄 What documents are required?", "Passport, IELTS/CEFR certificate (if available), school diploma, 3x4 photo."),
        ("📅 When are the deadlines?", "Exam dates are updated via the Super Admin panel."),
        ("📝 How does the exam work?", "The exam is a test format. Duration: 2 hours."),
        ("📞 How to contact admissions?", "Contacts are shown in the Consultation section."),
    ],
}

DEFAULT_GUIDE = {
    "uz": (
        "📋 <b>Hujjat topshirish yo'riqnomasi</b>\n\n"
        "Quyidagi bosqichlarni ketma-ket bajaring:\n\n"
        "1️⃣ Shaxsiy ma'lumotlarni to'ldiring\n"
        "2️⃣ Yo'nalishni tanlang\n"
        "3️⃣ Pasportni yuklang\n"
        "4️⃣ Sertifikat ma'lumotlari\n"
        "5️⃣ Imtihon kunini tanlang\n"
        "6️⃣ Ro'yxatdan o'tish to'lovini amalga oshiring\n"
        "7️⃣ To'lov chekini yuboring\n"
        "8️⃣ Arizangiz ko'rib chiqilishini kuting\n\n"
        "⏱ O'rtacha ko'rib chiqish muddati: 1-2 ish kuni"
    ),
    "ru": (
        "📋 <b>Гайд по подаче документов</b>\n\n"
        "Выполните следующие шаги:\n\n"
        "1️⃣ Заполните личные данные\n"
        "2️⃣ Выберите направление\n"
        "3️⃣ Загрузите паспорт\n"
        "4️⃣ Данные сертификата\n"
        "5️⃣ Выберите дату экзамена\n"
        "6️⃣ Оплатите регистрационный взнос\n"
        "7️⃣ Загрузите чек\n"
        "8️⃣ Ожидайте рассмотрения\n\n"
        "⏱ Среднее время: 1-2 рабочих дня"
    ),
    "en": (
        "📋 <b>Document Submission Guide</b>\n\n"
        "Follow these steps:\n\n"
        "1️⃣ Fill in personal details\n"
        "2️⃣ Choose your program\n"
        "3️⃣ Upload passport\n"
        "4️⃣ Certificate details\n"
        "5️⃣ Select exam date\n"
        "6️⃣ Pay registration fee\n"
        "7️⃣ Upload receipt\n"
        "8️⃣ Wait for review\n\n"
        "⏱ Average review: 1-2 business days"
    ),
}

DEFAULT_PAYME_INSTRUCTIONS = {
    "uz": (
        "📋 <b>PayMe orqali qo'lda to'lash:</b>\n\n"
        "1️⃣ PayMe ilovasini oching\n"
        "2️⃣ Qidiruv tugmasini bosing\n"
        "3️⃣ <b>«{merchant_search}»</b> deb yozing\n"
        "4️⃣ <b>«{merchant_name}»</b> ni tanlang\n"
        "5️⃣ Maydonlarni to'ldiring va to'lov summasi: <b>{amount} so'm</b>\n"
        "6️⃣ To'lovni amalga oshiring\n"
        "7️⃣ Chekni ushbu botga yuboring 👇"
    ),
    "ru": (
        "📋 <b>Оплата через PayMe:</b>\n\n"
        "1️⃣ Откройте PayMe\n"
        "2️⃣ Найдите <b>«{merchant_search}»</b>\n"
        "3️⃣ Выберите <b>«{merchant_name}»</b>\n"
        "4️⃣ Сумма: <b>{amount} сум</b>\n"
        "5️⃣ Отправьте чек в этот бот 👇"
    ),
    "en": (
        "📋 <b>Manual PayMe payment:</b>\n\n"
        "1️⃣ Open PayMe\n"
        "2️⃣ Search for <b>«{merchant_search}»</b>\n"
        "3️⃣ Select <b>«{merchant_name}»</b>\n"
        "4️⃣ Amount: <b>{amount} UZS</b>\n"
        "5️⃣ Send receipt to this bot 👇"
    ),
}

DEFAULT_CLICK_INSTRUCTIONS = {
    "uz": (
        "📋 <b>Click orqali to'lash:</b>\n\n"
        "1️⃣ Click ilovasini oching\n"
        "2️⃣ «To'lovlar» bo'limiga o'ting\n"
        "3️⃣ <b>«{merchant_name}»</b> ni toping\n"
        "4️⃣ Summa: <b>{amount} so'm</b>\n"
        "5️⃣ Chekni botga yuboring 👇"
    ),
    "ru": (
        "📋 <b>Оплата через Click:</b>\n\n"
        "1️⃣ Откройте Click\n"
        "2️⃣ Найдите <b>«{merchant_name}»</b>\n"
        "3️⃣ Сумма: <b>{amount} сум</b>\n"
        "4️⃣ Отправьте чек в бот 👇"
    ),
    "en": (
        "📋 <b>Manual Click payment:</b>\n\n"
        "1️⃣ Open Click\n"
        "2️⃣ Search for <b>«{merchant_name}»</b>\n"
        "3️⃣ Amount: <b>{amount} UZS</b>\n"
        "4️⃣ Send receipt to this bot 👇"
    ),
}

DEFAULT_PAYMENT_MERCHANT = {
    "payme_search": "University",
    "payme_name": "UNIVERSITY ADMISSION",
    "click_name": "University Admission",
}

DEFAULT_AI_PROMPT = """You are an admission assistant for {university_name}.
You answer ONLY questions related to admission, programs, fees, documents, exams, and campus life.
If unrelated, politely redirect to the admissions office.
Respond in the same language the user writes in (Uzbek, Russian, or English).
Keep answers concise."""

DEFAULT_NEWS = {"uz": "", "ru": "", "en": ""}

DEFAULT_REQUIRED_DOCS = {
    "uz": "Pasport, attestat, sertifikat (agar bo'lsa), 3x4 foto.",
    "ru": "Паспорт, аттестат, сертификат (при наличии), фото 3x4.",
    "en": "Passport, diploma, certificate (if any), 3x4 photo.",
}

DEFAULT_ADMISSION_RULES = {
    "uz": "Qabul qoidalari universitet tomonidan belgilanadi.",
    "ru": "Правила приёма устанавливаются университетом.",
    "en": "Admission rules are set by the university.",
}

JSON_DEFAULTS: dict[str, Any] = {
    "university_name": DEFAULT_UNIVERSITY_NAME,
    "university_description": DEFAULT_DESCRIPTION,
    "welcome_message": DEFAULT_WELCOME,
    "contacts": DEFAULT_CONTACTS,
    "programs": DEFAULT_PROGRAMS,
    "exam_dates": DEFAULT_EXAM_DATES,
    "faq": DEFAULT_FAQ,
    "guide_text": DEFAULT_GUIDE,
    "payme_instructions": DEFAULT_PAYME_INSTRUCTIONS,
    "click_instructions": DEFAULT_CLICK_INSTRUCTIONS,
    "payment_merchant": DEFAULT_PAYMENT_MERCHANT,
    "ai_system_prompt": DEFAULT_AI_PROMPT,
    "news": DEFAULT_NEWS,
    "required_documents": DEFAULT_REQUIRED_DOCS,
    "admission_rules": DEFAULT_ADMISSION_RULES,
}

STRING_DEFAULTS = {
    "payment_amount": "200000",
    "stats_visible_to": "admin",
}


# ── Low-level helpers ─────────────────────────────────────────────────────────

async def _get_json(db: AsyncSession, key: str, default: Any) -> Any:
    raw = await get_setting(db, key)
    if raw:
        try:
            return json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            pass
    return default


async def _set_json(db: AsyncSession, key: str, value: Any) -> None:
    await set_setting(db, key, json.dumps(value, ensure_ascii=False))


async def seed_default_content(db: AsyncSession) -> None:
    """Insert default content keys if missing (safe on every startup)."""
    for key, default in JSON_DEFAULTS.items():
        if await get_setting(db, key) is None:
            await _set_json(db, key, default)
    for key, default in STRING_DEFAULTS.items():
        if await get_setting(db, key) is None:
            await set_setting(db, key, default)


def _lang_key(lang: Language) -> str:
    return lang.value if isinstance(lang, Language) else str(lang)


def _localized(d: dict, lang: Language, fallback: str = "") -> str:
    return d.get(_lang_key(lang)) or d.get("ru") or d.get("en") or fallback


# ── Public getters ────────────────────────────────────────────────────────────

async def get_university_name(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "university_name", DEFAULT_UNIVERSITY_NAME)
    return _localized(data, lang, "University")


async def get_welcome(db: AsyncSession, lang: Language) -> str:
    template = await _get_json(db, "welcome_message", DEFAULT_WELCOME)
    text = _localized(template, lang)
    name = await get_university_name(db, lang)
    try:
        return text.format(university_name=name)
    except (KeyError, ValueError):
        return text


async def get_description(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "university_description", DEFAULT_DESCRIPTION)
    return _localized(data, lang)


async def get_contacts(db: AsyncSession) -> dict:
    return await _get_json(db, "contacts", DEFAULT_CONTACTS)


async def get_programs(db: AsyncSession) -> list[dict]:
    return await _get_json(db, "programs", DEFAULT_PROGRAMS)


def get_program_name(program: dict, lang: Language) -> str:
    names = program.get("name", {})
    if isinstance(names, str):
        return names
    return _localized(names, lang, program.get("id", ""))


async def get_exam_dates(db: AsyncSession) -> list[str]:
    dates = await _get_json(db, "exam_dates", DEFAULT_EXAM_DATES)
    return dates if isinstance(dates, list) else DEFAULT_EXAM_DATES


async def get_faq(db: AsyncSession, lang: Language) -> list[tuple[str, str]]:
    data = await _get_json(db, "faq", DEFAULT_FAQ)
    items = data.get(_lang_key(lang), data.get("ru", []))
    return [(q, a) for q, a in items]


async def get_guide(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "guide_text", DEFAULT_GUIDE)
    return _localized(data, lang)


async def get_payme_instructions(db: AsyncSession, lang: Language, amount: str) -> str:
    template = await _get_json(db, "payme_instructions", DEFAULT_PAYME_INSTRUCTIONS)
    merchant = await _get_json(db, "payment_merchant", DEFAULT_PAYMENT_MERCHANT)
    text = _localized(template, lang)
    return text.format(
        amount=amount,
        merchant_search=merchant.get("payme_search", "University"),
        merchant_name=merchant.get("payme_name", "UNIVERSITY"),
    )


async def get_click_instructions(db: AsyncSession, lang: Language, amount: str) -> str:
    template = await _get_json(db, "click_instructions", DEFAULT_CLICK_INSTRUCTIONS)
    merchant = await _get_json(db, "payment_merchant", DEFAULT_PAYMENT_MERCHANT)
    text = _localized(template, lang)
    return text.format(
        amount=amount,
        merchant_name=merchant.get("click_name", "University"),
    )


async def get_ai_prompt(db: AsyncSession, lang: Language | None = None) -> str:
    raw = await get_setting(db, "ai_system_prompt")
    template = raw if raw else DEFAULT_AI_PROMPT
    name = await get_university_name(db, lang or Language.EN)
    try:
        return template.format(university_name=name)
    except (KeyError, ValueError):
        return template


async def get_news(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "news", DEFAULT_NEWS)
    return _localized(data, lang)


async def get_required_documents(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "required_documents", DEFAULT_REQUIRED_DOCS)
    return _localized(data, lang)


async def get_admission_rules(db: AsyncSession, lang: Language) -> str:
    data = await _get_json(db, "admission_rules", DEFAULT_ADMISSION_RULES)
    return _localized(data, lang)


async def set_university_name(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "university_name", DEFAULT_UNIVERSITY_NAME.copy())
    data[lang] = value
    await _set_json(db, "university_name", data)


async def set_welcome(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "welcome_message", DEFAULT_WELCOME.copy())
    data[lang] = value
    await _set_json(db, "welcome_message", data)


async def set_contacts_field(db: AsyncSession, field: str, value: str, lang: str | None = None) -> None:
    data = await _get_json(db, "contacts", DEFAULT_CONTACTS.copy())
    if lang and field in ("address", "hours"):
        if field not in data or not isinstance(data[field], dict):
            data[field] = {}
        data[field][lang] = value
    else:
        data[field] = value
    await _set_json(db, "contacts", data)


async def add_faq_item(db: AsyncSession, lang: str, question: str, answer: str) -> None:
    data = await _get_json(db, "faq", DEFAULT_FAQ.copy())
    if lang not in data:
        data[lang] = []
    data[lang].append([question, answer])
    await _set_json(db, "faq", data)


async def remove_faq_item(db: AsyncSession, lang: str, index: int) -> bool:
    data = await _get_json(db, "faq", DEFAULT_FAQ.copy())
    items = data.get(lang, [])
    if 0 <= index < len(items):
        items.pop(index)
        data[lang] = items
        await _set_json(db, "faq", data)
        return True
    return False


async def set_guide(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "guide_text", DEFAULT_GUIDE.copy())
    data[lang] = value
    await _set_json(db, "guide_text", data)


async def add_program(db: AsyncSession, prog_id: str, emoji: str, name_uz: str, name_ru: str, name_en: str) -> None:
    programs = await get_programs(db)
    if any(p.get("id") == prog_id for p in programs):
        return
    programs.append({
        "id": prog_id,
        "emoji": emoji,
        "name": {"uz": name_uz, "ru": name_ru, "en": name_en},
    })
    await _set_json(db, "programs", programs)


async def remove_program(db: AsyncSession, prog_id: str) -> bool:
    programs = await get_programs(db)
    new_list = [p for p in programs if p.get("id") != prog_id]
    if len(new_list) == len(programs):
        return False
    await _set_json(db, "programs", new_list)
    return True


async def get_payment_merchant(db: AsyncSession) -> dict:
    return await _get_json(db, "payment_merchant", DEFAULT_PAYMENT_MERCHANT)


async def set_payment_merchant(db: AsyncSession, field: str, value: str) -> None:
    data = await _get_json(db, "payment_merchant", DEFAULT_PAYMENT_MERCHANT.copy())
    data[field] = value
    await _set_json(db, "payment_merchant", data)


async def set_payme_instructions(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "payme_instructions", DEFAULT_PAYME_INSTRUCTIONS.copy())
    data[lang] = value
    await _set_json(db, "payme_instructions", data)


async def set_click_instructions(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "click_instructions", DEFAULT_CLICK_INSTRUCTIONS.copy())
    data[lang] = value
    await _set_json(db, "click_instructions", data)


async def set_ai_prompt(db: AsyncSession, value: str) -> None:
    await set_setting(db, "ai_system_prompt", value)


async def get_ai_provider(db: AsyncSession) -> str:
    from config import settings
    from services.ai.providers import normalize_provider

    raw = await get_setting(db, "ai_provider")
    return normalize_provider(raw or settings.AI_PROVIDER)


async def set_ai_provider(db: AsyncSession, provider: str) -> None:
    from services.ai.providers import normalize_provider

    await set_setting(db, "ai_provider", normalize_provider(provider))


async def set_news(db: AsyncSession, lang: str, value: str) -> None:
    data = await _get_json(db, "news", DEFAULT_NEWS.copy())
    data[lang] = value
    await _set_json(db, "news", data)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower().strip())[:20]
    return s.strip("_") or "program"
