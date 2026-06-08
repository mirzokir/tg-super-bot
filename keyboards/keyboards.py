from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from database.models import Language, ApplicationStatus
from locales.texts import t


def remove_kb() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()


# ── Language ──────────────────────────────────────────────────────────────────

def language_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🇺🇿 O'zbek",  callback_data="lang:uz")
    builder.button(text="🇷🇺 Русский", callback_data="lang:ru")
    builder.button(text="🇬🇧 English", callback_data="lang:en")
    builder.adjust(3)
    return builder.as_markup()


# ── Main Menu ─────────────────────────────────────────────────────────────────

def main_menu_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_register",     lang), callback_data="menu:register")
    builder.button(text=t("btn_faq",          lang), callback_data="menu:faq")
    builder.button(text=t("btn_guide",        lang), callback_data="menu:guide")
    builder.button(text=t("btn_news",         lang), callback_data="menu:news")
    builder.button(text=t("btn_status",       lang), callback_data="menu:status")
    builder.button(text=t("btn_consultation", lang), callback_data="menu:consultation")
    builder.button(text=t("btn_ai_help",      lang), callback_data="menu:ai")
    builder.adjust(1)
    return builder.as_markup()


# ── Phone ─────────────────────────────────────────────────────────────────────

def phone_kb(lang: Language) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text=t("btn_share_phone", lang), request_contact=True)
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


def phone_kb_with_back(lang: Language) -> ReplyKeyboardMarkup:
    """Share-contact keyboard + «Step back» (reply; inline cannot coexist on one message)."""
    builder = ReplyKeyboardBuilder()
    builder.button(text=t("btn_share_phone", lang), request_contact=True)
    builder.button(text=t("btn_step_back", lang))
    builder.adjust(1)
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ── Education ─────────────────────────────────────────────────────────────────

def education_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("edu_school",     lang), callback_data="edu:school")
    builder.button(text=t("edu_lyceum",     lang), callback_data="edu:lyceum")
    builder.button(text=t("edu_university", lang), callback_data="edu:university")
    builder.button(text=t("edu_working",    lang), callback_data="edu:working")
    builder.button(text=t("edu_other",      lang), callback_data="edu:other")
    builder.adjust(1)
    return builder.as_markup()


# ── Direction ─────────────────────────────────────────────────────────────────

def direction_kb(programs: list, lang: Language) -> InlineKeyboardMarkup:
    """Build direction keyboard from DB-configured programs list."""
    from services.content_settings import get_program_name
    builder = InlineKeyboardBuilder()
    for prog in programs:
        pid = prog.get("id", "")
        emoji = prog.get("emoji", "🎓")
        name = get_program_name(prog, lang)
        label = f"{emoji} {name}"[:60]
        builder.button(text=label, callback_data=f"dir:{pid}")
    builder.adjust(1)
    return builder.as_markup()


# ── Passport ──────────────────────────────────────────────────────────────────

def passport_type_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_passport_image",  lang), callback_data="passport:image")
    builder.button(text=t("btn_passport_number", lang), callback_data="passport:number")
    builder.adjust(2)
    return builder.as_markup()


def passport_more_kb(lang: Language) -> InlineKeyboardMarkup:
    """Ask if user wants to add another passport photo (second side)."""
    texts = {
        Language.UZ: ("➕ Orqa tomonni ham yuklash", "✅ Tayyor"),
        Language.RU: ("➕ Добавить обратную сторону", "✅ Готово"),
        Language.EN: ("➕ Add the back side", "✅ Done"),
    }
    add_label, done_label = texts.get(lang, texts[Language.RU])
    builder = InlineKeyboardBuilder()
    builder.button(text=add_label, callback_data="passport_more:add")
    builder.button(text=done_label, callback_data="passport_more:done")
    builder.adjust(2)
    return builder.as_markup()


# ── Certificate ───────────────────────────────────────────────────────────────

def cert_type_kb(lang: Language) -> InlineKeyboardMarkup:
    no_label = {Language.UZ: "❌ Yo'q", Language.RU: "❌ Нет", Language.EN: "❌ No"}
    other_label = {Language.UZ: "📜 Boshqa", Language.RU: "📜 Другой", Language.EN: "📜 Other"}
    builder = InlineKeyboardBuilder()
    builder.button(text="🎓 IELTS",                callback_data="cert:IELTS")
    builder.button(text="🎓 CEFR",                 callback_data="cert:CEFR")
    builder.button(text=other_label.get(lang, "📜 Другой"), callback_data="cert:other")
    builder.button(text=no_label.get(lang, "❌ Нет"),       callback_data="cert:none")
    builder.adjust(2)
    return builder.as_markup()


def cefr_level_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for level in ["A1", "A2", "B1", "B2", "C1", "C2"]:
        builder.button(text=level, callback_data=f"cefr:{level}")
    builder.adjust(3)
    return builder.as_markup()


def cert_input_type_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_cert_image", lang), callback_data="cert_input:image")
    builder.button(text=t("btn_cert_id",    lang), callback_data="cert_input:id")
    builder.adjust(2)
    return builder.as_markup()


# ── Exam dates (loaded from DB dynamically if configured, else static) ────────

EXAM_DATES_DEFAULT = ["13.05.2026", "10.06.2026", "24.06.2026", "15.07.2026"]


def exam_date_kb(dates: list[str] | None = None) -> InlineKeyboardMarkup:
    dates = dates or EXAM_DATES_DEFAULT
    builder = InlineKeyboardBuilder()
    for date in dates:
        builder.button(text=f"📅 {date}", callback_data=f"exam:{date}")
    builder.adjust(2)
    return builder.as_markup()


# ── Payment ───────────────────────────────────────────────────────────────────

def payment_method_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="💳 PayMe", callback_data="pay:payme")
    builder.button(text="💳 Click", callback_data="pay:click")
    builder.adjust(2)
    return builder.as_markup()


# ── Confirm ───────────────────────────────────────────────────────────────────

def confirm_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_confirm", lang), callback_data="confirm:yes")
    builder.button(text=t("btn_edit",    lang), callback_data="confirm:edit")
    builder.adjust(2)
    return builder.as_markup()


def edit_fields_kb(lang: Language, fields: list[tuple[str, str]]) -> InlineKeyboardMarkup:
    """fields: list of (callback_key, locale_key) from reg_navigation.visible_edit_fields."""
    builder = InlineKeyboardBuilder()
    for key, locale_key in fields:
        builder.button(text=t(locale_key, lang), callback_data=f"edit:{key}")
    builder.button(text=t("btn_back_to_summary", lang), callback_data="edit:cancel")
    builder.adjust(1)
    return builder.as_markup()


def duplicate_confirm_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_confirm", lang), callback_data="dup:yes")
    builder.button(text=t("btn_cancel",  lang), callback_data="dup:no")
    builder.adjust(2)
    return builder.as_markup()


# ── Navigation ────────────────────────────────────────────────────────────────

def back_to_main_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_main_menu", lang), callback_data="menu:main")
    return builder.as_markup()


# ── Admin panel ───────────────────────────────────────────────────────────────

from database.models import Language, UserRole
from locales.texts import t


def admin_main_kb(lang: Language, role: UserRole | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_all_apps", lang), callback_data="adm:all_apps")
    builder.button(text=t("adm_btn_new_apps", lang), callback_data="adm:new_apps")
    builder.button(text=t("adm_btn_operators", lang), callback_data="adm:operators")
    builder.button(text=t("adm_btn_payments", lang), callback_data="adm:payments")
    builder.button(text=t("adm_btn_stats", lang), callback_data="adm:stats")
    builder.button(text=t("adm_btn_leaderboard", lang), callback_data="adm:leaderboard")
    if role is None or role in (UserRole.ADMIN, UserRole.SUPER_ADMIN):
        builder.button(text=t("adm_btn_broadcast", lang), callback_data="adm:bc_menu")
    builder.button(text=t("adm_btn_superadmin", lang), callback_data="adm:superadmin")
    builder.adjust(2)
    return builder.as_markup()


def application_actions_kb(app_id: int, lang: Language, current_status: str = "") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_docs", lang), callback_data=f"app:docs:{app_id}")
    builder.button(text=t("adm_btn_status", lang), callback_data=f"app:status:{app_id}")
    builder.button(text=t("adm_btn_comment", lang), callback_data=f"app:comment:{app_id}")
    builder.button(text=t("adm_btn_result", lang), callback_data=f"app:result:{app_id}")
    builder.button(text=t("adm_btn_assign", lang), callback_data=f"app:assign:{app_id}")
    builder.button(text=t("adm_btn_list", lang), callback_data="adm:all_apps")
    builder.adjust(2)
    return builder.as_markup()


def status_change_kb(app_id: int, lang: Language) -> InlineKeyboardMarkup:
    from locales.texts import get_status_text
    statuses = [
        ApplicationStatus.IN_PROGRESS,
        ApplicationStatus.WAITING_PAYMENT,
        ApplicationStatus.PAYMENT_REVIEW,
        ApplicationStatus.PAYMENT_CONFIRMED,
        ApplicationStatus.DOCS_REVIEW,
        ApplicationStatus.CORRECTION_NEEDED,
        ApplicationStatus.DOCS_CONFIRMED,
        ApplicationStatus.EXAM_SCHEDULED,
        ApplicationStatus.EXAM_PASSED,
        ApplicationStatus.RESULT_SENT,
        ApplicationStatus.COMPLETED,
        ApplicationStatus.REJECTED,
    ]
    builder = InlineKeyboardBuilder()
    for status in statuses:
        label = get_status_text(status.value, lang)
        builder.button(text=label, callback_data=f"setstatus:{app_id}:{status.value}")
    builder.button(text=t("adm_btn_back", lang), callback_data=f"app:view:{app_id}")
    builder.adjust(1)
    return builder.as_markup()


# ── Super Admin settings ──────────────────────────────────────────────────────

def superadmin_kb(lang: Language) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("sa_btn_institution", lang), callback_data="sa:institution")
    builder.button(text=t("sa_btn_contacts", lang), callback_data="sa:contacts")
    builder.button(text=t("sa_btn_faq", lang), callback_data="sa:faq")
    builder.button(text=t("sa_btn_guide", lang), callback_data="sa:guide")
    builder.button(text=t("sa_btn_programs", lang), callback_data="sa:programs")
    builder.button(text=t("sa_btn_news", lang), callback_data="sa:news")
    builder.button(text=t("adm_btn_broadcast", lang), callback_data="sa:bc_menu")
    builder.button(text=t("sa_btn_payment_amount", lang), callback_data="sa:payment_amount")
    builder.button(text=t("sa_btn_exam_dates", lang), callback_data="sa:exam_dates")
    builder.button(text=t("sa_btn_qr_payme", lang), callback_data="sa:qr_payme")
    builder.button(text=t("sa_btn_qr_click", lang), callback_data="sa:qr_click")
    builder.button(text=t("sa_btn_payment_texts", lang), callback_data="sa:payment_texts")
    builder.button(text=t("sa_btn_ai_provider", lang), callback_data="sa:ai_provider")
    builder.button(text=t("sa_btn_ai_prompt", lang), callback_data="sa:ai_prompt")
    builder.button(text=t("sa_btn_team", lang), callback_data="sa:team")
    builder.button(text=t("sa_btn_stats_vis", lang), callback_data="sa:stats_visibility")
    builder.button(text=t("sa_btn_admin_panel", lang), callback_data="adm:main")
    builder.adjust(2)
    return builder.as_markup()


def broadcast_section_kb(lang: Language, scope: str) -> InlineKeyboardMarkup:
    """Broadcast hub: create, scheduled, history, reports (Admin / Super Admin)."""
    prefix = "adm" if scope == "adm" else "sa"
    back_cb = "adm:main" if scope == "adm" else "sa:back"
    builder = InlineKeyboardBuilder()
    builder.button(text=t("bc_btn_create", lang), callback_data=f"{prefix}:bc_create")
    builder.button(text=t("bc_btn_scheduled", lang), callback_data=f"{prefix}:scheduled")
    builder.button(text=t("bc_btn_history", lang), callback_data=f"{prefix}:bc_history")
    builder.button(text=t("bc_btn_reports", lang), callback_data=f"{prefix}:bc_reports")
    builder.button(text=t("adm_btn_back", lang), callback_data=back_cb)
    builder.adjust(1)
    return builder.as_markup()
