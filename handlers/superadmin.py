"""
superadmin.py — Super Admin settings panel.

Super Admin can change WITHOUT touching the code:
- Payment amount
- Exam dates (add/remove)
- PayMe / Click QR codes
- User roles
- Stats visibility
"""
import json
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.utils.keyboard import InlineKeyboardBuilder

from filters.roles import IsSuperAdmin, IsAdmin
from keyboards.keyboards import superadmin_kb, admin_main_kb, back_to_main_kb
from utils.states import SuperAdminFSM
from database.repository import (
    get_setting, set_setting, update_user_role, get_user, get_all_staff,
    toggle_user_blocked, find_user_by_username, remove_user_from_team,
)
from database.models import Language, UserRole
from locales.texts import t
from locales.staff_texts import TEAM_ROLE_LABEL_KEYS, ROLE_NOTIF_KEYS
from utils.admin_navigation import enter_fsm, cancel_kb

router = Router()


# ── Entry ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:superadmin", IsSuperAdmin)
@router.callback_query(F.data == "sa:back", IsSuperAdmin)
async def superadmin_panel(call: CallbackQuery, state: FSMContext, lang: Language):
    await state.clear()
    await call.message.edit_text(
        t("sa_panel_title", lang),
        reply_markup=superadmin_kb(lang),
        parse_mode="HTML",
    )
    await call.answer()


# ── Payment amount ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:payment_amount", IsSuperAdmin)
async def ask_payment_amount(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    current = await get_setting(db, "payment_amount") or "200000"
    await enter_fsm(state, SuperAdminFSM.waiting_payment_amount, "sa:back")
    await call.message.edit_text(
        t("sa_pay_amount_title", lang, current=current),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_payment_amount, IsSuperAdmin)
async def save_payment_amount(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    raw = message.text.strip().replace(" ", "").replace(",", "")
    try:
        amount = int(raw)
        assert 10000 <= amount <= 10_000_000
    except (ValueError, AssertionError):
        await message.answer(t("sa_pay_amount_invalid", lang))
        return

    await set_setting(db, "payment_amount", str(amount))
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text=t("sa_btn_back_settings", lang), callback_data="sa:back")
    await message.answer(
        t("sa_pay_amount_saved", lang, amount=f"{amount:,}".replace(",", " ")),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )


# ── Exam dates ────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:exam_dates", IsSuperAdmin)
async def manage_exam_dates(call: CallbackQuery, db: AsyncSession, lang: Language):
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
    await call.message.edit_text(
        t("sa_exam_dates_title", lang, dates=dates_str),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:deldate:"), IsSuperAdmin)
async def delete_exam_date(call: CallbackQuery, db: AsyncSession, lang: Language):
    date_to_del = call.data.split("sa:deldate:")[1]
    raw = await get_setting(db, "exam_dates")
    try:
        dates = json.loads(raw) if raw else []
    except Exception:
        dates = []
    dates = [d for d in dates if d != date_to_del]
    await set_setting(db, "exam_dates", json.dumps(dates))
    await call.answer(t("sa_exam_deleted", lang, date=date_to_del), show_alert=True)
    await manage_exam_dates(call, db, lang)


@router.callback_query(F.data == "sa:adddate", IsSuperAdmin)
async def ask_add_date(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_exam_dates, "sa:exam_dates")
    await call.message.edit_text(
        t("sa_exam_add_prompt", lang),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_exam_dates, IsSuperAdmin)
async def save_exam_date(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    import re
    date = message.text.strip()
    if not re.match(r"^\d{2}\.\d{2}\.\d{4}$", date):
        await message.answer(t("sa_exam_format_error", lang))
        return
    raw = await get_setting(db, "exam_dates")
    try:
        dates = json.loads(raw) if raw else []
    except Exception:
        dates = []
    if date not in dates:
        dates.append(date)
        dates.sort()
    await set_setting(db, "exam_dates", json.dumps(dates))
    await state.clear()
    builder = InlineKeyboardBuilder()
    builder.button(text=t("sa_exam_btn_list", lang), callback_data="sa:exam_dates")
    builder.button(text=t("sa_btn_back_settings", lang), callback_data="sa:back")
    builder.adjust(1)
    await message.answer(
        t("sa_exam_added", lang, date=date),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )


# ── QR codes ──────────────────────────────────────────────────────────────────

@router.callback_query(F.data.in_({"sa:qr_payme", "sa:qr_click"}), IsSuperAdmin)
async def ask_qr_code(call: CallbackQuery, state: FSMContext, lang: Language):
    method = "payme" if call.data == "sa:qr_payme" else "click"
    label = "PayMe" if method == "payme" else "Click"
    await state.update_data(qr_method=method)
    fsm_state = SuperAdminFSM.waiting_qr_payme if method == "payme" else SuperAdminFSM.waiting_qr_click
    await enter_fsm(state, fsm_state, "sa:back")
    await call.message.edit_text(
        t("sa_qr_prompt", lang, label=label),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_qr_payme, F.photo, IsSuperAdmin)
async def save_qr_payme(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    await _save_qr(message, state, db, "payme", lang)


@router.message(SuperAdminFSM.waiting_qr_click, F.photo, IsSuperAdmin)
async def save_qr_click(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    await _save_qr(message, state, db, "click", lang)


async def _save_qr(message: Message, state: FSMContext, db: AsyncSession, method: str, lang: Language):
    file_id = message.photo[-1].file_id
    await set_setting(db, f"qr_{method}", file_id)
    await state.clear()
    label = "PayMe" if method == "payme" else "Click"
    builder = InlineKeyboardBuilder()
    builder.button(text=t("sa_btn_back_settings", lang), callback_data="sa:back")
    await message.answer(
        t("sa_qr_saved", lang, label=label),
        reply_markup=builder.as_markup(),
    )


# ── Roles & team management ───────────────────────────────────────────────────

STAFF_ROLE_VALUES = ("operator", "admin", "finance", "viewer", "super_admin")


def _role_label(role_val: str, lang: Language) -> str:
    key = TEAM_ROLE_LABEL_KEYS.get(role_val)
    return t(key, lang) if key else role_val


def _user_display_name(user) -> str:
    return user.full_name or user.username or str(user.id)


def _user_manage_text(user, lang: Language) -> str:
    status = t("team_status_blocked", lang) if user.is_blocked else t("team_status_active", lang)
    role_label = _role_label(user.role.value, lang)
    return t(
        "team_user_card", lang,
        name=_user_display_name(user),
        uid=user.id,
        role=role_label,
        status=status,
        hint=t("team_user_manage_hint", lang),
    )


def _user_manage_kb(uid: int, user, actor_id: int, lang: Language):
    builder = InlineKeyboardBuilder()
    for role_val in STAFF_ROLE_VALUES:
        mark = "✅ " if user.role.value == role_val else ""
        builder.button(
            text=f"{mark}{_role_label(role_val, lang)}",
            callback_data=f"sa:setrole:{uid}:{role_val}",
        )
    if user.role != UserRole.APPLICANT:
        builder.button(text=t("team_btn_remove", lang), callback_data=f"sa:remove_team:{uid}")
    if uid != actor_id:
        block_label = t("team_btn_unblock", lang) if user.is_blocked else t("team_btn_block", lang)
        builder.button(text=block_label, callback_data=f"sa:toggleblock:{uid}")
    builder.button(text=t("team_btn_back_list", lang), callback_data="sa:team")
    builder.adjust(1)
    return builder.as_markup()


async def _notify_role_change(bot: Bot, uid: int, role_val: str, lang: Language) -> None:
    key = ROLE_NOTIF_KEYS.get(role_val)
    if key:
        try:
            await bot.send_message(uid, t(key, lang))
        except Exception:
            pass


async def _show_user_manage(target, db: AsyncSession, uid: int, actor_id: int, lang: Language, *, edit: bool = True):
    user = await get_user(db, uid)
    if not user:
        text = t("sa_user_not_found", lang)
        kb = InlineKeyboardBuilder()
        kb.button(text=t("sa_btn_team", lang), callback_data="sa:team")
        markup = kb.as_markup()
        if edit and hasattr(target, "edit_text"):
            await target.edit_text(text, reply_markup=markup, parse_mode="HTML")
        else:
            await target.answer(text, reply_markup=markup, parse_mode="HTML")
        return

    text = _user_manage_text(user, lang)
    kb = _user_manage_kb(uid, user, actor_id, lang)
    if edit and hasattr(target, "edit_text"):
        await target.edit_text(text, reply_markup=kb, parse_mode="HTML")
    else:
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


def _team_summary(staff: list, lang: Language) -> str:
    if not staff:
        return t("team_empty", lang)
    by_role: dict[str, int] = {}
    blocked = 0
    for u in staff:
        by_role[u.role.value] = by_role.get(u.role.value, 0) + 1
        if u.is_blocked:
            blocked += 1
    parts = [f"  • {_role_label(r, lang)}: {c}" for r, c in sorted(by_role.items())]
    summary = "\n".join(parts)
    if blocked:
        summary += t("team_blocked_summary", lang, count=blocked)
    return summary


@router.callback_query(F.data == "sa:roles", IsSuperAdmin)
@router.callback_query(F.data == "sa:team", IsSuperAdmin)
@router.callback_query(F.data == "sa:teamfilter:all", IsSuperAdmin)
async def team_menu(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    await state.clear()
    staff = await get_all_staff(db)
    summary = _team_summary(staff, lang)

    builder = InlineKeyboardBuilder()
    for u in staff[:20]:
        icon = "🚫" if u.is_blocked else "✅"
        short = _user_display_name(u)[:28]
        role_short = _role_label(u.role.value, lang)[:12]
        builder.button(text=f"{icon} {short} ({role_short})", callback_data=f"sa:uview:{u.id}")
    builder.button(text=t("team_btn_assign", lang), callback_data="sa:roles_assign")
    builder.button(text=t("team_btn_search", lang), callback_data="sa:team_search")
    builder.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    builder.adjust(1)

    extra = t("team_more_staff", lang, count=len(staff) - 20) if len(staff) > 20 else ""
    await call.message.edit_text(
        f"{t('team_title', lang, count=len(staff))}\n\n{summary}{extra}\n\n{t('team_tap_hint', lang)}",
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:uview:"), IsSuperAdmin)
async def user_manage(call: CallbackQuery, db: AsyncSession, lang: Language):
    uid = int(call.data.rsplit(":", 1)[1])
    await _show_user_manage(call.message, db, uid, call.from_user.id, lang)
    await call.answer()


@router.callback_query(F.data == "sa:roles_assign", IsSuperAdmin)
async def roles_assign_start(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_role_user_id, "sa:team")
    await call.message.edit_text(
        f"{t('team_assign_prompt', lang)}\n{t('team_assign_hint', lang)}",
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


async def _resolve_user_input(db: AsyncSession, raw: str):
    raw = raw.strip()
    if raw.startswith("@"):
        return await find_user_by_username(db, raw)
    try:
        return await get_user(db, int(raw))
    except ValueError:
        return None


@router.message(SuperAdminFSM.waiting_role_user_id, IsSuperAdmin)
async def get_role_user(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    user = await _resolve_user_input(db, message.text)
    if not user:
        await message.answer(t("sa_user_not_found_start", lang))
        return
    await state.clear()
    await _show_user_manage(message, db, user.id, message.from_user.id, lang, edit=False)


@router.callback_query(F.data.startswith("sa:setrole:"), IsSuperAdmin)
async def set_user_role(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    parts = call.data.split(":")
    uid = int(parts[2])
    role_val = parts[3]
    actor_id = call.from_user.id

    if uid == actor_id and role_val != "super_admin":
        await call.answer(t("team_cannot_demote_self", lang), show_alert=True)
        return

    try:
        role = UserRole(role_val)
    except ValueError:
        await call.answer(t("team_invalid_role", lang), show_alert=True)
        return

    user = await get_user(db, uid)
    if not user:
        await call.answer(t("sa_user_not_found", lang), show_alert=True)
        return

    await update_user_role(db, uid, role)
    await state.clear()
    target_user = await get_user(db, uid)
    target_lang = target_user.language if target_user else Language.UZ
    await _notify_role_change(call.bot, uid, role_val, target_lang)

    label = _role_label(role_val, lang)
    await call.answer(t("team_role_changed", lang, role=label), show_alert=True)
    await _show_user_manage(call.message, db, uid, actor_id, lang)


@router.callback_query(F.data.startswith("sa:remove_team:"), IsSuperAdmin)
async def remove_from_team(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    uid = int(call.data.rsplit(":", 1)[1])
    actor_id = call.from_user.id

    if uid == actor_id:
        await call.answer(t("team_cannot_remove_self", lang), show_alert=True)
        return

    user = await get_user(db, uid)
    if not user:
        await call.answer(t("sa_user_not_found", lang), show_alert=True)
        return

    if user.role == UserRole.APPLICANT:
        await call.answer(t("team_already_applicant", lang), show_alert=True)
        return

    await remove_user_from_team(db, uid)
    await state.clear()
    target_user = await get_user(db, uid)
    target_lang = target_user.language if target_user else Language.UZ
    await _notify_role_change(call.bot, uid, "applicant", target_lang)

    await call.answer(t("team_removed_ok", lang), show_alert=True)
    await _show_user_manage(call.message, db, uid, actor_id, lang)


@router.callback_query(F.data.startswith("sa:toggleblock:"), IsSuperAdmin)
async def toggle_block(call: CallbackQuery, db: AsyncSession, lang: Language):
    uid = int(call.data.rsplit(":", 1)[1])
    actor_id = call.from_user.id

    if uid == actor_id:
        await call.answer(t("team_cannot_block_self", lang), show_alert=True)
        return

    blocked = await toggle_user_blocked(db, uid)
    target_user = await get_user(db, uid)
    target_lang = target_user.language if target_user else Language.UZ
    if blocked:
        try:
            await call.bot.send_message(uid, t("role_blocked_user", target_lang))
        except Exception:
            pass
        await call.answer(t("team_blocked_ok", lang), show_alert=True)
    else:
        try:
            await call.bot.send_message(uid, t("role_unblocked_user", target_lang))
        except Exception:
            pass
        await call.answer(t("team_unblocked_ok", lang), show_alert=True)

    await _show_user_manage(call.message, db, uid, actor_id, lang)


@router.callback_query(F.data == "sa:team_search", IsSuperAdmin)
async def team_search_start(call: CallbackQuery, state: FSMContext, lang: Language):
    await enter_fsm(state, SuperAdminFSM.waiting_team_search, "sa:team")
    await call.message.edit_text(
        t("team_search_prompt", lang),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_team_search, IsSuperAdmin)
async def team_search_result(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    user = await _resolve_user_input(db, message.text)
    if not user:
        await message.answer(t("sa_user_not_found_start", lang))
        return
    await state.clear()
    await _show_user_manage(message, db, user.id, message.from_user.id, lang, edit=False)


# ── Stats visibility ──────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:stats_visibility", IsSuperAdmin)
async def stats_visibility(call: CallbackQuery, db: AsyncSession, lang: Language):
    current = await get_setting(db, "stats_visible_to") or "admin"
    options = [
        (t("sa_stats_opt_super", lang), "super_admin"),
        (t("sa_stats_opt_admin", lang), "admin"),
        (t("sa_stats_opt_operator", lang), "operator"),
        (t("sa_stats_opt_all", lang), "all"),
    ]
    builder = InlineKeyboardBuilder()
    for label, val in options:
        mark = "✅ " if val == current else ""
        builder.button(text=f"{mark}{label}", callback_data=f"sa:setstats:{val}")
    builder.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    builder.adjust(1)
    await call.message.edit_text(
        t("sa_stats_title", lang),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:setstats:"), IsSuperAdmin)
async def set_stats_visibility(call: CallbackQuery, db: AsyncSession, lang: Language):
    val = call.data.split("sa:setstats:")[1]
    await set_setting(db, "stats_visible_to", val)
    await call.answer(t("sa_saved", lang), show_alert=True)
    await stats_visibility(call, db, lang)
