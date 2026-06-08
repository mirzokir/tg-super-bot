import asyncio
import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.fsm.storage.memory import MemoryStorage
from loguru import logger

from config import settings
from database.engine import init_db
from middlewares.user_middleware import UserMiddleware
from services.scheduler import setup_scheduler
from services.startup_checks import run_startup_checks

from handlers import (
    registration, menu, admin, ai_assistant, superadmin,
    superadmin_content, superadmin_news, scheduled, broadcast_menu,
)
from utils.admin_navigation import router as admin_nav_router


async def create_fsm_storage():
    """
    Pick FSM storage. RedisStorage.from_url() is lazy — it does not connect until
    the first update, so we must ping Redis here before accepting traffic.
    """
    if not settings.REDIS_ENABLED:
        logger.warning("⚠️ REDIS_ENABLED=false, using MemoryStorage")
        return MemoryStorage()

    try:
        import redis.asyncio as redis

        client = redis.from_url(settings.redis_url)
        await client.ping()
        await client.aclose()
        logger.info("✅ Redis storage connected")
        return RedisStorage.from_url(settings.redis_url)
    except Exception as e:
        logger.warning(f"⚠️ Redis unavailable ({e}), using MemoryStorage")
        return MemoryStorage()


async def main():
    logger.add("logs/bot.log", rotation="10 MB", retention="30 days", level="INFO")
    logger.info("🚀 Starting Admission Bot...")

    await init_db()

    storage = await create_fsm_storage()

    bot = Bot(token=settings.BOT_TOKEN)
    await run_startup_checks(bot)

    dp = Dispatcher(storage=storage)

    dp.update.middleware(UserMiddleware())

    dp.include_router(admin_nav_router)
    dp.include_router(registration.router)
    dp.include_router(menu.router)
    dp.include_router(admin.router)
    dp.include_router(superadmin.router)
    dp.include_router(superadmin_content.router)
    dp.include_router(superadmin_news.router)
    dp.include_router(broadcast_menu.router)
    dp.include_router(scheduled.router)
    dp.include_router(ai_assistant.router)

    setup_scheduler(bot)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    logger.info("✅ Bot running. Ctrl+C to stop.")
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()
        logger.info("Bot stopped.")


if __name__ == "__main__":
    asyncio.run(main())
