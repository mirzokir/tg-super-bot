"""
msg_utils.py — helpers for clean chat UX.

Strategy:
  - Bot stores its own message_id in FSM state under key "last_bot_msg_id".
  - Before sending the next question, the previous bot message is deleted.
  - User messages (photos, documents, text with data) are NEVER deleted.
  - Final confirmation, payment instructions, and success messages are preserved.
  - Group messages (application cards) are NEVER deleted here.
"""
from aiogram import Bot
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from loguru import logger


def thread_kw(message: Message) -> dict:
    """Pass message_thread_id in private forum-topic chats (BotFather Threaded Mode)."""
    if (
        message.chat
        and message.chat.type == "private"
        and getattr(message, "is_topic_message", False)
        and message.message_thread_id
    ):
        return {"message_thread_id": message.message_thread_id}
    return {}


# Keys that must NOT be auto-deleted (final / important messages)
_PRESERVE_KEYS = {
    "preserve",           # explicitly marked
    "payment_instr",      # payment instructions user may need
    "success",            # final success message
    "summary",            # application summary shown to user
}


async def send_question(
    message: Message,
    state: FSMContext,
    text: str,
    reply_markup=None,
    preserve: bool = False,
    parse_mode: str = "HTML",
) -> Message:
    """
    Send next bot question and delete the previous bot question (if any).
    Pass preserve=True for messages that should NOT be auto-deleted later
    (payment instructions, final confirmations, etc.).
    """
    await _delete_last_bot_msg(message.bot, message.chat.id, state)

    sent = await message.answer(
        text, reply_markup=reply_markup, parse_mode=parse_mode, **thread_kw(message),
    )

    data = await state.get_data()
    data["last_bot_msg_id"] = sent.message_id if not preserve else None
    data["last_bot_msg_chat_id"] = message.chat.id
    await state.update_data(
        last_bot_msg_id=sent.message_id if not preserve else None,
        last_bot_msg_chat_id=message.chat.id,
    )
    return sent


async def edit_question(
    call_message: Message,
    state: FSMContext,
    text: str,
    reply_markup=None,
    preserve: bool = False,
    parse_mode: str = "HTML",
) -> None:
    """
    Edit the current inline-keyboard message in place (for callback queries).
    Inline edits don't leave history clutter, so no deletion needed.
    After editing, record the message_id so the NEXT step can delete it if needed.
    """
    try:
        await call_message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
        await state.update_data(
            last_bot_msg_id=call_message.message_id if not preserve else None,
            last_bot_msg_chat_id=call_message.chat.id,
        )
    except Exception as e:
        logger.debug(f"edit_question failed (message may be unchanged): {e}")


async def clear_last_bot_msg(bot: Bot, chat_id: int, state: FSMContext) -> None:
    """Explicitly delete the tracked bot message (call before sending preserve=True msgs)."""
    await _delete_last_bot_msg(bot, chat_id, state)


async def _delete_last_bot_msg(bot: Bot, chat_id: int, state: FSMContext) -> None:
    data = await state.get_data()
    msg_id = data.get("last_bot_msg_id")
    stored_chat_id = data.get("last_bot_msg_chat_id", chat_id)

    if not msg_id:
        return

    try:
        await bot.delete_message(stored_chat_id, msg_id)
    except Exception:
        pass  # already deleted or too old (Telegram allows deletion within 48h)

    await state.update_data(last_bot_msg_id=None, last_bot_msg_chat_id=None)
