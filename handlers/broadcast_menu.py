"""
broadcast_menu.py — Broadcast / Рассылка section (Admin & Super Admin).
"""
from datetime import timezone

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.models import Language
from database.repository import get_broadcast, list_broadcasts
from filters.roles import CanBroadcast
from keyboards.keyboards import broadcast_section_kb
from locales.texts import t
from services.broadcast_service import export_broadcast_csv
from utils.admin_navigation import cancel_kb, enter_fsm
from utils.states import AdminFSM

router = Router()


def _scope_from_callback(data: str) -> str:
    return "adm" if data.startswith("adm:") else "sa"


def _menu_cb(scope: str) -> str:
    return f"{scope}:bc_menu"


@router.callback_query(F.data.in_({"adm:bc_menu", "sa:bc_menu"}), CanBroadcast)
async def broadcast_menu(call: CallbackQuery, lang: Language):
    scope = _scope_from_callback(call.data)
    await call.message.edit_text(
        t("bc_menu_title", lang),
        reply_markup=broadcast_section_kb(lang, scope),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.in_({"adm:bc_create", "sa:bc_create", "adm:broadcast"}), CanBroadcast)
async def broadcast_create_start(call: CallbackQuery, state: FSMContext, lang: Language):
    """Start standalone broadcast flow (text / photo / document)."""
    if call.data == "adm:broadcast":
        scope = "adm"
    else:
        scope = _scope_from_callback(call.data)
    await state.update_data(
        bc_from_chat_id=None,
        bc_message_id=None,
        bc_audience_type=None,
        bc_audience_meta=None,
        bc_filter=None,
        bc_user_ids=None,
        sched_flow=None,
        bc_confirm_total=None,
        bc_scope=scope,
    )
    cancel_target = "adm:main" if scope == "adm" else "sa:back"
    await enter_fsm(state, AdminFSM.waiting_broadcast_message, cancel_target)
    await call.message.answer(
        t("admin_ask_broadcast", lang),
        reply_markup=cancel_kb(lang, scope),
    )
    await call.answer()


@router.callback_query(F.data.in_({"adm:bc_history", "sa:bc_history"}), CanBroadcast)
async def broadcast_history(call: CallbackQuery, db, lang: Language):
    scope = _scope_from_callback(call.data)
    items = await list_broadcasts(db, limit=25, standalone_only=True)
    if not items:
        await call.message.edit_text(
            t("bc_history_empty", lang),
            reply_markup=broadcast_section_kb(lang, scope),
            parse_mode="HTML",
        )
        await call.answer()
        return

    b = InlineKeyboardBuilder()
    for row in items[:20]:
        kind = "📢"
        label = f"{kind} #{row.id} — ✅{row.sent_count}/👥{row.total_recipients}"
        b.button(text=label[:60], callback_data=f"bc:view:{row.id}:{scope}")
    b.button(text=t("adm_btn_back", lang), callback_data=_menu_cb(scope))
    b.adjust(1)
    await call.message.edit_text(
        t("bc_history_title", lang, count=len(items)),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.in_({"adm:bc_reports", "sa:bc_reports"}), CanBroadcast)
async def broadcast_reports(call: CallbackQuery, db, lang: Language):
    scope = _scope_from_callback(call.data)
    all_rows = await list_broadcasts(db, limit=50, standalone_only=True)
    items = [r for r in all_rows if (r.sent_count or 0) + (r.failed_count or 0) > 0]
    if not items:
        await call.message.edit_text(
            t("bc_reports_empty", lang),
            reply_markup=broadcast_section_kb(lang, scope),
            parse_mode="HTML",
        )
        await call.answer()
        return

    b = InlineKeyboardBuilder()
    for row in items[:20]:
        label = f"📊 #{row.id} — ✅{row.sent_count} ❌{row.failed_count}"
        b.button(text=label[:60], callback_data=f"bc:view:{row.id}:{scope}")
    b.button(text=t("adm_btn_back", lang), callback_data=_menu_cb(scope))
    b.adjust(1)
    await call.message.edit_text(
        t("bc_reports_title", lang, count=len(items)),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("bc:view:"), CanBroadcast)
async def broadcast_view(call: CallbackQuery, db, lang: Language):
    parts = call.data.split(":")
    bc_id = int(parts[2])
    scope = parts[3] if len(parts) > 3 else "adm"
    row = await get_broadcast(db, bc_id)
    if not row:
        await call.answer(t("admin_not_found", lang), show_alert=True)
        return

    dt = row.created_at
    if dt and dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    dt_str = dt.astimezone(timezone.utc).strftime("%d.%m.%Y %H:%M UTC") if dt else "—"
    news_line = (
        t("bc_news_linked", lang, post_id=row.news_post_id)
        if row.news_post_id
        else ""
    )

    b = InlineKeyboardBuilder()
    b.button(text=t("bc_btn_export_csv", lang), callback_data=f"bc:export:{bc_id}")
    b.button(text=t("adm_btn_back", lang), callback_data=_menu_cb(scope))
    b.adjust(1)

    await call.message.edit_text(
        t(
            "bc_view_detail",
            lang,
            id=row.id,
            datetime=dt_str,
            sender_id=row.sender_id,
            audience_label=row.audience_label or "—",
            content_type=row.content_type or "text",
            total=row.total_recipients or 0,
            sent=row.sent_count or 0,
            failed=row.failed_count or 0,
            news_line=news_line,
        ),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("bc:export:"), CanBroadcast)
async def broadcast_export(call: CallbackQuery, db, lang: Language):
    bc_id = int(call.data.split(":")[2])
    csv_data = await export_broadcast_csv(db, bc_id)
    if not csv_data:
        await call.answer(t("admin_not_found", lang), show_alert=True)
        return
    doc = BufferedInputFile(
        csv_data.encode("utf-8-sig"),
        filename=f"broadcast_{bc_id}.csv",
    )
    await call.message.answer_document(
        doc,
        caption=t("sched_export_caption", lang, id=bc_id),
    )
    await call.answer()
