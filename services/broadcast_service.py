"""
broadcast_service.py — send broadcasts, persist history, archive to group topic.
"""
import asyncio
import csv
import io
import json
from datetime import datetime, timezone

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import Language, NewsPost, User
from database.repository import (
    create_broadcast,
    create_broadcast_recipients,
    get_broadcast_recipients,
    get_user,
    resolve_broadcast_audience,
    update_broadcast,
    update_broadcast_recipient,
)
from services.group_notify import _is_thread_not_found, _thread_kwargs
from services.news_service import format_news_message, news_field

BATCH_SIZE = 25
BATCH_DELAY_SEC = 1.0
CONFIRM_MIN_RECIPIENTS = 1  # confirm for any non-empty audience when type=all


async def count_audience(db: AsyncSession, audience_type: str, audience_meta: dict | None = None) -> int:
    audience = await resolve_broadcast_audience(db, audience_type, audience_meta)
    return len(audience)


def needs_send_confirmation(audience_type: str, total: int) -> bool:
    return audience_type == "all" or total >= 50


async def _send_with_retry(bot: Bot, send_coro_factory, max_retries: int = 2):
    """Retry on Telegram rate limit."""
    for attempt in range(max_retries + 1):
        try:
            return await send_coro_factory()
        except TelegramRetryAfter as e:
            if attempt >= max_retries:
                raise
            await asyncio.sleep(e.retry_after + 0.5)
    return None


def _message_content_type(message: Message) -> str:
    if message.photo:
        return "photo"
    if message.document:
        return "document"
    if message.video:
        return "video"
    if message.audio:
        return "audio"
    if message.voice:
        return "voice"
    if message.animation:
        return "animation"
    return "text"


def _attachment_meta(message: Message) -> str | None:
    meta = {}
    if message.photo:
        meta["photo_file_id"] = message.photo[-1].file_id
    if message.document:
        meta["document_file_id"] = message.document.file_id
        meta["document_name"] = message.document.file_name
    if message.video:
        meta["video_file_id"] = message.video.file_id
    if message.caption:
        meta["caption"] = message.caption
    return json.dumps(meta, ensure_ascii=False) if meta else None


AUDIENCE_LABELS = {
    "all": {
        Language.UZ: "Barcha foydalanuvchilar",
        Language.RU: "Всем пользователям",
        Language.EN: "All users",
    },
    "group": {
        Language.UZ: "Tanlangan guruh",
        Language.RU: "Выбранной группе",
        Language.EN: "Selected group",
    },
    "specific": {
        Language.UZ: "Aniq foydalanuvchilar",
        Language.RU: "Конкретным пользователям",
        Language.EN: "Specific users",
    },
}

GROUP_FILTER_LABELS = {
    "lang:uz": "🇺🇿 O'zbek tili",
    "lang:ru": "🇷🇺 Русский язык",
    "lang:en": "🇬🇧 English",
    "no_app": "❌ Ro'yxatdan o'tmagan / Без заявки",
    "registered": "✅ Ro'yxatdan o'tgan / С заявкой",
    "active_app": "👥 Faol abituriyentlar / Активные",
    "status:new": "🆕 Yangi arizalar / Новые заявки",
    "status:waiting_payment": "💳 To'lov kutilmoqda / Ожидают оплату",
    "status:payment_review": "🔍 To'lov tekshiruvi / Проверка оплаты",
    "status:payment_confirmed": "✅ To'lov tasdiqlangan / Оплата подтверждена",
    "status:exam_scheduled": "📅 Imtihonga yozilgan / Записаны на экзамен",
    "status:correction_needed": "✏️ Tuzatish kerak / Нужна коррекция",
    "status:docs_review": "📄 Hujjatlar tekshiruvi / Проверка документов",
    "payment_unconfirmed": "💸 To'lov qilinmagan / Без оплаты",
    "has_exam": "📅 Imtihon sanasi bor / С датой экзамена",
}


def build_audience_type_kb(prefix: str, suffix: str, back_cb: str, lang: Language):
    """Build inline keyboard for audience type selection."""
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from locales.texts import t

    def _cb(kind: str) -> str:
        # With suffix (e.g. news post id): sa:news_bca:123:all
        return f"{prefix}:{suffix}:{kind}" if suffix else f"{prefix}:{kind}"

    b = InlineKeyboardBuilder()
    b.button(text=t("sa_bc_all", lang), callback_data=_cb("all"))
    b.button(text=t("sa_bc_group", lang), callback_data=_cb("group"))
    b.button(text=t("sa_bc_specific", lang), callback_data=_cb("specific"))
    b.button(text=t("adm_btn_back", lang), callback_data=back_cb)
    b.adjust(1)
    return b.as_markup()


def build_group_filter_kb(prefix: str, suffix: str, back_cb: str, lang: Language):
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from locales.texts import t

    b = InlineKeyboardBuilder()
    for key, label in GROUP_FILTER_LABELS.items():
        cb = f"{prefix}:{key}:{suffix}" if suffix else f"{prefix}:{key}"
        b.button(text=label[:42], callback_data=cb)
    b.button(text=t("adm_btn_back", lang), callback_data=back_cb)
    b.adjust(1)
    return b.as_markup()


def audience_type_label(audience_type: str, lang: Language = Language.RU) -> str:
    return AUDIENCE_LABELS.get(audience_type, {}).get(lang, audience_type)


def build_audience_label(
    audience_type: str,
    audience_meta: dict | None,
    count: int,
) -> str:
    base = audience_type_label(audience_type, Language.RU)
    meta = audience_meta or {}
    if audience_type == "group":
        filt = meta.get("filter", "")
        detail = GROUP_FILTER_LABELS.get(filt, filt)
        return f"{base}: {detail} ({count})"
    if audience_type == "specific":
        return f"{base} ({count})"
    return f"{base} ({count})"


def _user_display(user: User) -> str:
    name = user.full_name or " ".join(
        p for p in (user.telegram_first_name, user.telegram_last_name) if p
    ).strip()
    uname = f"@{user.username}" if user.username else "—"
    return f"<code>{user.id}</code> — {uname} — {name or '—'}"


def _delivery_error(exc: Exception) -> str:
    if isinstance(exc, TelegramForbiddenError):
        return "пользователь заблокировал бота / bot bloklangan"
    if isinstance(exc, TelegramBadRequest):
        return str(exc.message)[:120] if exc.message else "ошибка Telegram API"
    return str(exc)[:120]


async def _send_to_user(
    bot: Bot,
    user: User,
    *,
    source_message: Message | None = None,
    from_chat_id: int | None = None,
    from_message_id: int | None = None,
    news_post: NewsPost | None = None,
    user_lang: Language | None = None,
    with_ack_button: bool = False,
    broadcast_id: int | None = None,
) -> tuple[bool, int | None, str | None]:
    lang = user_lang or user.language or Language.RU
    try:
        if news_post:
            text = format_news_message(news_post, lang)
            reply_markup = None
            if with_ack_button and broadcast_id:
                labels = {
                    Language.UZ: "✅ Tanishdim",
                    Language.RU: "✅ Ознакомился",
                    Language.EN: "✅ Acknowledged",
                }
                reply_markup = InlineKeyboardMarkup(inline_keyboard=[[
                    InlineKeyboardButton(
                        text=labels.get(lang, labels[Language.RU]),
                        callback_data=f"bcack:{broadcast_id}",
                    )
                ]])
            msg = await bot.send_message(
                user.id, text, parse_mode="HTML", reply_markup=reply_markup,
            )
            meta = {}
            if news_post.attachment_meta:
                try:
                    meta = json.loads(news_post.attachment_meta)
                except json.JSONDecodeError:
                    pass
            if news_post.attachment_type == "photo" and meta.get("file_id"):
                await bot.send_photo(user.id, meta["file_id"])
            elif news_post.attachment_type == "document" and meta.get("file_id"):
                await bot.send_document(user.id, meta["file_id"])
            return True, msg.message_id, None

        chat_id = from_chat_id or (source_message.chat.id if source_message else None)
        msg_id = from_message_id or (source_message.message_id if source_message else None)
        if chat_id and msg_id:
            copied = await bot.copy_message(
                chat_id=user.id,
                from_chat_id=chat_id,
                message_id=msg_id,
            )
            return True, copied.message_id, None

        return False, None, "no content"
    except Exception as e:
        return False, None, _delivery_error(e)


async def execute_broadcast(
    bot: Bot,
    db: AsyncSession,
    sender_id: int,
    lang,
    source_message: Message | None = None,
    from_chat_id: int | None = None,
    from_message_id: int | None = None,
    audience_type: str = "all",
    audience_meta: dict | None = None,
    news_post_id: int | None = None,
) -> tuple[int, int, int, int]:
    """
    Send copy of source_message to target audience.
    Returns (sent, failed, total, broadcast_id).
    """
    audience = await resolve_broadcast_audience(db, audience_type, audience_meta)
    total = len(audience)
    audience_label = build_audience_label(audience_type, audience_meta, total)
    if source_message:
        content_type = _message_content_type(source_message)
        text_body = source_message.text or source_message.caption or ""
        attach_meta = _attachment_meta(source_message)
        chat_id = source_message.chat.id
        msg_id = source_message.message_id
    else:
        content_type = "text"
        text_body = ""
        attach_meta = None
        chat_id = from_chat_id
        msg_id = from_message_id

    broadcast = await create_broadcast(db, {
        "sender_id": sender_id,
        "news_post_id": news_post_id,
        "audience_type": audience_type,
        "audience_label": audience_label,
        "audience_meta": json.dumps(audience_meta or {}, ensure_ascii=False),
        "content_type": content_type,
        "message_text": text_body,
        "attachment_meta": attach_meta,
        "total_recipients": total,
        "sent_count": 0,
        "failed_count": 0,
    })

    recipient_rows = []
    for user, app in audience:
        recipient_rows.append({
            "user_id": user.id,
            "telegram_username": user.username,
            "telegram_first_name": user.telegram_first_name,
            "telegram_last_name": user.telegram_last_name,
            "phone": app.phone if app else None,
            "application_status": app.status.value if app and app.status else None,
            "user_language": user.language.value if user.language else None,
            "delivery_status": "pending",
        })
    if recipient_rows:
        await create_broadcast_recipients(db, broadcast.id, recipient_rows)

    sent = 0
    failed = 0
    recipients = await get_broadcast_recipients(db, broadcast.id)

    for idx, rec in enumerate(recipients):
        if idx > 0 and idx % BATCH_SIZE == 0:
            await asyncio.sleep(BATCH_DELAY_SEC)
        user = await get_user(db, rec.user_id)
        if not user:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "failed",
                "error_reason": "user not found",
            })
            failed += 1
            continue

        async def _do(u=user):
            return await _send_to_user(
                bot, u,
                source_message=source_message,
                from_chat_id=chat_id,
                from_message_id=msg_id,
            )

        try:
            ok, sent_msg_id, err = await _send_with_retry(bot, _do)
        except Exception as e:
            ok, sent_msg_id, err = False, None, _delivery_error(e)

        if ok:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "sent",
                "message_id": sent_msg_id,
            })
            sent += 1
        else:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "failed",
                "error_reason": err,
            })
            failed += 1

    await update_broadcast(db, broadcast.id, {"sent_count": sent, "failed_count": failed})
    group_msg_id = await archive_broadcast_to_group(
        bot, db, broadcast.id,
        source_message=source_message,
        from_chat_id=chat_id,
        from_message_id=msg_id,
        sender_id=sender_id,
    )
    if group_msg_id:
        await update_broadcast(db, broadcast.id, {
            "group_message_id": group_msg_id,
            "group_chat_id": settings.GROUP_CHAT_ID,
        })

    return sent, failed, total, broadcast.id


async def execute_news_broadcast(
    bot: Bot,
    db: AsyncSession,
    news_post: NewsPost,
    sender_id: int,
    audience_type: str = "all",
    audience_meta: dict | None = None,
    with_ack_button: bool = True,
) -> tuple[int, int, int, int]:
    """Send news post as broadcast with per-user language."""
    audience = await resolve_broadcast_audience(db, audience_type, audience_meta)
    total = len(audience)
    audience_label = build_audience_label(audience_type, audience_meta, total)
    text_body = news_field(news_post, "body", Language.RU)

    broadcast = await create_broadcast(db, {
        "sender_id": sender_id,
        "news_post_id": news_post.id,
        "audience_type": audience_type,
        "audience_label": audience_label,
        "audience_meta": json.dumps(audience_meta or {}, ensure_ascii=False),
        "content_type": news_post.attachment_type or "text",
        "message_text": text_body,
        "attachment_meta": news_post.attachment_meta,
        "total_recipients": total,
        "sent_count": 0,
        "failed_count": 0,
    })

    recipient_rows = []
    for user, app in audience:
        recipient_rows.append({
            "user_id": user.id,
            "telegram_username": user.username,
            "telegram_first_name": user.telegram_first_name,
            "telegram_last_name": user.telegram_last_name,
            "phone": app.phone if app else None,
            "application_status": app.status.value if app and app.status else None,
            "user_language": user.language.value if user.language else None,
            "delivery_status": "pending",
        })
    if recipient_rows:
        await create_broadcast_recipients(db, broadcast.id, recipient_rows)

    sent = 0
    failed = 0
    recipients = await get_broadcast_recipients(db, broadcast.id)

    for idx, rec in enumerate(recipients):
        if idx > 0 and idx % BATCH_SIZE == 0:
            await asyncio.sleep(BATCH_DELAY_SEC)
        user = await get_user(db, rec.user_id)
        if not user:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "failed",
                "error_reason": "user not found",
            })
            failed += 1
            continue

        async def _do(u=user):
            return await _send_to_user(
                bot, u,
                news_post=news_post,
                user_lang=u.language,
                with_ack_button=with_ack_button,
                broadcast_id=broadcast.id,
            )

        try:
            ok, sent_msg_id, err = await _send_with_retry(bot, _do)
        except Exception as e:
            ok, sent_msg_id, err = False, None, _delivery_error(e)

        if ok:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "sent",
                "message_id": sent_msg_id,
            })
            sent += 1
        else:
            await update_broadcast_recipient(db, rec.id, {
                "delivery_status": "failed",
                "error_reason": err,
            })
            failed += 1

    await update_broadcast(db, broadcast.id, {"sent_count": sent, "failed_count": failed})
    group_msg_id = await archive_broadcast_to_group(
        bot, db, broadcast.id, news_post=news_post, sender_id=sender_id,
    )
    if group_msg_id:
        await update_broadcast(db, broadcast.id, {
            "group_message_id": group_msg_id,
            "group_chat_id": settings.GROUP_CHAT_ID,
        })

    return sent, failed, total, broadcast.id


def _format_recipient_lists(recipients, max_each: int = 30) -> tuple[str, str]:
    sent_lines = []
    fail_lines = []
    for r in recipients:
        uname = f"@{r.telegram_username}" if r.telegram_username else "без username"
        name = " ".join(p for p in (r.telegram_first_name, r.telegram_last_name) if p).strip() or "—"
        line = f"• <code>{r.user_id}</code> — {uname} — {name}"
        if r.delivery_status == "sent":
            if len(sent_lines) < max_each:
                sent_lines.append(line)
        else:
            reason = r.error_reason or "—"
            if len(fail_lines) < max_each:
                fail_lines.append(f"{line}\n  ↳ {reason}")
    return "\n".join(sent_lines) or "—", "\n".join(fail_lines) or "—"


async def archive_broadcast_to_group(
    bot: Bot,
    db: AsyncSession,
    broadcast_id: int,
    *,
    source_message: Message | None = None,
    from_chat_id: int | None = None,
    from_message_id: int | None = None,
    news_post: NewsPost | None = None,
    sender_id: int,
) -> int | None:
    """Post broadcast metadata + delivery report to broadcasts forum topic."""
    if not settings.GROUP_CHAT_ID:
        return None

    from database.models import Broadcast
    broadcast = await db.get(Broadcast, broadcast_id)
    if not broadcast:
        return None

    sender = await get_user(db, sender_id)
    if sender:
        sender_name = sender.full_name or (
            f"@{sender.username}" if sender.username else str(sender.id)
        )
    else:
        sender_name = str(sender_id)

    now = datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    recipients = await get_broadcast_recipients(db, broadcast_id)
    ack_count = sum(1 for r in recipients if r.acknowledged_at)

    if news_post:
        text_preview = format_news_message(news_post, Language.RU)
        content_type = news_post.attachment_type or "text"
        header_title = "📰 Новость / Yangilik"
    else:
        text_preview = broadcast.message_text or "—"
        content_type = broadcast.content_type or "text"
        header_title = "📢 Broadcast-рассылка"
        if source_message:
            text_preview = source_message.text or source_message.caption or text_preview
            content_type = _message_content_type(source_message)

    if len(text_preview) > 600:
        text_preview = text_preview[:600] + "…"

    sent_list, fail_list = _format_recipient_lists(recipients)
    type_label = audience_type_label(broadcast.audience_type, Language.RU)

    meta = (
        f"{header_title} <b>#{broadcast_id}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <b>Дата / Sana:</b> {now}\n"
        f"👤 <b>Отправил / Yubordi:</b> {sender_name} (<code>{sender_id}</code>)\n"
        f"🎯 <b>Тип рассылки:</b> {type_label}\n"
        f"📋 <b>Аудитория:</b> {broadcast.audience_label}\n"
        f"📊 <b>Итого:</b> 👥 {broadcast.total_recipients} | "
        f"✅ {broadcast.sent_count} | ❌ {broadcast.failed_count}"
    )
    if ack_count:
        meta += f" | 👁 {ack_count} ознакомились"
    meta += (
        f"\n📎 <b>Тип контента:</b> {content_type}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📝 <b>Текст:</b>\n{text_preview}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"✅ <b>Получили ({broadcast.sent_count}):</b>\n{sent_list}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"❌ <b>Не получили ({broadcast.failed_count}):</b>\n{fail_list}"
    )

    chat_id = settings.GROUP_CHAT_ID
    topic_id = settings.BROADCASTS_TOPIC_ID or None
    kwargs = _thread_kwargs(topic_id)

    try:
        header = await bot.send_message(
            chat_id=chat_id, text=meta, parse_mode="HTML", **kwargs,
        )
        copy_chat = from_chat_id or (source_message.chat.id if source_message else None)
        copy_msg = from_message_id or (source_message.message_id if source_message else None)
        if copy_chat and copy_msg:
            await bot.copy_message(
                chat_id=chat_id,
                from_chat_id=copy_chat,
                message_id=copy_msg,
                **kwargs,
            )
        return header.message_id
    except TelegramBadRequest as e:
        if topic_id and _is_thread_not_found(e):
            logger.warning(
                f"BROADCASTS_TOPIC_ID={topic_id} not found, using main chat."
            )
            try:
                header = await bot.send_message(
                    chat_id=chat_id, text=meta, parse_mode="HTML",
                )
                copy_chat = from_chat_id or (source_message.chat.id if source_message else None)
                copy_msg = from_message_id or (source_message.message_id if source_message else None)
                if copy_chat and copy_msg:
                    await bot.copy_message(
                        chat_id=chat_id,
                        from_chat_id=copy_chat,
                        message_id=copy_msg,
                    )
                return header.message_id
            except Exception as e2:
                logger.error(f"Broadcast archive fallback failed: {e2}")
                return None
        logger.error(f"Broadcast archive failed: {e}")
        return None
    except Exception as e:
        logger.error(f"Broadcast archive failed: {e}")
        return None


async def archive_news_publication(
    bot: Bot,
    db: AsyncSession,
    news_post: NewsPost,
    author_id: int,
) -> int | None:
    """Post newly published news to the broadcasts/news forum topic (no delivery report)."""
    if not settings.GROUP_CHAT_ID:
        return None

    author = await get_user(db, author_id)
    author_name = str(author_id)
    if author:
        author_name = author.full_name or (
            f"@{author.username}" if author.username else str(author.id)
        )

    now = datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M UTC")
    text_preview = format_news_message(news_post, Language.RU)
    if len(text_preview) > 800:
        text_preview = text_preview[:800] + "…"

    meta = (
        f"📰 <b>Опубликована новость / Yangilik #{news_post.id}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <b>Дата:</b> {now}\n"
        f"👤 <b>Автор:</b> {author_name} (<code>{author_id}</code>)\n"
        f"📌 <b>Закреплена:</b> {'да' if news_post.is_pinned else 'нет'}\n"
        f"📢 <b>Рассылка:</b> нет (только в разделе «Новости»)\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{text_preview}"
    )

    chat_id = settings.GROUP_CHAT_ID
    topic_id = settings.BROADCASTS_TOPIC_ID or None
    kwargs = _thread_kwargs(topic_id)

    try:
        msg = await bot.send_message(
            chat_id=chat_id, text=meta, parse_mode="HTML", **kwargs,
        )
        meta_json = {}
        if news_post.attachment_meta:
            try:
                meta_json = json.loads(news_post.attachment_meta)
            except json.JSONDecodeError:
                pass
        if news_post.attachment_type == "photo" and meta_json.get("file_id"):
            await bot.send_photo(chat_id, meta_json["file_id"], **kwargs)
        elif news_post.attachment_type == "document" and meta_json.get("file_id"):
            await bot.send_document(chat_id, meta_json["file_id"], **kwargs)
        return msg.message_id
    except Exception as e:
        logger.error(f"News archive failed: {e}")
        return None


def build_timing_kb(prefix: str, back_cb: str, lang: Language):
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from locales.texts import t

    b = InlineKeyboardBuilder()
    b.button(text=t("bc_btn_send_now", lang), callback_data=f"{prefix}:now")
    b.button(text=t("bc_btn_schedule", lang), callback_data=f"{prefix}:sched")
    b.button(text=t("adm_btn_back", lang), callback_data=back_cb)
    b.adjust(1)
    return b.as_markup()


def build_confirm_kb(prefix: str, back_cb: str, lang: Language):
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    from locales.texts import t

    b = InlineKeyboardBuilder()
    b.button(text=t("bc_btn_confirm_yes", lang), callback_data=f"{prefix}:yes")
    b.button(text=t("bc_btn_confirm_no", lang), callback_data=f"{prefix}:no")
    b.adjust(2)
    return b.as_markup()


async def export_broadcast_csv(db: AsyncSession, broadcast_id: int) -> str:
    """Return CSV string for broadcast delivery report."""
    from database.models import Broadcast

    broadcast = await db.get(Broadcast, broadcast_id)
    if not broadcast:
        return ""
    recipients = await get_broadcast_recipients(db, broadcast_id)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "user_id", "username", "first_name", "last_name", "phone",
        "application_status", "language", "delivery_status", "error", "acknowledged",
    ])
    for r in recipients:
        w.writerow([
            r.user_id,
            r.telegram_username or "",
            r.telegram_first_name or "",
            r.telegram_last_name or "",
            r.phone or "",
            r.application_status or "",
            r.user_language or "",
            r.delivery_status,
            r.error_reason or "",
            "yes" if r.acknowledged_at else "no",
        ])
    return buf.getvalue()
