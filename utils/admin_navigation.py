"""Cancel / back navigation for Admin and Super Admin FSM flows."""
from __future__ import annotations

import json

from aiogram import Router, F
from aiogram.filters import Filter, StateFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Language
from database.repository import get_application, get_setting, get_all_staff
from filters.roles import IsOperator, IsSuperAdmin
from locales.texts import t
from utils.states import AdminFSM, SuperAdminFSM

router = Router()

CANCEL_ADM = "adm:cancel"
CANCEL_SA = "sa:cancel"
KEY_CANCEL_RETURN = "cancel_return"


class CancelTextFilter(Filter):
    async def __call__(self, message: Message) -> bool:
        return is_cancel_text(message.text)


async def enter_fsm(state: FSMContext, fsm_state, cancel_return: str) -> None:
    await state.update_data(**{KEY_CANCEL_RETURN: cancel_return})
    await state.set_state(fsm_state)


def cancel_kb(lang: Language, scope: str):
    cb = CANCEL_ADM if scope == "adm" else CANCEL_SA
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_cancel", lang), callback_data=cb)
    return builder.as_markup()


def with_cancel(kb, lang: Language, scope: str):
    cb = CANCEL_ADM if scope == "adm" else CANCEL_SA
    builder = InlineKeyboardBuilder()
    if kb:
        for row in kb.inline_keyboard:
            builder.row(*row)
    builder.button(text=t("btn_cancel", lang), callback_data=cb)
    builder.adjust(1)
    return builder.as_markup()


def is_cancel_text(text: str | None) -> bool:
    if not text:
        return False
    normalized = text.strip()
    if normalized.lower() in ("/cancel", "cancel", "bekor qilish", "отмена", "bekor"):
        return True
    for lang in Language:
        label = t("btn_cancel", lang)
        plain = label.replace("❌", "").strip()
        if normalized == label or normalized == plain:
            return True
    return False


def _resolve_cancel_target(callback_data: str, scope: str, state_data: dict) -> str:
    prefix = CANCEL_ADM if scope == "adm" else CANCEL_SA
    if callback_data == prefix:
        default = "adm:main" if scope == "adm" else "sa:back"
        return state_data.get(KEY_CANCEL_RETURN, default)
    if callback_data.startswith(f"{prefix}:"):
        return callback_data[len(prefix) + 1:]
    return "adm:main" if scope == "adm" else "sa:back"


async def dispatch_cancel(
    target: str,
    *,
    call: CallbackQuery | None = None,
    message: Message | None = None,
    state: FSMContext,
    db: AsyncSession,
    lang: Language,
) -> None:
    await state.clear()

    from keyboards.keyboards import admin_main_kb, superadmin_kb, application_actions_kb
    from handlers.admin import _app_card

    if target == "adm:main":
        text = t("admin_panel_title", lang)
        from database.repository import get_user as _get_user
        u = await _get_user(db, call.from_user.id if call else message.from_user.id)
        kb = admin_main_kb(lang, u.role if u else None)
        if call:
            await call.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        elif message:
            await message.answer(text, reply_markup=kb, parse_mode="HTML")
        return

    if target.startswith("app:view:"):
        app_id = int(target.split(":")[2])
        app = await get_application(db, app_id)
        if not app:
            text = t("admin_app_not_found", lang)
            if call:
                await call.answer(text, show_alert=True)
            elif message:
                await message.answer(text)
            return
        text = _app_card(app, lang)
        kb = application_actions_kb(app_id, lang, app.status.value)
        if call:
            await call.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        elif message:
            await message.answer(text, reply_markup=kb, parse_mode="HTML")
        return

    if target == "sa:back":
        text = t("sa_panel_title", lang)
        kb = superadmin_kb(lang)
        if call:
            await call.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        elif message:
            await message.answer(text, reply_markup=kb, parse_mode="HTML")
        return

    if call:
        await _route_sa_call(target, call, state, db, lang)
        return

    if message:
        await _route_sa_message(target, message, db, lang)


async def _route_sa_call(target: str, call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    from handlers import superadmin as sa_mod
    from handlers import superadmin_content as sac_mod
    from handlers import superadmin_news as sa_news_mod
    from keyboards.keyboards import superadmin_kb

    routes = {
        "sa:team": lambda: sa_mod.team_menu(call, state=state, db=db, lang=lang),
        "sa:exam_dates": lambda: sa_mod.manage_exam_dates(call, db=db, lang=lang),
        "sa:institution": lambda: sac_mod.institution_menu(call, db=db, lang=lang),
        "sa:contacts": lambda: sac_mod.contacts_menu(call, db=db, lang=lang),
        "sa:faq": lambda: sac_mod.faq_menu(call, lang=lang),
        "sa:programs": lambda: sac_mod.programs_menu(call, db=db, lang=lang),
        "sa:payment_texts": lambda: sac_mod.payment_texts_menu(call, db=db, lang=lang),
        "sa:guide": lambda: sac_mod.guide_menu(call, state=state, lang=lang),
        "sa:news": lambda: sa_news_mod.news_menu(call, state=state, db=db, lang=lang),
        "sa:ai_prompt": lambda: sac_mod.ai_prompt_menu(call, state=state, db=db, lang=lang),
        "sa:ai_provider": lambda: sac_mod.ai_provider_menu(call, db=db, lang=lang),
    }
    fn = routes.get(target)
    if fn:
        await fn()
    else:
        await call.message.edit_text(
            t("sa_panel_title", lang),
            reply_markup=superadmin_kb(lang),
            parse_mode="HTML",
        )


async def _route_sa_message(target: str, message: Message, db: AsyncSession, lang: Language):
    from handlers import superadmin as sa_mod
    from services.content_settings import get_university_name, get_programs, get_payment_merchant
    from keyboards.keyboards import superadmin_kb

    if target == "sa:team":
        staff = await get_all_staff(db)
        summary = sa_mod._team_summary(staff, lang)
        builder = InlineKeyboardBuilder()
        for u in staff[:20]:
            icon = "🚫" if u.is_blocked else "✅"
            short = sa_mod._user_display_name(u)[:28]
            role_short = sa_mod._role_label(u.role.value, lang)[:12]
            builder.button(text=f"{icon} {short} ({role_short})", callback_data=f"sa:uview:{u.id}")
        builder.button(text=t("team_btn_assign", lang), callback_data="sa:roles_assign")
        builder.button(text=t("team_btn_search", lang), callback_data="sa:team_search")
        builder.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        builder.adjust(1)
        extra = t("team_more_staff", lang, count=len(staff) - 20) if len(staff) > 20 else ""
        await message.answer(
            f"{t('team_title', lang, count=len(staff))}\n\n{summary}{extra}\n\n{t('team_tap_hint', lang)}",
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )
        return

    if target == "sa:exam_dates":
        raw = await get_setting(db, "exam_dates")
        try:
            dates = json.loads(raw) if raw else ["13.05.2026", "10.06.2026", "24.06.2026", "15.07.2026"]
        except Exception:
            dates = ["13.05.2026", "10.06.2026", "24.06.2026", "15.07.2026"]
        builder = InlineKeyboardBuilder()
        for d in dates:
            builder.button(text=f"🗑 {d}", callback_data=f"sa:deldate:{d}")
        builder.button(text=t("sa_exam_btn_add", lang), callback_data="sa:adddate")
        builder.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        builder.adjust(1)
        dates_str = "\n".join(f"  • {d}" for d in dates)
        await message.answer(
            t("sa_exam_dates_title", lang, dates=dates_str),
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )
        return

    if target == "sa:institution":
        name_uz = await get_university_name(db, Language.UZ)
        name_ru = await get_university_name(db, Language.RU)
        name_en = await get_university_name(db, Language.EN)
        b = InlineKeyboardBuilder()
        b.button(text=t("sa_inst_btn_name", lang), callback_data="sa:edit_univ_name")
        b.button(text=t("sa_inst_btn_welcome", lang), callback_data="sa:edit_welcome")
        b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        b.adjust(1)
        await message.answer(
            t("sa_inst_title", lang, uz=name_uz, ru=name_ru, en=name_en),
            reply_markup=b.as_markup(),
            parse_mode="HTML",
        )
        return

    if target == "sa:faq":
        b = InlineKeyboardBuilder()
        b.button(text=t("sa_faq_btn_add", lang), callback_data="sa:faq_add")
        b.button(text=t("sa_faq_btn_del", lang), callback_data="sa:faq_del")
        b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        b.adjust(1)
        await message.answer(t("sa_faq_title", lang), reply_markup=b.as_markup(), parse_mode="HTML")
        return

    if target == "sa:programs":
        programs = await get_programs(db)
        lines = [f"  • {p.get('emoji', '🎓')} {p.get('id')}" for p in programs]
        prog_list = "\n".join(lines) if lines else t("sa_prog_empty", lang)
        b = InlineKeyboardBuilder()
        b.button(text=t("sa_prog_btn_add", lang), callback_data="sa:prog_add")
        for p in programs:
            b.button(text=f"🗑 {p.get('id')}", callback_data=f"sa:progrm:{p.get('id')}")
        b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        b.adjust(1)
        await message.answer(
            t("sa_prog_title", lang, list=prog_list),
            reply_markup=b.as_markup(),
            parse_mode="HTML",
        )
        return

    if target == "sa:payment_texts":
        m = await get_payment_merchant(db)
        b = InlineKeyboardBuilder()
        b.button(text=t("sa_pt_btn_payme_search", lang), callback_data="sa:merchant:payme_search")
        b.button(text=t("sa_pt_btn_payme_name", lang), callback_data="sa:merchant:payme_name")
        b.button(text=t("sa_pt_btn_click_name", lang), callback_data="sa:merchant:click_name")
        b.button(text=t("sa_pt_btn_payme_instr", lang), callback_data="sa:payme_instr")
        b.button(text=t("sa_pt_btn_click_instr", lang), callback_data="sa:click_instr")
        b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
        b.adjust(1)
        await message.answer(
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
        return

    if target == "sa:contacts":
        from services.content_settings import get_contacts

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
        await message.answer(text, reply_markup=b.as_markup(), parse_mode="HTML")
        return

    await message.answer(t("sa_panel_title", lang), reply_markup=superadmin_kb(lang), parse_mode="HTML")


@router.callback_query(F.data.startswith("adm:cancel"), IsOperator)
async def adm_cancel_callback(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    target = _resolve_cancel_target(call.data, "adm", data)
    await dispatch_cancel(target, call=call, state=state, db=db, lang=lang)
    await call.answer(t("adm_cancelled", lang))


@router.callback_query(F.data.startswith("sa:cancel"), IsSuperAdmin)
async def sa_cancel_callback(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    target = _resolve_cancel_target(call.data, "sa", data)
    await dispatch_cancel(target, call=call, state=state, db=db, lang=lang)
    await call.answer(t("adm_cancelled", lang))


@router.message(StateFilter(AdminFSM), CancelTextFilter(), IsOperator)
async def adm_cancel_message(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    target = data.get(KEY_CANCEL_RETURN, "adm:main")
    await dispatch_cancel(target, message=message, state=state, db=db, lang=lang)


@router.message(StateFilter(SuperAdminFSM), CancelTextFilter(), IsSuperAdmin)
async def sa_cancel_message(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    target = data.get(KEY_CANCEL_RETURN, "sa:back")
    await dispatch_cancel(target, message=message, state=state, db=db, lang=lang)
