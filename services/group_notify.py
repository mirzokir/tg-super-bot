"""
group_notify.py — sends application cards to the admission team's Telegram group.

Requirements:
- Bot must be admin in the group.
- GROUP_CHAT_ID in .env (required).
- NEW_APPS_TOPIC_ID optional: forum topic message_thread_id; 0 = main chat.
  If the topic id is wrong, the bot falls back to the main chat automatically.
- Application card shows all fields + attached documents.
- Card message_id is stored in Application.group_message_id for later editing.
"""
import json
from typing import Optional

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import Application, Language
from database.repository import get_user, update_application
from locales.texts import get_status_text
from utils.telegram_profile import telegram_profile_block_html


def _build_card(app: Application, operator_name: str | None = None, user=None) -> str:
    """Build the full application card text for the group topic."""
    cert_info = "—"
    if app.cert_type and app.cert_type != "none":
        cert_info = app.cert_type
        if app.cert_level:
            cert_info += f" {app.cert_level}"
        if app.cert_name:
            cert_info += f" ({app.cert_name})"
        if app.cert_result:
            cert_info += f" — {app.cert_result}"
        if app.cert_id_number:
            cert_info += f" [ID: {app.cert_id_number}]"

    passport_info = app.passport_number or "—"
    if app.passport_file_ids:
        try:
            ids = json.loads(app.passport_file_ids)
            passport_info = f"📷 {len(ids)} фото"
        except Exception:
            passport_info = "📷 фото"

    payment_info = "—"
    if app.payment_method:
        amount = f"{int(app.payment_amount):,}".replace(",", " ") if app.payment_amount else "?"
        payment_info = f"{app.payment_method.upper()} — {amount} so'm"
        if app.payment_receipt_file_id:
            payment_info += " 📎"

    operator_line = operator_name or "Tayinlanmagan / Не назначен"
    status_text = get_status_text(
        app.status.value if app.status else "new",
        Language.RU,
    )

    created = app.created_at.strftime("%d.%m.%Y %H:%M") if app.created_at else "—"

    return (
        f"📋 <b>Yangi ariza — Новая заявка #{app.id}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Ism / Имя:</b> {app.full_name}\n"
        f"📱 <b>Telefon / Телефон:</b> {app.phone}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"{telegram_profile_block_html(user)}"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🎂 <b>Yosh / Возраст:</b> {app.age}\n"
        f"🎓 <b>Ta'lim / Образование:</b> {app.education}\n"
        f"🎯 <b>Yo'nalish / Направление:</b> {app.direction}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"🪪 <b>Pasport / Паспорт:</b> {passport_info}\n"
        f"📜 <b>Sertifikat / Сертификат:</b> {cert_info}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📅 <b>Imtihon / Экзамен:</b> {app.exam_date or '—'}\n"
        f"🕐 <b>Bog'lanish vaqti / Время связи:</b> {app.contact_time or '—'}\n"
        f"📧 <b>Email:</b> {app.email or '—'}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"💳 <b>To'lov / Оплата:</b> {payment_info}\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"📌 <b>Holat / Статус:</b> {status_text}\n"
        f"👨‍💼 <b>Operator:</b> {operator_line}\n"
        f"🕒 <b>Sana / Дата:</b> {created}\n"
    )


def _thread_kwargs(topic_id: Optional[int]) -> dict:
    if topic_id:
        return {"message_thread_id": topic_id}
    return {}


def _is_thread_not_found(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "thread not found" in msg or "message thread not found" in msg


def _card_actions_kb(app_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✏️ Статус",      callback_data=f"app:status:{app_id}")
    builder.button(text="👤 Оператор",    callback_data=f"app:assign:{app_id}")
    builder.button(text="📄 Документы",   callback_data=f"app:docs:{app_id}")
    builder.button(text="💬 Комментарий", callback_data=f"app:comment:{app_id}")
    builder.adjust(2)
    return builder.as_markup()


async def send_application_to_group(
    bot: Bot,
    db: AsyncSession,
    app: Application,
    operator_name: str | None = None,
) -> None:
    """
    Send full application card to the group topic.
    Then send all attached documents as a media group or individual messages.
    Saves group_message_id back to the application for future edits.
    """
    if not settings.GROUP_CHAT_ID:
        logger.warning("GROUP_CHAT_ID not configured — skipping group notify")
        return

    chat_id = settings.GROUP_CHAT_ID
    topic_id = settings.NEW_APPS_TOPIC_ID or None

    tg_user = await get_user(db, app.user_id)
    card_text = _build_card(app, operator_name, tg_user)

    try:
        card_msg, used_topic = await _send_card_message(
            bot, chat_id, topic_id, card_text, app.id,
        )

        await update_application(db, app.id, {
            "group_message_id": card_msg.message_id,
            "group_chat_id": chat_id,
        })

        await _send_documents(bot, chat_id, used_topic, app, card_msg.message_id)

        dest = f"topic {used_topic}" if used_topic else "main chat"
        logger.info(f"✅ Application #{app.id} sent to group ({dest})")

    except Exception as e:
        logger.error(f"Failed to send application #{app.id} to group: {e}")


async def _send_card_message(
    bot: Bot,
    chat_id: int,
    topic_id: Optional[int],
    card_text: str,
    app_id: int,
):
    """Send card; retry without topic if thread id is invalid."""
    kwargs = _thread_kwargs(topic_id)
    try:
        msg = await bot.send_message(
            chat_id=chat_id,
            text=card_text,
            parse_mode="HTML",
            reply_markup=_card_actions_kb(app_id),
            **kwargs,
        )
        return msg, topic_id
    except TelegramBadRequest as e:
        if topic_id and _is_thread_not_found(e):
            logger.warning(
                f"Topic {topic_id} not found in chat {chat_id}, sending to main chat. "
                f"Fix NEW_APPS_TOPIC_ID in .env (use message_thread_id of the forum topic)."
            )
            msg = await bot.send_message(
                chat_id=chat_id,
                text=card_text,
                parse_mode="HTML",
                reply_markup=_card_actions_kb(app_id),
            )
            return msg, None
        raise


async def _send_documents(
    bot: Bot,
    chat_id: int,
    topic_id: Optional[int],
    app: Application,
    reply_to: int,
) -> None:
    """Send all attached files as replies to the card message."""
    thread = _thread_kwargs(topic_id)

    if app.passport_file_ids:
        try:
            file_ids = json.loads(app.passport_file_ids)
            for i, fid in enumerate(file_ids, 1):
                label = f"🪪 Pasport #{app.id}" + (f" ({i}/{len(file_ids)})" if len(file_ids) > 1 else "")
                await bot.send_photo(
                    chat_id=chat_id,
                    photo=fid,
                    caption=label,
                    reply_to_message_id=reply_to,
                    **thread,
                )
        except Exception as e:
            logger.warning(f"Failed to send passport photos for #{app.id}: {e}")

    if app.cert_file_id:
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=app.cert_file_id,
                caption=f"📜 Sertifikat #{app.id}",
                reply_to_message_id=reply_to,
                **thread,
            )
        except Exception as e:
            logger.warning(f"Failed to send certificate for #{app.id}: {e}")

    if app.payment_receipt_file_id:
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=app.payment_receipt_file_id,
                caption=f"💳 To'lov cheki #{app.id}",
                reply_to_message_id=reply_to,
                **thread,
            )
        except Exception as e:
            try:
                await bot.send_document(
                    chat_id=chat_id,
                    document=app.payment_receipt_file_id,
                    caption=f"💳 To'lov cheki #{app.id}",
                    reply_to_message_id=reply_to,
                    **thread,
                )
            except Exception as e2:
                logger.warning(f"Failed to send receipt for #{app.id}: {e2}")


async def update_card_in_group(
    bot: Bot,
    db: AsyncSession,
    app: Application,
    operator_name: str | None = None,
) -> None:
    """
    Edit the existing group card message after status/operator changes.
    Called whenever application status or operator changes.
    """
    if not app.group_message_id or not app.group_chat_id:
        return

    tg_user = await get_user(db, app.user_id)
    card_text = _build_card(app, operator_name, tg_user)
    try:
        await bot.edit_message_text(
            chat_id=app.group_chat_id,
            message_id=app.group_message_id,
            text=card_text,
            parse_mode="HTML",
            reply_markup=_card_actions_kb(app.id),
        )
    except Exception as e:
        logger.debug(f"Could not update group card for #{app.id}: {e}")
