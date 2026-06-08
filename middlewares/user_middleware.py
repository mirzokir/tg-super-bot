from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

from database.engine import AsyncSessionLocal
from database.repository import get_or_create_user
from database.models import Language
from locales.texts import t


class UserMiddleware(BaseMiddleware):
    """
    Injects db session and user language into handler data.
    Creates user in DB on first contact.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        telegram_user = data.get("event_from_user")
        if not telegram_user:
            return await handler(event, data)

        async with AsyncSessionLocal() as session:
            user = await get_or_create_user(
                session,
                user_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                last_name=telegram_user.last_name,
            )
            if user.is_blocked:
                lang = user.language or Language.UZ
                if isinstance(event, Message):
                    await event.answer(t("user_blocked", lang))
                elif isinstance(event, CallbackQuery):
                    await event.answer(t("user_blocked_alert", lang), show_alert=True)
                return
            data["db"] = session
            data["lang"] = user.language or Language.UZ
            data["user"] = user
            return await handler(event, data)
