"""
superadmin_content.py — Super Admin content management (institution, FAQ, guide, programs, etc.)
"""
import json
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.utils.keyboard import InlineKeyboardBuilder

from filters.roles import IsSuperAdmin
from keyboards.keyboards import superadmin_kb
from utils.states import SuperAdminFSM
from services.content_settings import (
    get_university_name, get_welcome, get_contacts, get_programs,
    get_faq, get_guide, get_ai_prompt, get_ai_provider,
    set_university_name, set_welcome, set_contacts_field,
    add_faq_item, remove_faq_item, set_guide, add_program, remove_program,
    set_payment_merchant, set_payme_instructions, set_click_instructions,
    set_ai_prompt, set_ai_provider, slugify, get_payment_merchant,
)
from services.ai.providers import AI_PROVIDERS, PROVIDER_LABELS
from services.ai.service import provider_has_api_key
from config import settings

router = Router()

LANG_OPTIONS = [
    ("🇺🇿 O'zbek", "uz"),
    ("🇷🇺 Русский", "ru"),
    ("🇬🇧 English", "en"),
]


def _lang_from_cb(call: CallbackQuery) -> str:
    """Extract language code from callbacks like sa:newslang:uz."""
    return call.data.rsplit(":", 1)[1]


from database.models import Language
from locales.texts import t
from utils.admin_navigation import enter_fsm, cancel_kb


def _back_btn(lang: Language):
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_btn_back_settings", lang), callback_data="sa:back")
    return b.as_markup()


def _lang_kb(prefix: str, lang: Language, cancel_return: str = "sa:back"):
    b = InlineKeyboardBuilder()
    for label, code in LANG_OPTIONS:
        b.button(text=label, callback_data=f"{prefix}:{code}")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.button(text=t("btn_cancel", lang), callback_data=f"sa:cancel:{cancel_return}")
    b.adjust(3, 1, 1)
    return b.as_markup()


def _contact_field_label(field: str, lang: Language) -> str:
    key = {
        "phone": "sa_cont_btn_phone",
        "email": "sa_cont_btn_email",
        "address": "sa_field_address",
        "hours": "sa_field_hours",
    }.get(field, field)
    return t(key, lang)


# ── Institution ───────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:institution", IsSuperAdmin)
async def institution_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    name_uz = await get_university_name(db, Language.UZ)
    name_ru = await get_university_name(db, Language.RU)
    name_en = await get_university_name(db, Language.EN)

    b = InlineKeyboardBuilder()
    b.button(text=t("sa_inst_btn_name", lang), callback_data="sa:edit_univ_name")
    b.button(text=t("sa_inst_btn_welcome", lang), callback_data="sa:edit_welcome")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(1)

    await call.message.edit_text(
        t("sa_inst_title", lang, uz=name_uz, ru=name_ru, en=name_en),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data == "sa:edit_univ_name", IsSuperAdmin)
async def ask_univ_name_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_univ_name_lang, "sa:institution")
    await call.message.edit_text(
        t("sa_inst_pick_lang_name", lang),
        reply_markup=_lang_kb("sa:univlang", lang, "sa:institution"),
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_univ_name_lang, F.data.startswith("sa:univlang:"), IsSuperAdmin)
async def ask_univ_name(call: CallbackQuery, state: FSMContext, lang: Language):
    edit_lang = _lang_from_cb(call)
    await state.update_data(edit_lang=edit_lang)
    await enter_fsm(state, SuperAdminFSM.waiting_univ_name, "sa:institution")
    await call.message.edit_text(
        t("sa_inst_ask_name", lang, code=edit_lang.upper()),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_univ_name, IsSuperAdmin)
async def save_univ_name(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    content_lang = data.get("edit_lang", "uz")
    await set_university_name(db, content_lang, message.text.strip())
    await state.clear()
    await message.answer(
        t("sa_inst_name_saved", lang, code=content_lang),
        reply_markup=_back_btn(lang),
    )


@router.callback_query(F.data == "sa:edit_welcome", IsSuperAdmin)
async def ask_welcome_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_welcome_lang, "sa:institution")
    await call.message.edit_text(
        t("sa_inst_pick_lang_welcome", lang),
        reply_markup=_lang_kb("sa:welclang", lang, "sa:institution"),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_welcome_lang, F.data.startswith("sa:welclang:"), IsSuperAdmin)
async def ask_welcome_text(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    lang_code = _lang_from_cb(call)
    content_lang = Language(lang_code)
    current = await get_welcome(db, content_lang)
    await state.update_data(edit_lang=lang_code)
    await enter_fsm(state, SuperAdminFSM.waiting_welcome_text, "sa:institution")
    await call.message.edit_text(
        t("sa_inst_ask_welcome", lang, code=lang_code.upper(), current=current[:500]),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_welcome_text, IsSuperAdmin)
async def save_welcome(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await set_welcome(db, data.get("edit_lang", "uz"), message.text.strip())
    await state.clear()
    await message.answer(t("sa_inst_welcome_saved", lang), reply_markup=_back_btn(lang))


# ── Contacts ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:contacts", IsSuperAdmin)
async def contacts_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    c = await get_contacts(db)
    text = t(
        "sa_contacts_title",
        lang,
        phone=c.get("phone", "—"),
        email=c.get("email", "—"),
        addr_uz=c.get("address", {}).get("uz", "—"),
        hours_uz=c.get("hours", {}).get("uz", "—"),
    )
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_cont_btn_phone", lang), callback_data="sa:contact:phone")
    b.button(text=t("sa_cont_btn_email", lang), callback_data="sa:contact:email")
    b.button(text=t("sa_cont_btn_address", lang), callback_data="sa:contact:address")
    b.button(text=t("sa_cont_btn_hours", lang), callback_data="sa:contact:hours")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(2, 1)
    await call.message.edit_text(text, reply_markup=b.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("sa:contact:"), IsSuperAdmin)
async def ask_contact_value(call: CallbackQuery, state: FSMContext, lang: Language):
    field = call.data.split("sa:contact:")[1]
    await state.update_data(contact_field=field)
    label = _contact_field_label(field, lang)
    if field in ("address", "hours"):
        await enter_fsm(state, SuperAdminFSM.waiting_contact_field, "sa:contacts")
        await call.message.edit_text(
            t("sa_cont_pick_lang", lang, field=label),
            reply_markup=_lang_kb(f"sa:contactlang:{field}", lang, "sa:contacts"),
        )
    else:
        await enter_fsm(state, SuperAdminFSM.waiting_contact_value, "sa:contacts")
        await call.message.edit_text(
            t("sa_cont_ask_value", lang, field=label),
            reply_markup=cancel_kb(lang, "sa"),
        )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_contact_field, F.data.startswith("sa:contactlang:"), IsSuperAdmin)
async def ask_contact_localized(call: CallbackQuery, state: FSMContext, lang: Language):
    parts = call.data.split(":")
    field, content_lang = parts[2], parts[3]
    await state.update_data(contact_field=field, edit_lang=content_lang)
    await enter_fsm(state, SuperAdminFSM.waiting_contact_value, "sa:contacts")
    label = _contact_field_label(field, lang)
    await call.message.edit_text(
        t("sa_cont_ask_value_lang", lang, field=label, code=content_lang.upper()),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_contact_value, IsSuperAdmin)
async def save_contact(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    field = data.get("contact_field")
    content_lang = data.get("edit_lang")
    await set_contacts_field(db, field, message.text.strip(), lang=content_lang)
    await state.clear()
    await message.answer(t("sa_cont_saved", lang), reply_markup=_back_btn(lang))


# ── FAQ ───────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:faq", IsSuperAdmin)
async def faq_menu(call: CallbackQuery, lang: Language):
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_faq_btn_add", lang), callback_data="sa:faq_add")
    b.button(text=t("sa_faq_btn_del", lang), callback_data="sa:faq_del")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(1)
    await call.message.edit_text(t("sa_faq_title", lang), reply_markup=b.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "sa:faq_add", IsSuperAdmin)
async def faq_add_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_faq_lang, "sa:faq")
    await call.message.edit_text(
        t("sa_faq_pick_lang", lang),
        reply_markup=_lang_kb("sa:faqlang", lang, "sa:faq"),
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_faq_lang, F.data.startswith("sa:faqlang:"), IsSuperAdmin)
async def faq_ask_question(call: CallbackQuery, state: FSMContext, lang: Language):
    faq_lang = _lang_from_cb(call)
    await state.update_data(faq_lang=faq_lang)
    await enter_fsm(state, SuperAdminFSM.waiting_faq_question, "sa:faq")
    await call.message.edit_text(
        t("sa_faq_ask_question", lang),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_faq_question, IsSuperAdmin)
async def faq_ask_answer(message: Message, state: FSMContext, lang: Language):
    await state.update_data(faq_question=message.text.strip())
    await enter_fsm(state, SuperAdminFSM.waiting_faq_answer, "sa:faq")
    await message.answer(t("sa_faq_ask_answer", lang), reply_markup=cancel_kb(lang, "sa"))


@router.message(SuperAdminFSM.waiting_faq_answer, IsSuperAdmin)
async def faq_save(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await add_faq_item(db, data["faq_lang"], data["faq_question"], message.text.strip())
    await state.clear()
    await message.answer(t("sa_faq_saved", lang), reply_markup=_back_btn(lang))


@router.callback_query(F.data == "sa:faq_del", IsSuperAdmin)
async def faq_del_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await call.message.edit_text(
        t("sa_faq_del_pick_lang", lang),
        reply_markup=_lang_kb("sa:faqdel", lang),
    )
    await state.update_data(faq_action="del")
    await call.answer()


@router.callback_query(F.data.startswith("sa:faqdel:"), IsSuperAdmin)
async def faq_del_list(call: CallbackQuery, db: AsyncSession, lang: Language):
    lang_code = _lang_from_cb(call)
    content_lang = Language(lang_code)
    items = await get_faq(db, content_lang)
    if not items:
        await call.answer(t("sa_faq_empty", lang), show_alert=True)
        return
    b = InlineKeyboardBuilder()
    for i, (q, _) in enumerate(items):
        b.button(text=f"🗑 {q[:40]}", callback_data=f"sa:faqrm:{lang_code}:{i}")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:faq")
    b.adjust(1)
    await call.message.edit_text(
        t("sa_faq_del_pick_q", lang),
        reply_markup=b.as_markup(),
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:faqrm:"), IsSuperAdmin)
async def faq_remove(call: CallbackQuery, db: AsyncSession, lang: Language):
    parts = call.data.split(":")
    content_lang, idx = parts[2], int(parts[3])
    ok = await remove_faq_item(db, content_lang, idx)
    await call.answer(
        t("sa_removed_ok", lang) if ok else t("sa_error", lang),
        show_alert=True,
    )
    await faq_menu(call, lang)


# ── Guide ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:guide", IsSuperAdmin)
async def guide_menu(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_guide_lang, "sa:back")
    await call.message.edit_text(
        t("sa_guide_pick_lang", lang),
        reply_markup=_lang_kb("sa:guidelang", lang, "sa:back"),
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_guide_lang, F.data.startswith("sa:guidelang:"), IsSuperAdmin)
async def guide_ask_text(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    lang_code = _lang_from_cb(call)
    content_lang = Language(lang_code)
    current = await get_guide(db, content_lang)
    await state.update_data(edit_lang=lang_code)
    await enter_fsm(state, SuperAdminFSM.waiting_guide_text, "sa:back")
    preview = current[:400] + ("..." if len(current) > 400 else "")
    await call.message.edit_text(
        t("sa_guide_ask", lang, code=lang_code.upper(), current=preview),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_guide_text, IsSuperAdmin)
async def guide_save(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await set_guide(db, data.get("edit_lang", "uz"), message.text.strip())
    await state.clear()
    await message.answer(t("sa_guide_saved", lang), reply_markup=_back_btn(lang))


# ── Programs ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:programs", IsSuperAdmin)
async def programs_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    programs = await get_programs(db)
    lines = [f"  • {p.get('emoji', '🎓')} {p.get('id')}" for p in programs]
    prog_list = "\n".join(lines) if lines else t("sa_prog_empty", lang)
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_prog_btn_add", lang), callback_data="sa:prog_add")
    for p in programs:
        b.button(text=f"🗑 {p.get('id')}", callback_data=f"sa:progrm:{p.get('id')}")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(1)
    await call.message.edit_text(
        t("sa_prog_title", lang, list=prog_list),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data == "sa:prog_add", IsSuperAdmin)
async def prog_ask_id(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_program_id, "sa:programs")
    await call.message.edit_text(
        t("sa_prog_ask_id", lang),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_program_id, IsSuperAdmin)
async def prog_ask_emoji(message: Message, state: FSMContext, lang: Language):
    raw = message.text.strip()
    prog_id = raw if " " not in raw and len(raw) < 25 else slugify(raw)
    await state.update_data(prog_id=prog_id, prog_name_hint=raw)
    await enter_fsm(state, SuperAdminFSM.waiting_program_emoji, "sa:programs")
    await message.answer(t("sa_prog_ask_emoji", lang), reply_markup=cancel_kb(lang, "sa"))


@router.message(SuperAdminFSM.waiting_program_emoji, IsSuperAdmin)
async def prog_ask_names(message: Message, state: FSMContext, lang: Language):
    emoji = message.text.strip()[:4] or "🎓"
    await state.update_data(prog_emoji=emoji)
    await enter_fsm(state, SuperAdminFSM.waiting_program_names, "sa:programs")
    await message.answer(
        t("sa_prog_ask_names", lang),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )


@router.message(SuperAdminFSM.waiting_program_names, IsSuperAdmin)
async def prog_save(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    parts = [p.strip() for p in message.text.split(",")]
    if len(parts) < 3:
        hint = data.get("prog_name_hint", data.get("prog_id", ""))
        parts = [hint, hint, hint]
    await add_program(db, data["prog_id"], data["prog_emoji"], parts[0], parts[1], parts[2])
    await state.clear()
    await message.answer(
        t("sa_prog_saved", lang, id=data["prog_id"]),
        reply_markup=_back_btn(lang),
    )


@router.callback_query(F.data.startswith("sa:progrm:"), IsSuperAdmin)
async def prog_remove(call: CallbackQuery, db: AsyncSession, lang: Language):
    pid = call.data.split("sa:progrm:")[1]
    ok = await remove_program(db, pid)
    await call.answer(
        t("sa_removed_ok", lang) if ok else t("sa_error", lang),
        show_alert=True,
    )
    await programs_menu(call, db, lang)


# ── Payment texts ─────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:payment_texts", IsSuperAdmin)
async def payment_texts_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    m = await get_payment_merchant(db)
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_pt_btn_payme_search", lang), callback_data="sa:merchant:payme_search")
    b.button(text=t("sa_pt_btn_payme_name", lang), callback_data="sa:merchant:payme_name")
    b.button(text=t("sa_pt_btn_click_name", lang), callback_data="sa:merchant:click_name")
    b.button(text=t("sa_pt_btn_payme_instr", lang), callback_data="sa:payme_instr")
    b.button(text=t("sa_pt_btn_click_instr", lang), callback_data="sa:click_instr")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(1)
    await call.message.edit_text(
        t(
            "sa_pt_title",
            lang,
            payme_search=m.get("payme_search"),
            payme_name=m.get("payme_name"),
            click_name=m.get("click_name"),
        ),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:merchant:"), IsSuperAdmin)
async def ask_merchant(call: CallbackQuery, state: FSMContext, lang: Language):
    field = call.data.split("sa:merchant:")[1]
    await state.update_data(merchant_field=field)
    await enter_fsm(state, SuperAdminFSM.waiting_merchant_value, "sa:payment_texts")
    await call.message.edit_text(
        t("sa_pt_ask_value", lang, field=field),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_merchant_value, IsSuperAdmin)
async def save_merchant(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await set_payment_merchant(db, data["merchant_field"], message.text.strip())
    await state.clear()
    await message.answer(t("sa_pt_saved", lang), reply_markup=_back_btn(lang))


@router.callback_query(F.data == "sa:payme_instr", IsSuperAdmin)
async def payme_instr_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_payme_instr_lang, "sa:payment_texts")
    await call.message.edit_text(
        t("sa_pt_payme_pick_lang", lang),
        reply_markup=_lang_kb("sa:paymelang", lang, "sa:payment_texts"),
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_payme_instr_lang, F.data.startswith("sa:paymelang:"), IsSuperAdmin)
async def payme_instr_text(call: CallbackQuery, state: FSMContext, lang: Language):
    content_lang = _lang_from_cb(call)
    await state.update_data(edit_lang=content_lang)
    await enter_fsm(state, SuperAdminFSM.waiting_payme_instr_text, "sa:payment_texts")
    await call.message.edit_text(
        t("sa_pt_payme_ask", lang, code=content_lang.upper()),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_payme_instr_text, IsSuperAdmin)
async def save_payme_instr(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await set_payme_instructions(db, data["edit_lang"], message.text.strip())
    await state.clear()
    await message.answer(t("sa_pt_payme_saved", lang), reply_markup=_back_btn(lang))


@router.callback_query(F.data == "sa:click_instr", IsSuperAdmin)
async def click_instr_lang(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_click_instr_lang, "sa:payment_texts")
    await call.message.edit_text(
        t("sa_pt_click_pick_lang", lang),
        reply_markup=_lang_kb("sa:clicklang", lang, "sa:payment_texts"),
    )
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_click_instr_lang, F.data.startswith("sa:clicklang:"), IsSuperAdmin)
async def click_instr_text(call: CallbackQuery, state: FSMContext, lang: Language):
    content_lang = _lang_from_cb(call)
    await state.update_data(edit_lang=content_lang)
    await enter_fsm(state, SuperAdminFSM.waiting_click_instr_text, "sa:payment_texts")
    await call.message.edit_text(
        t("sa_pt_click_ask", lang, code=content_lang.upper()),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_click_instr_text, IsSuperAdmin)
async def save_click_instr(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    await set_click_instructions(db, data["edit_lang"], message.text.strip())
    await state.clear()
    await message.answer(t("sa_pt_click_saved", lang), reply_markup=_back_btn(lang))


# ── AI provider ───────────────────────────────────────────────────────────────

def _ai_provider_kb(current: str, lang: Language):
    builder = InlineKeyboardBuilder()
    for p in AI_PROVIDERS:
        mark = "✅ " if p == current else ""
        builder.button(text=f"{mark}{PROVIDER_LABELS[p]}", callback_data=f"sa:ai_set:{p}")
    builder.button(text=t("sa_ai_btn_prompt", lang), callback_data="sa:ai_prompt")
    builder.button(text=t("sa_ai_btn_back_panel", lang), callback_data="adm:superadmin")
    builder.adjust(1)
    return builder.as_markup()


def _ai_keys_block(lang: Language) -> str:
    env_hints = {
        "gemini": "GEMINI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
    }
    lines = []
    for p in AI_PROVIDERS:
        status = "✅" if provider_has_api_key(p) else "❌"
        lines.append(
            t(
                "sa_ai_key_line",
                lang,
                status=status,
                provider=PROVIDER_LABELS[p],
                env_hint=env_hints[p],
            )
        )
    return "\n".join(lines)


@router.callback_query(F.data == "sa:ai_provider", IsSuperAdmin)
async def ai_provider_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    current = await get_ai_provider(db)
    await call.message.edit_text(
        t(
            "sa_ai_title",
            lang,
            current=PROVIDER_LABELS.get(current, current),
            keys=_ai_keys_block(lang),
            env_default=settings.AI_PROVIDER,
        ),
        reply_markup=_ai_provider_kb(current, lang),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:ai_set:"), IsSuperAdmin)
async def ai_provider_set(call: CallbackQuery, db: AsyncSession, lang: Language):
    provider = call.data.split(":")[-1]
    await set_ai_provider(db, provider)
    label = PROVIDER_LABELS.get(provider, provider)
    await call.answer(t("sa_ai_provider_set", lang, provider=label), show_alert=True)
    await ai_provider_menu(call, db, lang)


# ── AI prompt ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:ai_prompt", IsSuperAdmin)
async def ai_prompt_menu(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    current = await get_ai_prompt(db)
    preview = current[:500] + ("..." if len(current) > 500 else "")
    await enter_fsm(state, SuperAdminFSM.waiting_ai_prompt, "sa:back")
    await call.message.edit_text(
        t("sa_ai_prompt_title", lang, preview=preview),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_ai_prompt, IsSuperAdmin)
async def save_ai_prompt(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    await set_ai_prompt(db, message.text.strip())
    await state.clear()
    await message.answer(t("sa_ai_prompt_saved", lang), reply_markup=_back_btn(lang))
