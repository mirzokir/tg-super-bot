"""
scheduled.py — scheduled broadcasts management and shared send/schedule flow helpers.
"""
import json
from datetime import datetime, timezone

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.models import Language
from database.repository import (
    create_news_post,
    delete_scheduled_broadcast,
    get_news_post,
    get_scheduled_broadcast,
    list_scheduled_broadcasts,
    update_scheduled_broadcast,
)
from filters.roles import CanBroadcast, IsSuperAdmin
from locales.texts import TEXTS, t
from services.broadcast_service import (
    build_confirm_kb,
    build_timing_kb,
    count_audience,
    execute_broadcast,
    execute_news_broadcast,
    export_broadcast_csv,
    needs_send_confirmation,
)
from services.scheduled_service import (
    execute_scheduled_item,
    format_schedule_local,
    parse_schedule_datetime,
    schedule_admin_broadcast,
    schedule_news_publication,
    utc_now,
)
from utils.admin_navigation import enter_fsm, cancel_kb
from utils.broadcast_audience import parse_fsm_audience
from utils.states import AdminFSM, SuperAdminFSM

router = Router()


def _status_label(status: str, lang: Language) -> str:
    key = f"sched_status_{status}"
    return t(key, lang) if key in TEXTS else status


def _back_sched_kb(lang: Language, scope: str = "adm"):
    b = InlineKeyboardBuilder()
    cb = f"{scope}:bc_menu"
    b.button(text=t("adm_btn_back", lang), callback_data=cb)
    return b.as_markup()


@router.callback_query(F.data == "adm:scheduled", CanBroadcast)
async def adm_scheduled_list(call: CallbackQuery, db, lang: Language):
    await _scheduled_list(call, db, lang, back_cb="adm:bc_menu", scope="adm")


@router.callback_query(F.data == "sa:scheduled", CanBroadcast)
async def sa_scheduled_list(call: CallbackQuery, db, lang: Language):
    await _scheduled_list(call, db, lang, back_cb="sa:bc_menu", scope="sa")


async def _scheduled_list(call: CallbackQuery, db, lang: Language, back_cb: str, scope: str):
    items = await list_scheduled_broadcasts(db, status="scheduled", limit=30)
    b = InlineKeyboardBuilder()
    for item in items[:20]:
        dt = format_schedule_local(item.scheduled_at) if item.scheduled_at else "—"
        kind = "📰" if item.schedule_type == "news" else "📢"
        b.button(text=f"{kind} #{item.id} — {dt}", callback_data=f"sched:view:{item.id}:{scope}")
    b.button(text=t("adm_btn_back", lang), callback_data=back_cb)
    b.adjust(1)
    await call.message.edit_text(
        t("sched_list_title", lang, count=len(items)),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sched:view:"), CanBroadcast)
async def sched_view(call: CallbackQuery, db, lang: Language):
    parts = call.data.split(":")
    item_id = int(parts[2])
    scope = parts[3] if len(parts) > 3 else "adm"
    item = await get_scheduled_broadcast(db, item_id)
    if not item:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    dt = format_schedule_local(item.scheduled_at) if item.scheduled_at else "—"
    text = t(
        "sched_view", lang,
        id=item.id,
        kind=t("sched_type_news", lang) if item.schedule_type == "news" else t("sched_type_broadcast", lang),
        status=_status_label(item.status, lang),
        datetime=dt,
        audience=item.audience_label or "—",
        broadcast="✅" if item.do_broadcast else "❌",
    )
    b = InlineKeyboardBuilder()
    if item.status == "scheduled":
        b.button(text=t("sched_btn_send_now", lang), callback_data=f"sched:now:{item.id}")
        b.button(text=t("sched_btn_edit_time", lang), callback_data=f"sched:edit_time:{item.id}")
        b.button(text=t("sched_btn_cancel", lang), callback_data=f"sched:cancel:{item.id}")
    if item.broadcast_id:
        b.button(text=t("sched_btn_export", lang), callback_data=f"sched:export:{item.broadcast_id}")
    b.button(text=t("sched_btn_delete", lang), callback_data=f"sched:del:{item.id}")
    b.button(text=t("adm_btn_back", lang), callback_data=f"{scope}:scheduled")
    b.adjust(2, 1, 1)
    await call.message.edit_text(text, reply_markup=b.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("sched:now:"), CanBroadcast)
async def sched_send_now(call: CallbackQuery, db, bot: Bot, lang: Language):
    parts = call.data.split(":")
    item_id = int(parts[2])
    scope = parts[3] if len(parts) > 3 else "adm"
    try:
        await execute_scheduled_item(bot, db, item_id)
        await call.answer(t("sched_sent_ok", lang), show_alert=True)
    except Exception:
        await call.answer(t("sa_error", lang), show_alert=True)
    call.data = f"sched:view:{item_id}:{scope}"
    await sched_view(call, db, lang)


@router.callback_query(F.data.startswith("sched:cancel:"), CanBroadcast)
async def sched_cancel(call: CallbackQuery, db, lang: Language):
    parts = call.data.split(":")
    item_id = int(parts[2])
    scope = parts[3] if len(parts) > 3 else "adm"
    await update_scheduled_broadcast(db, item_id, {"status": "cancelled"})
    await call.answer(t("sched_cancelled", lang), show_alert=True)
    back_cb = f"{scope}:bc_menu"
    await _scheduled_list(call, db, lang, back_cb=back_cb, scope=scope)


@router.callback_query(F.data.startswith("sched:del:"), CanBroadcast)
async def sched_delete(call: CallbackQuery, db, lang: Language):
    parts = call.data.split(":")
    item_id = int(parts[2])
    scope = parts[3] if len(parts) > 3 else "adm"
    await delete_scheduled_broadcast(db, item_id)
    await call.answer(t("sa_removed_ok", lang), show_alert=True)
    back_cb = f"{scope}:bc_menu"
    await _scheduled_list(call, db, lang, back_cb=back_cb, scope=scope)


@router.callback_query(F.data.startswith("sched:edit_time:"), CanBroadcast)
async def sched_edit_time_start(call: CallbackQuery, state: FSMContext, lang: Language):
    item_id = int(call.data.split(":")[2])
    await state.update_data(edit_sched_id=item_id)
    await enter_fsm(state, AdminFSM.waiting_schedule_datetime, "adm:scheduled")
    await call.message.edit_text(
        t("sched_ask_datetime", lang),
        reply_markup=cancel_kb(lang, "adm"),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sched:export:"), CanBroadcast)
async def sched_export_csv(call: CallbackQuery, db, lang: Language):
    bc_id = int(call.data.split(":")[2])
    csv_data = await export_broadcast_csv(db, bc_id)
    if not csv_data:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    doc = BufferedInputFile(csv_data.encode("utf-8-sig"), filename=f"broadcast_{bc_id}.csv")
    await call.message.answer_document(doc, caption=t("sched_export_caption", lang, id=bc_id))
    await call.answer()


@router.message(AdminFSM.waiting_schedule_datetime, CanBroadcast)
async def adm_sched_datetime(message: Message, state: FSMContext, db, lang: Language):
    dt = parse_schedule_datetime(message.text)
    if not dt or dt <= utc_now():
        await message.answer(t("sched_datetime_invalid", lang))
        return
    data = await state.get_data()
    if data.get("edit_sched_id"):
        await update_scheduled_broadcast(db, data["edit_sched_id"], {"scheduled_at": dt})
        await state.clear()
        await message.answer(t("sched_time_updated", lang), reply_markup=_back_sched_kb(lang))
        return
    if data.get("sched_flow") == "adm":
        await _finish_adm_schedule(message, state, db, lang, dt)
        return
    await message.answer(t("sa_error", lang))


async def adm_show_timing(call: CallbackQuery, state: FSMContext, lang: Language):
    data = await state.get_data()
    scope = data.get("bc_scope", "adm")
    back_cb = f"{scope}:bc_menu"
    await call.message.edit_text(
        t("bc_pick_timing", lang),
        reply_markup=build_timing_kb("adm:bct", back_cb, lang),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("adm:bct:"), CanBroadcast)
async def adm_bc_timing(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    action = call.data.split(":")[2]
    data = await state.get_data()
    aud_type, aud_meta = parse_fsm_audience(data)
    if action == "sched":
        await state.update_data(sched_flow="adm")
        data = await state.get_data()
        scope = data.get("bc_scope", "adm")
        await enter_fsm(state, AdminFSM.waiting_schedule_datetime, f"{scope}:bc_menu")
        await call.message.edit_text(
            t("sched_ask_datetime", lang),
            reply_markup=cancel_kb(lang, scope),
            parse_mode="HTML",
        )
        await call.answer()
        return

    total = await count_audience(db, aud_type, aud_meta)
    if needs_send_confirmation(aud_type, total):
        scope = data.get("bc_scope", "adm")
        await state.update_data(bc_confirm_total=total)
        await call.message.edit_text(
            t("bc_confirm_send", lang, total=total),
            reply_markup=build_confirm_kb("adm:bcc", f"{scope}:bc_menu", lang),
            parse_mode="HTML",
        )
        await call.answer()
        return
    await _adm_execute_send(call, state, db, bot, lang)


@router.callback_query(F.data.startswith("adm:bcc:"), CanBroadcast)
async def adm_bc_confirm(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    if call.data.endswith(":no"):
        await call.message.edit_text(t("bc_cancelled", lang))
        await state.clear()
        await call.answer()
        return
    await _adm_execute_send(call, state, db, bot, lang)


async def _adm_execute_send(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    data = await state.get_data()
    from_chat_id = data.get("bc_from_chat_id")
    from_message_id = data.get("bc_message_id")
    aud_type, aud_meta = parse_fsm_audience(data)
    if not from_chat_id or not from_message_id:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    sent, failed, total, bc_id = await execute_broadcast(
        bot, db, call.from_user.id, lang,
        from_chat_id=from_chat_id,
        from_message_id=from_message_id,
        audience_type=aud_type,
        audience_meta=aud_meta,
    )
    await state.clear()
    await call.message.edit_text(
        t("admin_broadcast_done", lang, sent=sent, failed=failed, total=total, bc_id=bc_id),
        parse_mode="HTML",
    )
    await call.answer()


async def _finish_adm_schedule(message: Message, state: FSMContext, db, lang: Language, dt: datetime):
    data = await state.get_data()
    aud_type, aud_meta = parse_fsm_audience(data)
    if aud_type == "group" and not aud_meta.get("filter"):
        await message.answer(t("sa_bc_pick_group", lang))
        return
    sched_id = await schedule_admin_broadcast(
        db,
        sender_id=message.from_user.id,
        scheduled_at=dt,
        from_chat_id=data["bc_from_chat_id"],
        from_message_id=data["bc_message_id"],
        audience_type=aud_type,
        audience_meta=aud_meta,
    )
    await state.clear()
    scope = data.get("bc_scope", "adm")
    await message.answer(
        t("sched_created", lang, id=sched_id, datetime=format_schedule_local(dt)),
        reply_markup=_back_sched_kb(lang, scope),
        parse_mode="HTML",
    )


async def _finish_news_schedule(message: Message, state: FSMContext, db, lang: Language, dt: datetime):
    data = await state.get_data()
    if data.get("pending_scheduled_at"):
        dt = datetime.fromisoformat(data["pending_scheduled_at"])
    post_id = data.get("pending_news_post_id")
    if post_id:
        post = await get_news_post(db, post_id)
    else:
        from services.news_service import dumps_localized
        post = await create_news_post(db, {
            "title_json": dumps_localized(data.get("draft_title", {})),
            "short_desc_json": dumps_localized(data.get("draft_short", {})),
            "body_json": dumps_localized(data.get("draft_body", {})),
            "attachment_type": data.get("draft_attachment_type"),
            "attachment_meta": data.get("draft_attachment_meta"),
            "is_active": False,
            "is_pinned": data.get("draft_is_pinned", False),
            "is_important": data.get("draft_is_important", False),
            "category": data.get("draft_category", "general"),
            "author_id": message.from_user.id,
            "published_at": dt,
        })
    aud_type, aud_meta = parse_fsm_audience(data)
    if data.get("draft_do_broadcast") and aud_type == "group" and not aud_meta.get("filter"):
        from services.broadcast_service import build_audience_type_kb
        await message.answer(
            t("sa_bc_pick_type", lang),
            reply_markup=build_audience_type_kb(
                "sa:news_bca", str(post.id), f"sa:news_view:{post.id}", lang,
            ),
            parse_mode="HTML",
        )
        return
    sched_id = await schedule_news_publication(
        db, post=post, sender_id=message.from_user.id,
        scheduled_at=dt,
        do_broadcast=data.get("draft_do_broadcast", False),
        audience_type=aud_type,
        audience_meta=aud_meta,
    )
    await state.clear()
    await message.answer(
        t("sched_news_created", lang, id=sched_id, post_id=post.id, datetime=format_schedule_local(dt)),
        reply_markup=_back_sched_kb(lang, "sa"),
        parse_mode="HTML",
    )


async def news_show_timing(call: CallbackQuery, state: FSMContext, lang: Language, post_id: int | None = None):
    if post_id:
        await state.update_data(pending_news_post_id=post_id)
    back = f"sa:news_view:{post_id}" if post_id else "sa:news"
    await call.message.edit_text(
        t("bc_pick_timing", lang),
        reply_markup=build_timing_kb("sa:nbt", back, lang),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:nbt:"), IsSuperAdmin)
async def sa_news_bc_timing(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    action = call.data.split(":")[2]
    data = await state.get_data()
    aud_type, aud_meta = parse_fsm_audience(data)
    post_id = data.get("broadcast_post_id") or data.get("pending_news_post_id")

    if action == "sched":
        if data.get("pending_scheduled_at"):
            from datetime import datetime as dt_cls
            sched_dt = dt_cls.fromisoformat(data["pending_scheduled_at"])
            post = await get_news_post(db, post_id)
            if post:
                aud_type, aud_meta = parse_fsm_audience(data)
                if aud_type == "group" and not aud_meta.get("filter"):
                    await call.answer(t("sa_bc_pick_group", lang), show_alert=True)
                    return
                sched_id = await schedule_news_publication(
                    db, post=post, sender_id=call.from_user.id,
                    scheduled_at=sched_dt,
                    do_broadcast=True,
                    audience_type=aud_type,
                    audience_meta=aud_meta,
                )
                await state.clear()
                await call.message.edit_text(
                    t("sched_news_created", lang, id=sched_id, post_id=post.id,
                      datetime=format_schedule_local(sched_dt)),
                    parse_mode="HTML",
                )
                await call.answer()
                return
        await state.update_data(sched_flow="news_bc", pending_news_post_id=post_id)
        await enter_fsm(state, SuperAdminFSM.waiting_schedule_datetime, "sa:news")
        await call.message.edit_text(
            t("sched_ask_datetime", lang),
            reply_markup=cancel_kb(lang, "sa"),
            parse_mode="HTML",
        )
        await call.answer()
        return

    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    total = await count_audience(db, aud_type, aud_meta)
    if needs_send_confirmation(aud_type, total):
        await call.message.edit_text(
            t("bc_confirm_send", lang, total=total),
            reply_markup=build_confirm_kb("sa:nbc", f"sa:news_view:{post_id}", lang),
            parse_mode="HTML",
        )
        await call.answer()
        return
    await _sa_news_execute(call, state, db, bot, lang)


@router.callback_query(F.data.startswith("sa:nbc:"), IsSuperAdmin)
async def sa_news_bc_confirm(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    if call.data.endswith(":no"):
        await call.message.edit_text(t("bc_cancelled", lang))
        await state.clear()
        await call.answer()
        return
    await _sa_news_execute(call, state, db, bot, lang)


async def _sa_news_execute(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    data = await state.get_data()
    post_id = data.get("broadcast_post_id") or data.get("pending_news_post_id")
    aud_type, aud_meta = parse_fsm_audience(data)
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    sent, failed, total, bc_id = await execute_news_broadcast(
        bot, db, post, call.from_user.id,
        audience_type=aud_type,
        audience_meta=aud_meta,
    )
    await state.clear()
    await call.message.edit_text(
        t("sa_bc_done", lang, sent=sent, failed=failed, total=total, bc_id=bc_id),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_schedule_datetime, IsSuperAdmin)
async def sa_sched_datetime(message: Message, state: FSMContext, db, lang: Language):
    dt = parse_schedule_datetime(message.text)
    if not dt or dt <= utc_now():
        await message.answer(t("sched_datetime_invalid", lang))
        return
    data = await state.get_data()
    if data.get("edit_sched_id"):
        await update_scheduled_broadcast(db, data["edit_sched_id"], {"scheduled_at": dt})
        await state.clear()
        await message.answer(t("sched_time_updated", lang))
        return
    if data.get("sched_flow") == "news" and data.get("draft_do_broadcast") and not data.get("pending_news_post_id"):
        from services.news_service import dumps_localized
        from services.broadcast_service import build_audience_type_kb

        post = await create_news_post(db, {
            "title_json": dumps_localized(data.get("draft_title", {})),
            "short_desc_json": dumps_localized(data.get("draft_short", {})),
            "body_json": dumps_localized(data.get("draft_body", {})),
            "attachment_type": data.get("draft_attachment_type"),
            "attachment_meta": data.get("draft_attachment_meta"),
            "is_active": False,
            "is_pinned": data.get("draft_is_pinned", False),
            "is_important": data.get("draft_is_important", False),
            "category": data.get("draft_category", "general"),
            "author_id": message.from_user.id,
            "published_at": dt,
        })
        await state.update_data(
            pending_scheduled_at=dt.isoformat(),
            pending_news_post_id=post.id,
            broadcast_post_id=post.id,
        )
        await state.set_state(None)
        await message.answer(
            t("sa_bc_pick_type", lang),
            reply_markup=build_audience_type_kb("sa:news_bca", str(post.id), f"sa:news_view:{post.id}", lang),
            parse_mode="HTML",
        )
        return
    if data.get("sched_flow") == "news_bc":
        post = await get_news_post(db, data.get("pending_news_post_id"))
        if not post:
            await message.answer(t("sa_error", lang))
            return
        aud_type, aud_meta = parse_fsm_audience(data)
        if aud_type == "group" and not aud_meta.get("filter"):
            await message.answer(t("sa_bc_pick_group", lang))
            return
        sched_id = await schedule_news_publication(
            db, post=post, sender_id=message.from_user.id,
            scheduled_at=dt,
            do_broadcast=True,
            audience_type=aud_type,
            audience_meta=aud_meta,
        )
        await state.clear()
        await message.answer(
            t("sched_news_created", lang, id=sched_id, post_id=post.id,
              datetime=format_schedule_local(dt)),
            reply_markup=_back_sched_kb(lang, "sa"),
            parse_mode="HTML",
        )
        return
    if data.get("sched_flow") == "news":
        if (
            data.get("draft_do_broadcast")
            and data.get("pending_news_post_id")
            and not data.get("bc_audience_type")
        ):
            post = await get_news_post(db, data["pending_news_post_id"])
            if post:
                from services.broadcast_service import build_audience_type_kb
                await message.answer(
                    t("sa_bc_pick_type", lang),
                    reply_markup=build_audience_type_kb(
                        "sa:news_bca", str(post.id), f"sa:news_view:{post.id}", lang,
                    ),
                    parse_mode="HTML",
                )
                return
        await _finish_news_schedule(message, state, db, lang, dt)
        return
    await message.answer(t("sa_error", lang))
