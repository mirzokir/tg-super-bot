"""
registration.py — Full FSM registration flow.

Fixes applied:
  1. Multilanguage — every message uses t(key, lang), no UZ hardcode.
  2. Multiple passport photos — stored as JSON list in passport_file_ids.
  3. Certificate order — first ask "do you have one?", then score/level/upload.
  4. Contact keyboard — removed immediately after phone received.
  5. Payment amount — read from DB (configurable by Super Admin), no hardcode.
  6. Auto-delete bot questions — via msg_utils.send_question / edit_question.
  7. Notifications — group topic instead of Super Admin DM.
"""
import json
import re
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from utils.states import RegistrationFSM
from utils.msg_utils import send_question, edit_question, clear_last_bot_msg, thread_kw
from keyboards.keyboards import (
    language_kb, main_menu_kb, phone_kb_with_back, education_kb, direction_kb,
    passport_type_kb, cert_type_kb, cefr_level_kb, cert_input_type_kb,
    exam_date_kb, payment_method_kb, confirm_kb, duplicate_confirm_kb,
    back_to_main_kb, passport_more_kb, edit_fields_kb,
)
from locales.texts import t
from utils.reg_navigation import (
    with_step_back, push_nav, pop_nav, clear_nav, prompt_step,
    finish_step_or_summary, visible_edit_fields, EDIT_FIELD_TO_STEP,
)
from database.models import Language, EducationStatus, CertType
from services.content_settings import get_welcome, get_programs, get_program_name, get_exam_dates
from database.repository import (
    update_user_language, create_application, check_duplicate,
    get_least_loaded_operator, assign_operator, increment_stat,
)
from services.group_notify import send_application_to_group
from services.payment_stub import send_payment_instructions
from config import settings

router = Router()

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

STEP_BACK_TEXTS = frozenset(
    t("btn_step_back", lang) for lang in (Language.UZ, Language.RU, Language.EN)
)

EDUCATION_MAP = {
    "school":     EducationStatus.SCHOOL,
    "lyceum":     EducationStatus.LYCEUM,
    "university": EducationStatus.UNIVERSITY,
    "working":    EducationStatus.WORKING,
    "other":      EducationStatus.OTHER,
}

EDU_LABELS = {
    Language.UZ: {
        "school": "Maktab", "lyceum": "Litsey/kollej",
        "university": "Universitet", "working": "Ishlayman", "other": "Boshqa",
    },
    Language.RU: {
        "school": "Школа", "lyceum": "Лицей/колледж",
        "university": "Университет", "working": "Работаю", "other": "Другое",
    },
    Language.EN: {
        "school": "School", "lyceum": "Lyceum/College",
        "university": "University", "working": "Working", "other": "Other",
    },
}


async def _ask(message: Message, state: FSMContext, lang: Language, text: str, reply_markup=None, **kwargs):
    """Send registration question with «Step back» button."""
    kb = with_step_back(reply_markup, lang)
    await send_question(message, state, text=text, reply_markup=kb, **kwargs)


async def _edit_ask(message: Message, state: FSMContext, lang: Language, text: str, reply_markup=None, **kwargs):
    """Edit inline question with «Step back» button."""
    kb = with_step_back(reply_markup, lang)
    await edit_question(message, state, text=text, reply_markup=kb, **kwargs)


# ── /start ────────────────────────────────────────────────────────────────────

@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext, lang: Language):
    await state.clear()
    sent = await message.answer(
        t("choose_language", Language.RU),
        reply_markup=language_kb(),
        **thread_kw(message),
    )
    await state.update_data(last_bot_msg_id=sent.message_id, last_bot_msg_chat_id=message.chat.id)
    await state.set_state(RegistrationFSM.language)


# ── Language select ───────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.language, F.data.startswith("lang:"))
async def choose_language(call: CallbackQuery, state: FSMContext, db: AsyncSession, user):
    lang_code = call.data.split(":")[1]
    lang = Language(lang_code)
    await update_user_language(db, user.id, lang)
    welcome = await get_welcome(db, lang)
    await edit_question(
        call.message, state,
        text=welcome,
        reply_markup=main_menu_kb(lang),
        preserve=True,
    )
    await state.clear()
    await call.answer()


# ── Main menu → Register ──────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:register")
async def start_registration(call: CallbackQuery, state: FSMContext, lang: Language):
    await state.clear()
    await clear_nav(state)
    await edit_question(
        call.message, state,
        text=t("ask_full_name", lang),
        reply_markup=with_step_back(None, lang),
    )
    await state.set_state(RegistrationFSM.full_name)
    await call.answer()


# ── Full name ─────────────────────────────────────────────────────────────────

@router.message(RegistrationFSM.full_name)
async def get_full_name(message: Message, state: FSMContext, lang: Language):
    text = message.text.strip() if message.text else ""
    if not re.match(r"^[A-Za-zʻʼ'\u0400-\u04FF ]{3,50}$", text) or len(text.split()) < 2:
        await _ask(message, state, lang, t("invalid_full_name", lang))
        return
    await state.update_data(full_name=text)
    if await finish_step_or_summary(message, state, lang, "full_name"):
        return
    await push_nav(state, "full_name")
    await _ask(
        message, state, lang,
        text=t("ask_phone", lang),
        reply_markup=phone_kb_with_back(lang),
    )
    await state.set_state(RegistrationFSM.phone)


# ── Phone ─────────────────────────────────────────────────────────────────────

@router.message(RegistrationFSM.phone, F.text.in_(STEP_BACK_TEXTS))
async def step_back_phone_text(message: Message, state: FSMContext, lang: Language, db: AsyncSession):
    """Step back from phone step (reply-keyboard button; no inline keyboard on this step)."""
    await message.answer("⬅️", reply_markup=ReplyKeyboardRemove())
    prev = await pop_nav(state)
    if not prev:
        await _ask(message, state, lang, t("ask_phone", lang), reply_markup=phone_kb_with_back(lang))
        return
    await prompt_step(message, state, lang, db, prev, use_edit=False)


@router.message(RegistrationFSM.phone, F.contact)
async def get_phone_contact(message: Message, state: FSMContext, lang: Language, db: AsyncSession):
    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    # Remove contact keyboard immediately
    await message.answer("✅", reply_markup=ReplyKeyboardRemove())
    await _process_phone(message, state, lang, db, phone)


@router.message(RegistrationFSM.phone, F.text)
async def get_phone_text(message: Message, state: FSMContext, lang: Language, db: AsyncSession):
    phone = message.text.strip()
    if not re.match(r"^\+998\d{9}$", phone):
        await _ask(message, state, lang, t("invalid_phone", lang), reply_markup=phone_kb_with_back(lang))
        return
    await _process_phone(message, state, lang, db, phone)


async def _process_phone(message: Message, state: FSMContext, lang: Language, db: AsyncSession, phone: str):
    duplicate = await check_duplicate(db, phone)
    await state.update_data(phone=phone)
    if await finish_step_or_summary(message, state, lang, "phone"):
        return
    await push_nav(state, "phone")
    if duplicate:
        await _ask(
            message, state, lang,
            text=t("duplicate_phone", lang),
            reply_markup=duplicate_confirm_kb(lang),
        )
        await state.set_state(RegistrationFSM.phone_duplicate)
    else:
        await _ask(message, state, lang, t("ask_age", lang))
        await state.set_state(RegistrationFSM.age)


@router.callback_query(RegistrationFSM.phone_duplicate)
async def duplicate_decision(call: CallbackQuery, state: FSMContext, lang: Language):
    if call.data == "dup:yes":
        await push_nav(state, "phone_duplicate")
        await _edit_ask(call.message, state, lang, t("ask_age", lang))
        await state.set_state(RegistrationFSM.age)
    else:
        await send_question(
            call.message, state,
            text=t("ask_phone", lang),
            reply_markup=phone_kb_with_back(lang),
        )
        await state.set_state(RegistrationFSM.phone)
    await call.answer()


# ── Age ───────────────────────────────────────────────────────────────────────

@router.message(RegistrationFSM.age)
async def get_age(message: Message, state: FSMContext, lang: Language):
    try:
        age = int(message.text.strip())
        assert 16 <= age <= 35
    except (ValueError, AssertionError):
        await _ask(message, state, lang, t("invalid_age", lang))
        return
    await state.update_data(age=age)
    if await finish_step_or_summary(message, state, lang, "age"):
        return
    await push_nav(state, "age")
    await _ask(
        message, state, lang,
        text=t("ask_education", lang),
        reply_markup=education_kb(lang),
    )
    await state.set_state(RegistrationFSM.education)


# ── Education ─────────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.education, F.data.startswith("edu:"))
async def get_education(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    edu_key = call.data.split(":")[1]
    await state.update_data(education=EDUCATION_MAP[edu_key].value)
    if await finish_step_or_summary(call.message, state, lang, "education"):
        await call.answer()
        return
    await push_nav(state, "education")
    programs = await get_programs(db)
    await _edit_ask(
        call.message, state, lang,
        text=t("ask_direction", lang),
        reply_markup=direction_kb(programs, lang),
    )
    await state.set_state(RegistrationFSM.direction)
    await call.answer()


# ── Direction ─────────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.direction, F.data.startswith("dir:"))
async def get_direction(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    prog_id = call.data.split(":")[1]
    programs = await get_programs(db)
    prog = next((p for p in programs if p.get("id") == prog_id), None)
    if not prog:
        await call.answer("Topilmadi", show_alert=True)
        return
    name = get_program_name(prog, lang)
    await state.update_data(direction=name)
    if await finish_step_or_summary(call.message, state, lang, "direction"):
        await call.answer()
        return
    await push_nav(state, "direction")
    await _edit_ask(
        call.message, state, lang,
        text=t("ask_passport_type", lang),
        reply_markup=passport_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.passport_type)
    await call.answer()


# ── Passport type ─────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.passport_type, F.data.startswith("passport:"))
async def get_passport_type(call: CallbackQuery, state: FSMContext, lang: Language):
    ptype = call.data.split(":")[1]
    await state.update_data(passport_type=ptype, passport_file_ids_list=[])
    if await finish_step_or_summary(call.message, state, lang, "passport_type"):
        await call.answer()
        return
    await push_nav(state, "passport_type")
    if ptype == "image":
        await _edit_ask(call.message, state, lang, t("ask_passport_image", lang))
        await state.set_state(RegistrationFSM.passport_image)
    else:
        await _edit_ask(call.message, state, lang, t("ask_passport_number", lang))
        await state.set_state(RegistrationFSM.passport_number)
    await call.answer()


# ── Passport image (multiple photos supported) ────────────────────────────────

@router.message(RegistrationFSM.passport_image, F.photo)
async def get_passport_image(message: Message, state: FSMContext, lang: Language):
    photo = message.photo[-1]
    if photo.file_size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        await _ask(message, state, lang, t("invalid_file_size", lang))
        return

    data = await state.get_data()
    existing = data.get("passport_file_ids_list", [])
    existing.append(photo.file_id)
    await state.update_data(passport_file_ids_list=existing)

    await push_nav(state, "passport_image")
    await _ask(
        message, state, lang,
        text=t("passport_photo_received", lang, count=len(existing)),
        reply_markup=passport_more_kb(lang),
    )
    await state.set_state(RegistrationFSM.passport_image_more)


@router.message(RegistrationFSM.passport_image, F.document)
async def passport_image_invalid(message: Message, state: FSMContext, lang: Language):
    await _ask(message, state, lang, t("invalid_file_type", lang))


@router.callback_query(RegistrationFSM.passport_image_more, F.data == "passport_more:add")
async def passport_add_more(call: CallbackQuery, state: FSMContext, lang: Language):
    await _edit_ask(call.message, state, lang, t("ask_passport_image_more", lang))
    await state.set_state(RegistrationFSM.passport_image)
    await call.answer()


@router.callback_query(RegistrationFSM.passport_image_more, F.data == "passport_more:done")
async def passport_done(call: CallbackQuery, state: FSMContext, lang: Language):
    data = await state.get_data()
    ids_list = data.get("passport_file_ids_list", [])
    await state.update_data(passport_file_ids=json.dumps(ids_list))
    if await finish_step_or_summary(call.message, state, lang, "passport_image_more"):
        await call.answer()
        return
    await push_nav(state, "passport_image_more")
    await _edit_ask(
        call.message, state, lang,
        text=t("ask_cert_type", lang),
        reply_markup=cert_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.cert_type)
    await call.answer()


# ── Passport number ───────────────────────────────────────────────────────────

@router.message(RegistrationFSM.passport_number)
async def get_passport_number(message: Message, state: FSMContext, lang: Language):
    num = message.text.strip().upper() if message.text else ""
    if not re.match(r"^[A-Z]{2}[0-9]{7}$", num):
        await _ask(message, state, lang, t("invalid_passport_number", lang))
        return
    await state.update_data(passport_number=num, passport_file_ids=None)
    if await finish_step_or_summary(message, state, lang, "passport_number"):
        return
    await push_nav(state, "passport_number")
    await _ask(
        message, state, lang,
        text=t("ask_cert_type", lang),
        reply_markup=cert_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.cert_type)


# ── Certificate — CORRECT ORDER: type first, then score ──────────────────────

@router.callback_query(RegistrationFSM.cert_type, F.data.startswith("cert:"))
async def get_cert_type(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    cert = call.data.split(":")[1]
    await state.update_data(cert_type=cert)
    if await finish_step_or_summary(call.message, state, lang, "cert_type"):
        await call.answer()
        return
    await push_nav(state, "cert_type")

    if cert == "IELTS":
        await _edit_ask(call.message, state, lang, t("ask_ielts_score", lang))
        await state.set_state(RegistrationFSM.ielts_score)
    elif cert == "CEFR":
        await _edit_ask(
            call.message, state, lang,
            text=t("ask_cefr_level", lang),
            reply_markup=cefr_level_kb(),
        )
        await state.set_state(RegistrationFSM.cefr_level)
    elif cert == "other":
        await _edit_ask(call.message, state, lang, t("ask_other_cert_name", lang))
        await state.set_state(RegistrationFSM.other_cert_name)
    else:
        dates = await get_exam_dates(db)
        await _edit_ask(
            call.message, state, lang,
            text=t("ask_exam_date", lang),
            reply_markup=exam_date_kb(dates),
        )
        await state.set_state(RegistrationFSM.exam_date)
    await call.answer()


@router.message(RegistrationFSM.ielts_score)
async def get_ielts_score(message: Message, state: FSMContext, lang: Language):
    try:
        score = float(message.text.strip().replace(",", "."))
        assert 0.0 <= score <= 9.0
        assert score % 0.5 == 0
    except (ValueError, AssertionError):
        await _ask(message, state, lang, t("invalid_ielts", lang))
        return
    await state.update_data(cert_level=str(score))
    if await finish_step_or_summary(message, state, lang, "ielts_score"):
        return
    await push_nav(state, "ielts_score")
    await _ask(
        message, state, lang,
        text=t("ask_cert_input_type", lang),
        reply_markup=cert_input_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.cert_input_type)


@router.callback_query(RegistrationFSM.cefr_level, F.data.startswith("cefr:"))
async def get_cefr_level(call: CallbackQuery, state: FSMContext, lang: Language):
    level = call.data.split(":")[1]
    await state.update_data(cert_level=level)
    if await finish_step_or_summary(call.message, state, lang, "cefr_level"):
        await call.answer()
        return
    await push_nav(state, "cefr_level")
    await _edit_ask(
        call.message, state, lang,
        text=t("ask_cert_input_type", lang),
        reply_markup=cert_input_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.cert_input_type)
    await call.answer()


@router.message(RegistrationFSM.other_cert_name)
async def get_other_cert_name(message: Message, state: FSMContext, lang: Language):
    name = message.text.strip() if message.text else ""
    if len(name) < 3:
        await _ask(message, state, lang, t("ask_other_cert_name", lang))
        return
    await state.update_data(cert_name=name)
    await push_nav(state, "other_cert_name")
    await _ask(message, state, lang, t("ask_other_cert_result", lang))
    await state.set_state(RegistrationFSM.other_cert_result)


@router.message(RegistrationFSM.other_cert_result)
async def get_other_cert_result(message: Message, state: FSMContext, lang: Language):
    result = message.text.strip() if message.text else ""
    if not result:
        await _ask(message, state, lang, t("ask_other_cert_result", lang))
        return
    await state.update_data(cert_result=result)
    if await finish_step_or_summary(message, state, lang, "other_cert_result"):
        return
    await push_nav(state, "other_cert_result")
    await _ask(
        message, state, lang,
        text=t("ask_cert_input_type", lang),
        reply_markup=cert_input_type_kb(lang),
    )
    await state.set_state(RegistrationFSM.cert_input_type)


@router.callback_query(RegistrationFSM.cert_input_type, F.data.startswith("cert_input:"))
async def get_cert_input_type(call: CallbackQuery, state: FSMContext, lang: Language):
    input_type = call.data.split(":")[1]
    await state.update_data(cert_input_type=input_type)
    if await finish_step_or_summary(call.message, state, lang, "cert_input_type"):
        await call.answer()
        return
    await push_nav(state, "cert_input_type")
    if input_type == "image":
        await _edit_ask(call.message, state, lang, t("ask_cert_image", lang))
        await state.set_state(RegistrationFSM.cert_image)
    else:
        await _edit_ask(call.message, state, lang, t("ask_cert_id", lang))
        await state.set_state(RegistrationFSM.cert_id)
    await call.answer()


@router.message(RegistrationFSM.cert_image, F.photo)
async def get_cert_image(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    photo = message.photo[-1]
    if photo.file_size > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        await _ask(message, state, lang, t("invalid_file_size", lang))
        return
    await state.update_data(cert_file_id=photo.file_id)
    if await finish_step_or_summary(message, state, lang, "cert_image"):
        return
    await push_nav(state, "cert_image")
    dates = await get_exam_dates(db)
    await _ask(
        message, state, lang,
        text=t("ask_exam_date", lang),
        reply_markup=exam_date_kb(dates),
    )
    await state.set_state(RegistrationFSM.exam_date)


@router.message(RegistrationFSM.cert_image)
async def cert_image_invalid(message: Message, state: FSMContext, lang: Language):
    await _ask(message, state, lang, t("invalid_file_type", lang))


@router.message(RegistrationFSM.cert_id)
async def get_cert_id(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    cert_id = message.text.strip() if message.text else ""
    if not re.match(r"^[A-Za-z0-9]{5,25}$", cert_id):
        await _ask(message, state, lang, t("invalid_cert_id", lang))
        return
    await state.update_data(cert_id_number=cert_id)
    if await finish_step_or_summary(message, state, lang, "cert_id"):
        return
    await push_nav(state, "cert_id")
    dates = await get_exam_dates(db)
    await _ask(
        message, state, lang,
        text=t("ask_exam_date", lang),
        reply_markup=exam_date_kb(dates),
    )
    await state.set_state(RegistrationFSM.exam_date)


# ── Exam date ─────────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.exam_date, F.data.startswith("exam:"))
async def get_exam_date(call: CallbackQuery, state: FSMContext, lang: Language):
    date = call.data.split(":")[1]
    await state.update_data(exam_date=date)
    if await finish_step_or_summary(call.message, state, lang, "exam_date"):
        await call.answer()
        return
    await push_nav(state, "exam_date")
    await _edit_ask(call.message, state, lang, t("ask_contact_time", lang))
    await state.set_state(RegistrationFSM.contact_time)
    await call.answer()


# ── Contact time ──────────────────────────────────────────────────────────────

@router.message(RegistrationFSM.contact_time)
async def get_contact_time(message: Message, state: FSMContext, lang: Language):
    text = message.text.strip() if message.text else ""
    if not text:
        await _ask(message, state, lang, t("ask_contact_time", lang))
        return
    await state.update_data(contact_time=text)
    if await finish_step_or_summary(message, state, lang, "contact_time"):
        return
    await push_nav(state, "contact_time")
    await _ask(message, state, lang, t("ask_email", lang))
    await state.set_state(RegistrationFSM.email)


# ── Email ─────────────────────────────────────────────────────────────────────

@router.message(RegistrationFSM.email)
async def get_email(message: Message, state: FSMContext, lang: Language):
    email = (message.text or "").strip().lower()
    if not EMAIL_RE.match(email):
        await _ask(message, state, lang, t("invalid_email", lang))
        return
    await state.update_data(email=email)
    if await finish_step_or_summary(message, state, lang, "email"):
        return
    await push_nav(state, "email")
    await _ask(
        message, state, lang,
        text=t("ask_payment_method", lang),
        reply_markup=payment_method_kb(lang),
    )
    await state.set_state(RegistrationFSM.payment_method)


# ── Payment method ────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.payment_method, F.data.startswith("pay:"))
async def get_payment_method(call: CallbackQuery, state: FSMContext, lang: Language, db: AsyncSession):
    method = call.data.split(":")[1]
    await state.update_data(payment_method=method)

    if await finish_step_or_summary(call.message, state, lang, "payment_method"):
        await call.answer()
        return

    await push_nav(state, "payment_method")
    await edit_question(
        call.message, state,
        text=t("payment_selected", lang, method="PayMe" if method == "payme" else "Click"),
        preserve=True,
    )
    await call.answer()

    await send_payment_instructions(
        call.message, state, db, lang, method, call.bot
    )
    await _ask(call.message, state, lang, t("ask_payment_receipt", lang))
    await state.set_state(RegistrationFSM.payment_receipt)


# ── Payment receipt ───────────────────────────────────────────────────────────

@router.message(RegistrationFSM.payment_receipt, F.photo | F.document)
async def get_payment_receipt(message: Message, state: FSMContext, lang: Language):
    if message.photo:
        file_id = message.photo[-1].file_id
    else:
        file_id = message.document.file_id
    await state.update_data(payment_receipt_file_id=file_id)
    if await finish_step_or_summary(message, state, lang, "payment_receipt"):
        return
    await _show_summary(message, state, lang)


@router.message(RegistrationFSM.payment_receipt)
async def payment_receipt_invalid(message: Message, state: FSMContext, lang: Language):
    await _ask(message, state, lang, t("ask_payment_receipt", lang))


# ── Summary & confirm ─────────────────────────────────────────────────────────

async def _show_summary(message: Message, state: FSMContext, lang: Language):
    data = await state.get_data()
    edu_labels = EDU_LABELS.get(lang, EDU_LABELS[Language.RU])

    # Passport info
    if data.get("passport_number"):
        passport_info = data["passport_number"]
    elif data.get("passport_file_ids"):
        try:
            ids = json.loads(data["passport_file_ids"])
        except Exception:
            ids = data.get("passport_file_ids_list", [])
        count = len(ids)
        ph = {Language.UZ: "rasm", Language.RU: "фото", Language.EN: "photo"}
        passport_info = f"📷 {count} {ph.get(lang, 'фото')}"
    else:
        passport_info = "—"

    # Cert info
    cert_type = data.get("cert_type", "none")
    if cert_type == "none":
        cert_info = {Language.UZ: "Yo'q", Language.RU: "Нет", Language.EN: "None"}[lang]
    else:
        cert_info = cert_type
        if data.get("cert_level"):
            cert_info += f" {data['cert_level']}"
        if data.get("cert_name"):
            cert_info += f" ({data['cert_name']})"

    payment_method = data.get("payment_method", "")
    if payment_method == "payme":
        payment_info = "PayMe"
    elif payment_method == "click":
        payment_info = "Click"
    else:
        payment_info = "—"
    if data.get("payment_receipt_file_id"):
        receipt_label = {Language.UZ: " (chek yuklangan)", Language.RU: " (чек загружен)", Language.EN: " (receipt uploaded)"}
        payment_info += receipt_label.get(lang, "")

    text = t(
        "application_summary", lang,
        full_name=data.get("full_name", "—"),
        phone=data.get("phone", "—"),
        age=data.get("age", "—"),
        education=edu_labels.get(data.get("education", ""), "—"),
        direction=data.get("direction", "—"),
        passport=passport_info,
        cert=cert_info,
        exam_date=data.get("exam_date", "—"),
        contact_time=data.get("contact_time", "—"),
        email=data.get("email", "—"),
        payment=payment_info,
    )
    await send_question(
        message, state,
        text=text,
        reply_markup=confirm_kb(lang),
        preserve=True,  # summary is NOT auto-deleted
    )
    await state.set_state(RegistrationFSM.confirm)


# ── Confirm & Save ────────────────────────────────────────────────────────────

@router.callback_query(RegistrationFSM.confirm, F.data == "confirm:yes")
async def confirm_application(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language, user):
    data = await state.get_data()

    # Resolve passport_file_ids
    p_ids = data.get("passport_file_ids")
    if not p_ids:
        raw_list = data.get("passport_file_ids_list", [])
        p_ids = json.dumps(raw_list) if raw_list else None

    # Get payment amount from DB
    from database.repository import get_setting
    raw_amount = await get_setting(db, "payment_amount")
    try:
        amount = float(raw_amount)
    except (TypeError, ValueError):
        amount = float(settings.DEFAULT_PAYMENT_AMOUNT)

    app_data = {
        "user_id":                  user.id,
        "full_name":                data.get("full_name"),
        "phone":                    data.get("phone"),
        "age":                      data.get("age"),
        "education":                data.get("education"),
        "direction":                data.get("direction"),
        "passport_type":            data.get("passport_type"),
        "passport_file_ids":        p_ids,
        "passport_number":          data.get("passport_number"),
        "cert_type":                data.get("cert_type", "none"),
        "cert_level":               data.get("cert_level"),
        "cert_name":                data.get("cert_name"),
        "cert_result":              data.get("cert_result"),
        "cert_input_type":          data.get("cert_input_type"),
        "cert_file_id":             data.get("cert_file_id"),
        "cert_id_number":           data.get("cert_id_number"),
        "exam_date":                data.get("exam_date"),
        "contact_time":             data.get("contact_time"),
        "email":                    data.get("email"),
        "payment_method":           data.get("payment_method"),
        "payment_receipt_file_id":  data.get("payment_receipt_file_id"),
        "payment_amount":           amount,
    }

    from database.models import ApplicationStatus
    if data.get("payment_receipt_file_id"):
        app_data["status"] = ApplicationStatus.PAYMENT_REVIEW

    app = await create_application(db, app_data)

    # Auto-assign least-loaded operator
    operator = await get_least_loaded_operator(db)
    operator_name = None
    if operator:
        await assign_operator(db, app.id, operator.id)
        await increment_stat(db, operator.id, "total_assigned")
        operator_name = operator.full_name or operator.username

        # Refresh app object to have operator_id set
        from database.repository import get_application
        app = await get_application(db, app.id)

    # Send full card to group topic (NOT to Super Admin)
    try:
        await send_application_to_group(call.bot, db, app, operator_name)
    except Exception as e:
        from loguru import logger
        logger.error(f"Group notify failed: {e}")

    # Notify operator
    if operator:
        try:
            from services.notification_service import notify_operator_new_assignment
            await notify_operator_new_assignment(
                call.bot, operator.id, app.id, app.full_name, operator.language or Language.UZ
            )
        except Exception:
            pass

    # Save to Google Sheets
    try:
        from services.sheets_service import save_to_sheets
        await save_to_sheets(app, user)
    except Exception:
        pass

    await state.clear()

    # Success message — preserve=True (never delete)
    await call.message.edit_text(
        t("application_success", lang, app_id=app.id),
        reply_markup=back_to_main_kb(lang),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(RegistrationFSM.confirm, F.data == "confirm:edit")
async def edit_application(call: CallbackQuery, state: FSMContext, lang: Language):
    data = await state.get_data()
    fields = visible_edit_fields(data)
    await call.message.edit_text(
        t("choose_field_to_edit", lang),
        reply_markup=edit_fields_kb(lang, fields),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(RegistrationFSM.confirm, F.data.startswith("edit:"))
async def edit_field_selected(call: CallbackQuery, state: FSMContext, lang: Language, db: AsyncSession):
    field = call.data.split(":", 1)[1]
    if field == "cancel":
        await _show_summary_from_call(call, state, lang)
        await call.answer()
        return

    step = EDIT_FIELD_TO_STEP.get(field)
    if not step:
        await call.answer("?", show_alert=True)
        return

    await state.update_data(edit_field=field)
    await prompt_step(call.message, state, lang, db, step, use_edit=True)
    await call.answer()


async def _show_summary_from_call(call: CallbackQuery, state: FSMContext, lang: Language):
    """Re-show summary after edit picker cancel (inline message context)."""
    data = await state.get_data()
    edu_labels = EDU_LABELS.get(lang, EDU_LABELS[Language.RU])
    if data.get("passport_number"):
        passport_info = data["passport_number"]
    elif data.get("passport_file_ids"):
        try:
            ids = json.loads(data["passport_file_ids"])
        except Exception:
            ids = data.get("passport_file_ids_list", [])
        count = len(ids)
        ph = {Language.UZ: "rasm", Language.RU: "фото", Language.EN: "photo"}
        passport_info = f"📷 {count} {ph.get(lang, 'фото')}"
    else:
        passport_info = "—"
    cert_type = data.get("cert_type", "none")
    if cert_type == "none":
        cert_info = {Language.UZ: "Yo'q", Language.RU: "Нет", Language.EN: "None"}[lang]
    else:
        cert_info = cert_type
        if data.get("cert_level"):
            cert_info += f" {data['cert_level']}"
        if data.get("cert_name"):
            cert_info += f" ({data['cert_name']})"
    payment_method = data.get("payment_method", "")
    if payment_method == "payme":
        payment_info = "PayMe"
    elif payment_method == "click":
        payment_info = "Click"
    else:
        payment_info = "—"
    if data.get("payment_receipt_file_id"):
        receipt_label = {Language.UZ: " (chek yuklangan)", Language.RU: " (чек загружен)", Language.EN: " (receipt uploaded)"}
        payment_info += receipt_label.get(lang, "")
    text = t(
        "application_summary", lang,
        full_name=data.get("full_name", "—"),
        phone=data.get("phone", "—"),
        age=data.get("age", "—"),
        education=edu_labels.get(data.get("education", ""), "—"),
        direction=data.get("direction", "—"),
        passport=passport_info,
        cert=cert_info,
        exam_date=data.get("exam_date", "—"),
        contact_time=data.get("contact_time", "—"),
        email=data.get("email", "—"),
        payment=payment_info,
    )
    await call.message.edit_text(text, reply_markup=confirm_kb(lang), parse_mode="HTML")
    await state.set_state(RegistrationFSM.confirm)


# ── Step back ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "reg:back")
async def step_back(call: CallbackQuery, state: FSMContext, lang: Language, db: AsyncSession):
    no_prev = {
        Language.UZ: "Bu birinchi qadam",
        Language.RU: "Это первый шаг",
        Language.EN: "This is the first step",
    }
    current = await state.get_state()
    if not current or current == RegistrationFSM.full_name.state:
        await call.answer(no_prev.get(lang, no_prev[Language.RU]), show_alert=True)
        return

    prev = await pop_nav(state)
    if not prev:
        await call.answer(no_prev.get(lang, no_prev[Language.RU]), show_alert=True)
        return

    await prompt_step(call.message, state, lang, db, prev, use_edit=True)
    await call.answer()


# ── Cancel anytime ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:cancel_reg")
@router.message(F.text.in_({"/cancel", "❌ Cancel", "❌ Bekor qilish", "❌ Отмена"}))
async def cancel_registration(event, state: FSMContext, db: AsyncSession, lang: Language):
    await state.clear()
    text = await get_welcome(db, lang)
    kb = main_menu_kb(lang)
    if isinstance(event, CallbackQuery):
        await event.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")
