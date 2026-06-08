"""Startup diagnostics — warn about misconfiguration before users are affected."""

from aiogram import Bot
from aiogram.enums import ChatAction
from aiogram.exceptions import TelegramBadRequest
from loguru import logger

from config import settings


async def run_startup_checks(bot: Bot) -> None:
    await _check_private_topics_mode(bot)
    await _check_group_config(bot)


async def _check_private_topics_mode(bot: Bot) -> None:
    """
    If Threaded Mode is enabled in @BotFather, ALL users see «Новая тема»
    in private chat. This is NOT caused by NEW_APPS_TOPIC_ID in .env.
    """
    try:
        me = await bot.get_me()
    except Exception as e:
        logger.warning(f"Could not fetch bot info: {e}")
        return

    if getattr(me, "has_topics_enabled", False):
        logger.warning(
            "⚠️ У бота включены ТЕМЫ в личных чатах (BotFather → Threads Settings).\n"
            "   Абитуриенты видят «Новая тема» внизу экрана.\n"
            "   Отключение: @BotFather → /mybots → ваш бот → Bot Settings → "
            "Threads Settings → выключить Threaded Mode.\n"
            "   NEW_APPS_TOPIC_ID в .env на личные чаты НЕ влияет."
        )


async def _check_group_config(bot: Bot) -> None:
    if not settings.GROUP_CHAT_ID:
        logger.info("ℹ️ GROUP_CHAT_ID не задан — карточки заявок в группу не отправляются")
        return

    topic = settings.NEW_APPS_TOPIC_ID or 0
    try:
        chat = await bot.get_chat(settings.GROUP_CHAT_ID)
        title = chat.title or str(settings.GROUP_CHAT_ID)
        is_forum = getattr(chat, "is_forum", False)
        logger.info(f"✅ Группа заявок: «{title}» (forum={is_forum})")

        if topic and not is_forum:
            logger.warning(
                f"⚠️ NEW_APPS_TOPIC_ID={topic}, но группа не форум. "
                "Включите Topics в настройках группы или поставьте NEW_APPS_TOPIC_ID=0"
            )
        elif topic:
            await _verify_topic_id(bot, topic)
        else:
            logger.info("ℹ️ NEW_APPS_TOPIC_ID=0 — заявки в общий чат группы")
    except Exception as e:
        logger.warning(
            f"⚠️ Нет доступа к GROUP_CHAT_ID={settings.GROUP_CHAT_ID}: {e}\n"
            "   Добавьте бота в группу как администратора."
        )


async def _verify_topic_id(bot: Bot, topic_id: int) -> None:
    """Ping topic via sendChatAction — no visible message in the group."""
    try:
        await bot.send_chat_action(
            settings.GROUP_CHAT_ID,
            ChatAction.TYPING,
            message_thread_id=topic_id,
        )
        logger.info(f"✅ Тема заявок message_thread_id={topic_id} доступна")
    except TelegramBadRequest as e:
        if "thread not found" in str(e).lower():
            logger.warning(
                f"⚠️ NEW_APPS_TOPIC_ID={topic_id} не найден в группе.\n"
                "   Поставьте 0 в .env или правильный ID из @RawDataBot "
                "(перешлите сообщение из нужной темы).\n"
                "   Заявки всё равно уйдут в общий чат (fallback)."
            )
        else:
            logger.warning(f"⚠️ Проверка темы {topic_id}: {e}")
