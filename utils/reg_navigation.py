"""
Registration FSM navigation: step-back stack and re-prompt helpers.
"""
from __future__ import annotations

from aiogram.types import Message, InlineKeyboardMarkup, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from utils.states import RegistrationFSM
from utils.msg_utils import send_question, edit_question
from keyboards.keyboards import (
    phone_kb_with_back, education_kb, direction_kb, passport_type_kb,
    passport_more_kb, cert_type_kb, cefr_level_kb, cert_input_type_kb,
    exam_date_kb, payment_method_kb,
)
from locales.texts import t
from database.models import Language
from services.content_settings import get_programs, get_exam_dates


def with_step_back(kb: InlineKeyboardMarkup | ReplyKeyboardMarkup | None, lang: Language):
    """Append «Step back» to an inline keyboard. Reply keyboards are returned unchanged."""
    if isinstance(kb, ReplyKeyboardMarkup):
        return kb
    builder = InlineKeyboardBuilder()
    if kb:
        for row in kb.inline_keyboard:
            builder.row(*row)
    builder.button(text=t("btn_step_back", lang), callback_data="reg:back")
    builder.adjust(1)
    return builder.as_markup()


async def push_nav(state: FSMContext, step: str) -> None:
    data = await state.get_data()
    stack: list[str] = list(data.get("nav_stack") or [])
    stack.append(step)
    await state.update_data(nav_stack=stack)


async def pop_nav(state: FSMContext) -> str | None:
    data = await state.get_data()
    stack: list[str] = list(data.get("nav_stack") or [])
    if not stack:
        return None
    prev = stack.pop()
    await state.update_data(nav_stack=stack)
    return prev


async def clear_nav(state: FSMContext) -> None:
    await state.update_data(nav_stack=[])


async def is_edit_mode(state: FSMContext) -> bool:
    return bool((await state.get_data()).get("edit_field"))


async def finish_step_or_summary(
    message: Message,
    state: FSMContext,
    lang: Language,
    completed_step: str,
) -> bool:
    """If editing a single field from confirm screen, return True after showing summary."""
    data = await state.get_data()
    edit_field = data.get("edit_field")
    if not edit_field:
        return False
    allowed = EDIT_COMPLETION_STEPS.get(edit_field, set())
    if completed_step not in allowed:
        return False
    await state.update_data(edit_field=None)
    from handlers.registration import _show_summary
    await _show_summary(message, state, lang)
    return True


async def prompt_step(
    target: Message,
    state: FSMContext,
    lang: Language,
    db: AsyncSession,
    step: str,
    *,
    use_edit: bool = False,
) -> None:
    """Show the question UI for a registration step (used after step-back)."""
    data = await state.get_data()

    async def _send(text: str, reply_markup=None, **kwargs):
        fn = edit_question if use_edit else send_question
        markup = with_step_back(reply_markup, lang) if reply_markup else with_step_back(None, lang)
        await fn(target, state, text=text, reply_markup=markup, **kwargs)

    state_map = {
        "full_name": RegistrationFSM.full_name,
        "phone": RegistrationFSM.phone,
        "phone_duplicate": RegistrationFSM.phone_duplicate,
        "age": RegistrationFSM.age,
        "education": RegistrationFSM.education,
        "direction": RegistrationFSM.direction,
        "passport_type": RegistrationFSM.passport_type,
        "passport_image": RegistrationFSM.passport_image,
        "passport_image_more": RegistrationFSM.passport_image_more,
        "passport_number": RegistrationFSM.passport_number,
        "cert_type": RegistrationFSM.cert_type,
        "ielts_score": RegistrationFSM.ielts_score,
        "cefr_level": RegistrationFSM.cefr_level,
        "other_cert_name": RegistrationFSM.other_cert_name,
        "other_cert_result": RegistrationFSM.other_cert_result,
        "cert_input_type": RegistrationFSM.cert_input_type,
        "cert_image": RegistrationFSM.cert_image,
        "cert_id": RegistrationFSM.cert_id,
        "exam_date": RegistrationFSM.exam_date,
        "contact_time": RegistrationFSM.contact_time,
        "email": RegistrationFSM.email,
        "payment_method": RegistrationFSM.payment_method,
        "payment_receipt": RegistrationFSM.payment_receipt,
    }

    await state.set_state(state_map[step])

    if step == "full_name":
        await _send(t("ask_full_name", lang))
    elif step == "phone":
        await _send(t("ask_phone", lang), reply_markup=phone_kb_with_back(lang))
    elif step == "phone_duplicate":
        from keyboards.keyboards import duplicate_confirm_kb
        await _send(t("duplicate_phone", lang), reply_markup=duplicate_confirm_kb(lang))
    elif step == "age":
        await _send(t("ask_age", lang))
    elif step == "education":
        await _send(t("ask_education", lang), reply_markup=education_kb(lang))
    elif step == "direction":
        programs = await get_programs(db)
        await _send(t("ask_direction", lang), reply_markup=direction_kb(programs, lang))
    elif step == "passport_type":
        await _send(t("ask_passport_type", lang), reply_markup=passport_type_kb(lang))
    elif step == "passport_image":
        await _send(t("ask_passport_image", lang))
    elif step == "passport_image_more":
        count = len(data.get("passport_file_ids_list") or [])
        await _send(
            t("passport_photo_received", lang, count=count),
            reply_markup=passport_more_kb(lang),
        )
    elif step == "passport_number":
        await _send(t("ask_passport_number", lang))
    elif step == "cert_type":
        await _send(t("ask_cert_type", lang), reply_markup=cert_type_kb(lang))
    elif step == "ielts_score":
        await _send(t("ask_ielts_score", lang))
    elif step == "cefr_level":
        await _send(t("ask_cefr_level", lang), reply_markup=cefr_level_kb())
    elif step == "other_cert_name":
        await _send(t("ask_other_cert_name", lang))
    elif step == "other_cert_result":
        await _send(t("ask_other_cert_result", lang))
    elif step == "cert_input_type":
        await _send(t("ask_cert_input_type", lang), reply_markup=cert_input_type_kb(lang))
    elif step == "cert_image":
        await _send(t("ask_cert_image", lang))
    elif step == "cert_id":
        await _send(t("ask_cert_id", lang))
    elif step == "exam_date":
        dates = await get_exam_dates(db)
        await _send(t("ask_exam_date", lang), reply_markup=exam_date_kb(dates))
    elif step == "contact_time":
        await _send(t("ask_contact_time", lang))
    elif step == "email":
        await _send(t("ask_email", lang))
    elif step == "payment_method":
        await _send(t("ask_payment_method", lang), reply_markup=payment_method_kb(lang))
    elif step == "payment_receipt":
        await _send(t("ask_payment_receipt", lang))


EDIT_FIELD_SPECS: list[tuple[str, str]] = [
    ("full_name", "edit_field_full_name"),
    ("phone", "edit_field_phone"),
    ("age", "edit_field_age"),
    ("education", "edit_field_education"),
    ("direction", "edit_field_direction"),
    ("passport", "edit_field_passport"),
    ("cert_type", "edit_field_cert"),
    ("ielts_score", "edit_field_ielts"),
    ("cefr_level", "edit_field_cefr"),
    ("other_cert", "edit_field_other_cert"),
    ("cert_id", "edit_field_cert_id"),
    ("cert_image", "edit_field_cert_image"),
    ("exam_date", "edit_field_exam_date"),
    ("contact_time", "edit_field_contact_time"),
    ("email", "edit_field_email"),
    ("payment_method", "edit_field_payment"),
    ("payment_receipt", "edit_field_receipt"),
]


def visible_edit_fields(data: dict) -> list[tuple[str, str]]:
    """Return (callback_key, locale_key) pairs for the edit picker."""
    cert = data.get("cert_type", "none")
    cert_input = data.get("cert_input_type")
    visible: list[tuple[str, str]] = []

    for key, locale_key in EDIT_FIELD_SPECS:
        if key == "ielts_score" and cert != "IELTS":
            continue
        if key == "cefr_level" and cert != "CEFR":
            continue
        if key == "other_cert" and cert != "other":
            continue
        if key == "cert_id" and (cert == "none" or cert_input != "id"):
            continue
        if key == "cert_image" and (cert == "none" or cert_input != "image"):
            continue
        if key in ("ielts_score", "cefr_level", "other_cert", "cert_id", "cert_image") and cert == "none":
            continue
        visible.append((key, locale_key))
    return visible


EDIT_FIELD_TO_STEP = {
    "full_name": "full_name",
    "phone": "phone",
    "age": "age",
    "education": "education",
    "direction": "direction",
    "passport": "passport_type",
    "cert_type": "cert_type",
    "ielts_score": "ielts_score",
    "cefr_level": "cefr_level",
    "other_cert": "other_cert_name",
    "cert_id": "cert_id",
    "cert_image": "cert_image",
    "exam_date": "exam_date",
    "contact_time": "contact_time",
    "email": "email",
    "payment_method": "payment_method",
    "payment_receipt": "payment_receipt",
}

EDIT_COMPLETION_STEPS: dict[str, set[str]] = {
    "full_name": {"full_name"},
    "phone": {"phone"},
    "age": {"age"},
    "education": {"education"},
    "direction": {"direction"},
    "passport": {"passport_number", "passport_image_more"},
    "cert_type": {"cert_type"},
    "ielts_score": {"ielts_score"},
    "cefr_level": {"cefr_level"},
    "other_cert": {"other_cert_result"},
    "cert_id": {"cert_id"},
    "cert_image": {"cert_image"},
    "exam_date": {"exam_date"},
    "contact_time": {"contact_time"},
    "email": {"email"},
    "payment_method": {"payment_method"},
    "payment_receipt": {"payment_receipt"},
}
