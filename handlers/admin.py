from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from filters.roles import IsAdmin, IsOperator, IsSuperAdmin, IsFinance, IsViewer, CanBroadcast
from keyboards.keyboards import (
    admin_main_kb, application_actions_kb, status_change_kb,
)
from utils.states import AdminFSM
from database.models import Language, ApplicationStatus, UserRole
from database.repository import (
    get_all_applications, get_application, get_operator_applications,
    update_application_status, assign_operator, get_operators,
    get_leaderboard, get_applications_count, update_user_role,
    get_user, get_setting, set_setting, get_all_staff,
)
from utils.stats_access import can_view_stats
from locales.texts import t, get_status_text
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.admin_navigation import enter_fsm, cancel_kb

router = Router()


def _app_card(app, lang: Language) -> str:
    status_text = get_status_text(app.status.value, lang)
    return t(
        "admin_app_card", lang,
        app_id=app.id,
        full_name=app.full_name,
        phone=app.phone,
        direction=app.direction,
        exam_date=app.exam_date or "—",
        status=status_text,
        operator=app.operator_id or "—",
    )


def _fmt_amount(amount) -> str:
    return f"{amount:,.0f}".replace(",", " ")


# ── Admin panel entry ─────────────────────────────────────────────────────────

@router.message(F.text == "/admin", IsAdmin)
async def admin_panel(message: Message, lang: Language, user):
    await message.answer(
        t("admin_panel_title", lang),
        reply_markup=admin_main_kb(lang, user.role if user else None),
        parse_mode="HTML",
    )


# ── All applications ──────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:all_apps", IsOperator)
async def all_applications(call: CallbackQuery, db: AsyncSession, lang: Language):
    apps = await get_all_applications(db, limit=10)
    if not apps:
        await call.message.edit_text(t("admin_no_apps", lang), reply_markup=admin_main_kb(lang))
        await call.answer()
        return

    builder = InlineKeyboardBuilder()
    for app in apps:
        status_emoji = "🆕" if app.status == ApplicationStatus.NEW else "🔄"
        builder.button(
            text=f"{status_emoji} #{app.id} — {app.full_name[:20]}",
            callback_data=f"app:view:{app.id}"
        )
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    builder.adjust(1)
    await call.message.edit_text(t("admin_apps_list", lang), reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "adm:new_apps", IsOperator)
async def new_applications(call: CallbackQuery, db: AsyncSession, lang: Language):
    apps = await get_all_applications(db, status=ApplicationStatus.NEW, limit=10)
    count = await get_applications_count(db, status=ApplicationStatus.NEW)
    if not apps:
        await call.message.edit_text(t("admin_no_new_apps", lang), reply_markup=admin_main_kb(lang))
        await call.answer()
        return

    builder = InlineKeyboardBuilder()
    for app in apps:
        builder.button(
            text=f"🆕 #{app.id} — {app.full_name[:20]}",
            callback_data=f"app:view:{app.id}"
        )
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    builder.adjust(1)
    await call.message.edit_text(
        t("admin_new_apps_count", lang, count=count),
        reply_markup=builder.as_markup(), parse_mode="HTML"
    )
    await call.answer()


# ── View application ──────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:view:"), IsOperator)
async def view_application(call: CallbackQuery, db: AsyncSession, lang: Language):
    app_id = int(call.data.split(":")[2])
    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_app_not_found", lang), show_alert=True)
        return

    await call.message.edit_text(
        _app_card(app, lang),
        reply_markup=application_actions_kb(app_id, lang, app.status.value),
        parse_mode="HTML"
    )
    await call.answer()


# ── View documents ────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:docs:"), IsViewer)
async def view_documents(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    import json
    app_id = int(call.data.split(":")[2])
    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_app_not_found", lang), show_alert=True)
        return

    await call.answer()
    sent = False

    if app.passport_file_ids:
        try:
            ids = json.loads(app.passport_file_ids)
            for i, fid in enumerate(ids):
                await bot.send_photo(
                    call.from_user.id, fid,
                    caption=t("admin_docs_passport_photo", lang, n=i + 1, app_id=app_id),
                )
                sent = True
        except (json.JSONDecodeError, TypeError):
            pass
    elif app.passport_number:
        await call.message.answer(t("admin_docs_passport_num", lang, app_id=app_id, number=app.passport_number))
        sent = True

    if app.cert_file_id:
        await bot.send_photo(call.from_user.id, app.cert_file_id, caption=t("admin_docs_cert", lang, app_id=app_id))
        sent = True
    if app.payment_receipt_file_id:
        await bot.send_photo(call.from_user.id, app.payment_receipt_file_id, caption=t("admin_docs_receipt", lang, app_id=app_id))
        sent = True

    if not sent:
        await call.message.answer(t("admin_docs_none", lang))


# ── Change status ─────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:status:"), IsOperator)
async def change_status_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    app_id = int(call.data.split(":")[2])
    await call.message.edit_text(
        t("admin_change_status_prompt", lang, app_id=app_id),
        reply_markup=status_change_kb(app_id, lang)
    )
    await call.answer()


@router.callback_query(F.data.startswith("setstatus:"), IsOperator)
async def set_status(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    parts = call.data.split(":")
    app_id = int(parts[1])
    new_status_val = parts[2]

    try:
        new_status = ApplicationStatus(new_status_val)
    except ValueError:
        await call.answer(t("admin_invalid_status", lang), show_alert=True)
        return

    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_app_not_found", lang), show_alert=True)
        return

    await update_application_status(db, app_id, new_status, changed_by=call.from_user.id)

    user_lang = app.user.language if app.user else Language.RU
    status_text = get_status_text(new_status.value, user_lang)
    try:
        await bot.send_message(
            app.user_id,
            t("admin_status_changed_user", user_lang, status=status_text),
            parse_mode="HTML"
        )
    except Exception:
        pass

    await call.answer(t("admin_status_changed_staff", lang, status=new_status.value), show_alert=True)
    await view_application(call, db, lang)


# ── Add comment ───────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:comment:"), IsOperator)
async def ask_comment(call: CallbackQuery, state: FSMContext, lang: Language):
    app_id = int(call.data.split(":")[2])
    await state.update_data(comment_app_id=app_id)
    await enter_fsm(state, AdminFSM.waiting_comment, f"app:view:{app_id}")
    await call.message.answer(
        t("admin_ask_comment", lang),
        reply_markup=cancel_kb(lang, "adm"),
    )
    await call.answer()


@router.message(AdminFSM.waiting_comment, IsOperator)
async def save_comment(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    data = await state.get_data()
    app_id = data.get("comment_app_id")
    from database.repository import update_application
    await update_application(db, app_id, {"admin_comment": message.text})
    await state.clear()
    await message.answer(t("admin_comment_saved", lang, app_id=app_id))


# ── Send exam result ──────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:result:"), IsOperator)
async def ask_result(call: CallbackQuery, state: FSMContext, lang: Language):
    app_id = int(call.data.split(":")[2])
    await state.update_data(result_app_id=app_id)
    await enter_fsm(state, AdminFSM.waiting_exam_result, f"app:view:{app_id}")
    await call.message.answer(
        t("admin_ask_result", lang),
        reply_markup=cancel_kb(lang, "adm"),
    )
    await call.answer()


@router.message(AdminFSM.waiting_exam_result, IsOperator)
async def save_result(message: Message, state: FSMContext, db: AsyncSession, bot: Bot, lang: Language):
    data = await state.get_data()
    app_id = data.get("result_app_id")
    app = await get_application(db, app_id)
    if not app:
        await message.answer(t("admin_app_not_found", lang))
        await state.clear()
        return

    from database.repository import update_application
    await update_application(db, app_id, {"exam_result": message.text})
    await update_application_status(db, app_id, ApplicationStatus.RESULT_SENT, message.from_user.id)

    user_lang = app.user.language if app.user else Language.RU
    try:
        await bot.send_message(
            app.user_id,
            t("admin_result_sent_user", user_lang, result=message.text),
            parse_mode="HTML"
        )
    except Exception:
        pass

    await state.clear()
    await message.answer(t("admin_result_sent_staff", lang, app_id=app_id))


# ── Assign operator ───────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("app:assign:"), IsAdmin)
async def assign_operator_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    app_id = int(call.data.split(":")[2])
    operators = await get_operators(db)
    if not operators:
        await call.answer(t("admin_no_operators", lang), show_alert=True)
        return

    builder = InlineKeyboardBuilder()
    for op in operators:
        name = op.full_name or op.username or str(op.id)
        builder.button(text=f"👤 {name}", callback_data=f"doassign:{app_id}:{op.id}")
    builder.button(text=t("adm_btn_back", lang), callback_data=f"app:view:{app_id}")
    builder.adjust(1)
    await call.message.edit_text(t("admin_assign_prompt", lang, app_id=app_id), reply_markup=builder.as_markup())
    await call.answer()


@router.callback_query(F.data.startswith("doassign:"), IsAdmin)
async def do_assign_operator(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    parts = call.data.split(":")
    app_id = int(parts[1])
    operator_id = int(parts[2])
    app = await get_application(db, app_id)
    await assign_operator(db, app_id, operator_id)
    operator = await get_user(db, operator_id)
    op_lang = operator.language if operator else Language.UZ
    try:
        from services.notification_service import notify_operator_new_assignment
        name = app.full_name if app else "—"
        await notify_operator_new_assignment(bot, operator_id, app_id, name, op_lang)
    except Exception:
        pass
    await call.answer(t("admin_operator_assigned", lang), show_alert=True)
    await view_application(call, db, lang)


# ── Statistics ────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:stats", IsAdmin)
async def show_stats(call: CallbackQuery, db: AsyncSession, user, lang: Language):
    visibility = await get_setting(db, "stats_visible_to") or "admin"
    if not can_view_stats(call.from_user.id, user.role if user else None, visibility):
        await call.answer(t("admin_stats_denied", lang), show_alert=True)
        return
    total = await get_applications_count(db)
    new = await get_applications_count(db, ApplicationStatus.NEW)
    in_prog = await get_applications_count(db, ApplicationStatus.IN_PROGRESS)
    completed = await get_applications_count(db, ApplicationStatus.COMPLETED)
    rejected = await get_applications_count(db, ApplicationStatus.REJECTED)
    payment_confirmed = await get_applications_count(db, ApplicationStatus.PAYMENT_CONFIRMED)

    text = t(
        "admin_stats_body", lang,
        total=total, new=new, in_prog=in_prog,
        paid=payment_confirmed, completed=completed, rejected=rejected,
    )
    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


# ── Leaderboard ───────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:leaderboard", IsAdmin)
async def show_leaderboard(call: CallbackQuery, db: AsyncSession, user, lang: Language):
    visibility = await get_setting(db, "stats_visible_to") or "admin"
    if not can_view_stats(call.from_user.id, user.role if user else None, visibility):
        await call.answer(t("admin_stats_denied", lang), show_alert=True)
        return
    entries = await get_leaderboard(db, limit=10)
    if not entries:
        await call.answer(t("admin_leaderboard_empty", lang), show_alert=True)
        return

    lines = [t("admin_leaderboard_title", lang)]
    medals = ["🥇", "🥈", "🥉"]
    for i, entry in enumerate(entries):
        medal = medals[i] if i < 3 else f"{i+1}."
        name = entry.operator.full_name or entry.operator.username or str(entry.operator_id)
        lines.append(t(
            "admin_leaderboard_row", lang,
            medal=medal, name=name,
            completed=entry.total_completed, assigned=entry.total_assigned,
        ))

    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    await call.message.edit_text("\n".join(lines), reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


# ── Operators list ────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:operators", IsAdmin)
async def list_operators(call: CallbackQuery, db: AsyncSession, lang: Language):
    staff = await get_all_staff(db)
    if not staff:
        await call.message.edit_text(t("admin_team_empty", lang), reply_markup=admin_main_kb(lang))
        await call.answer()
        return

    lines = [t("admin_team_title", lang)]
    for u in staff:
        status = "🚫" if u.is_blocked else "✅"
        name = u.full_name or u.username or str(u.id)
        lines.append(f"{status} {name} — {u.role.value}")

    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    await call.message.edit_text("\n".join(lines), reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


# ── Finance: payment review ───────────────────────────────────────────────────

@router.callback_query(F.data == "adm:payments", IsFinance)
async def payment_review_list(call: CallbackQuery, db: AsyncSession, lang: Language):
    apps = await get_all_applications(db, status=ApplicationStatus.PAYMENT_REVIEW, limit=15)
    waiting = await get_all_applications(db, status=ApplicationStatus.WAITING_PAYMENT, limit=15)
    apps = [a for a in apps + waiting if a.payment_receipt_file_id][:15]

    if not apps:
        builder = InlineKeyboardBuilder()
        builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
        await call.message.edit_text(t("admin_no_payments", lang), reply_markup=builder.as_markup())
        await call.answer()
        return

    builder = InlineKeyboardBuilder()
    for app in apps:
        builder.button(
            text=f"💳 #{app.id} — {app.full_name[:18]}",
            callback_data=f"fin:view:{app.id}",
        )
    builder.button(text=t("adm_btn_back", lang), callback_data="adm:main")
    builder.adjust(1)
    await call.message.edit_text(
        t("admin_payments_title", lang, count=len(apps)),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("fin:view:"), IsFinance)
async def payment_review_view(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    app_id = int(call.data.split(":")[2])
    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_not_found", lang), show_alert=True)
        return

    amount = _fmt_amount(app.payment_amount)
    if app.payment_receipt_file_id:
        await bot.send_photo(
            call.from_user.id,
            app.payment_receipt_file_id,
            caption=t("admin_payment_caption", lang, app_id=app_id, name=app.full_name, amount=amount),
        )

    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_btn_confirm_pay", lang), callback_data=f"fin:confirm:{app_id}")
    builder.button(text=t("adm_btn_reject_pay", lang), callback_data=f"fin:reject:{app_id}")
    builder.button(text=t("adm_btn_list", lang), callback_data="adm:payments")
    builder.adjust(2, 1)
    await call.message.answer(
        t("admin_payment_details", lang, app_id=app_id, name=app.full_name, phone=app.phone, amount=amount),
        reply_markup=builder.as_markup(),
    )
    await call.answer()


@router.callback_query(F.data.startswith("fin:confirm:"), IsFinance)
async def payment_confirm(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    app_id = int(call.data.split(":")[2])
    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_not_found", lang), show_alert=True)
        return

    from database.repository import update_application
    await update_application(db, app_id, {"payment_confirmed": True})
    await update_application_status(
        db, app_id, ApplicationStatus.PAYMENT_CONFIRMED, call.from_user.id
    )

    user_lang = app.user.language if app.user else Language.RU
    from services.notification_service import notify_user_payment_confirmed
    await notify_user_payment_confirmed(bot, app.user_id, app_id, user_lang)

    await call.answer(t("admin_payment_confirmed", lang), show_alert=True)
    await payment_review_list(call, db, lang)


@router.callback_query(F.data.startswith("fin:reject:"), IsFinance)
async def payment_reject(call: CallbackQuery, db: AsyncSession, bot: Bot, lang: Language):
    app_id = int(call.data.split(":")[2])
    app = await get_application(db, app_id)
    if not app:
        await call.answer(t("admin_not_found", lang), show_alert=True)
        return

    await update_application_status(
        db, app_id, ApplicationStatus.WAITING_PAYMENT, call.from_user.id,
        comment="Payment receipt rejected",
    )
    user_lang = app.user.language if app.user else Language.RU
    try:
        await bot.send_message(
            app.user_id,
            t("admin_payment_reject_user", user_lang, app_id=app_id),
        )
    except Exception:
        pass

    await call.answer(t("admin_payment_rejected", lang), show_alert=True)
    await payment_review_list(call, db, lang)


# ── Broadcast (see handlers/broadcast_menu.py for section entry) ────────────────

def _bc_menu_back(data: dict) -> str:
    scope = data.get("bc_scope", "adm")
    return f"{scope}:bc_menu"


@router.message(AdminFSM.waiting_broadcast_message, CanBroadcast)
async def broadcast_message_received(message: Message, state: FSMContext, lang: Language):
    if not message.text and not message.caption and not (
        message.photo or message.document or message.video or message.audio or message.voice
    ):
        await message.answer(t("admin_broadcast_empty", lang))
        return

    await state.update_data(
        bc_from_chat_id=message.chat.id,
        bc_message_id=message.message_id,
    )
    from services.broadcast_service import build_audience_type_kb

    data = await state.get_data()
    await message.answer(
        t("adm_bc_pick_type", lang),
        reply_markup=build_audience_type_kb("adm:bc", "", _bc_menu_back(data), lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("adm:bc:"), CanBroadcast)
async def adm_broadcast_audience(call: CallbackQuery, state: FSMContext, db: AsyncSession, lang: Language):
    import json
    from services.broadcast_service import build_group_filter_kb
    from handlers.scheduled import adm_show_timing

    parts = call.data.split(":")
    audience_type = parts[2]
    data = await state.get_data()
    if not data.get("bc_from_chat_id") or not data.get("bc_message_id"):
        await call.answer(t("sa_error", lang), show_alert=True)
        return

    back_cb = _bc_menu_back(data)
    if audience_type == "group":
        await state.update_data(bc_audience_type="group", bc_audience_meta=None, bc_filter=None)
        await call.message.edit_text(
            t("sa_bc_pick_group", lang),
            reply_markup=build_group_filter_kb("adm:bcg", "", back_cb, lang),
            parse_mode="HTML",
        )
        await call.answer()
        return

    if audience_type == "specific":
        await enter_fsm(state, AdminFSM.waiting_broadcast_specific_ids, back_cb)
        await call.message.edit_text(
            t("adm_bc_ask_recipients", lang),
            reply_markup=cancel_kb(lang, "adm"),
            parse_mode="HTML",
        )
        await call.answer()
        return

    await state.update_data(bc_audience_type="all", bc_audience_meta={}, bc_filter=None, bc_user_ids=None)
    await adm_show_timing(call, state, lang)


@router.callback_query(F.data.startswith("adm:bcg:"), CanBroadcast)
async def adm_broadcast_group(call: CallbackQuery, state: FSMContext, lang: Language):
    import json
    from handlers.scheduled import adm_show_timing

    filt = ":".join(call.data.split(":")[2:])
    await state.update_data(
        bc_audience_type="group",
        bc_audience_meta={"filter": filt},
        bc_filter=filt,
    )
    await adm_show_timing(call, state, lang)


@router.message(AdminFSM.waiting_broadcast_specific_ids, CanBroadcast)
async def adm_broadcast_specific(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    import json
    from aiogram.types import InlineKeyboardBuilder
    from database.repository import resolve_users_from_tokens
    from handlers.scheduled import adm_show_timing
    from services.broadcast_service import build_timing_kb

    data = await state.get_data()
    if not data.get("bc_from_chat_id") or not data.get("bc_message_id"):
        await message.answer(t("sa_error", lang))
        return

    user_ids = await resolve_users_from_tokens(db, message.text)
    if not user_ids:
        await message.answer(t("sa_bc_no_users", lang))
        return

    await state.update_data(
        bc_audience_type="specific",
        bc_audience_meta={"user_ids": user_ids},
        bc_user_ids=user_ids,
        bc_filter=None,
    )
    await message.answer(
        t("bc_pick_timing", lang),
        reply_markup=build_timing_kb("adm:bct", _bc_menu_back(data), lang),
        parse_mode="HTML",
    )


# ── Back to main ──────────────────────────────────────────────────────────────

@router.callback_query(F.data == "adm:main", IsOperator)
async def back_to_admin_main(call: CallbackQuery, lang: Language, user):
    await call.message.edit_text(
        t("admin_panel_title", lang),
        reply_markup=admin_main_kb(lang, user.role if user else None),
        parse_mode="HTML",
    )
    await call.answer()
