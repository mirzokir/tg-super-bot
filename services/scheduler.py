from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
from loguru import logger
from sqlalchemy import select

from database.engine import AsyncSessionLocal
from database.models import Application, ApplicationStatus, User
from services.notification_service import notify_exam_reminder

scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")


async def send_exam_reminders(bot):
    """Every day at 09:00 — check if any exam is tomorrow and notify."""
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")
    today = datetime.now().strftime("%d.%m.%Y")

    async with AsyncSessionLocal() as session:
        # Tomorrow reminders
        result = await session.execute(
            select(Application)
            .where(
                Application.exam_date == tomorrow,
                Application.status.notin_([ApplicationStatus.REJECTED, ApplicationStatus.COMPLETED]),
            )
        )
        apps_tomorrow = result.scalars().all()

        for app in apps_tomorrow:
            user = await session.get(User, app.user_id)
            lang = user.language if user else None
            from database.models import Language
            await notify_exam_reminder(bot, app.user_id, tomorrow, lang or Language.RU)
            logger.info(f"📅 Sent tomorrow reminder to user {app.user_id} for exam {tomorrow}")

        # Today reminders
        result = await session.execute(
            select(Application)
            .where(
                Application.exam_date == today,
                Application.status.notin_([ApplicationStatus.REJECTED, ApplicationStatus.COMPLETED]),
            )
        )
        apps_today = result.scalars().all()

        for app in apps_today:
            user = await session.get(User, app.user_id)
            lang = user.language if user else None
            from database.models import Language
            from locales.texts import t
            text = t("reminder_exam_today", lang or Language.RU)
            try:
                await bot.send_message(app.user_id, text)
            except Exception:
                pass
            logger.info(f"🎓 Sent today reminder to user {app.user_id}")


async def check_stale_applications(bot):
    """Every day at 10:00 — alert admins about applications stuck in NEW > 24h."""
    from datetime import timezone
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Application).where(
                Application.status == ApplicationStatus.NEW,
                Application.created_at < cutoff,
            )
        )
        stale = result.scalars().all()

        if stale:
            from config import settings
            text = f"⚠️ <b>{len(stale)} ta ariza 24 soatdan ortiq ko'rib chiqilmagan!</b>\n\n"
            for app in stale[:10]:
                text += f"• #{app.id} — {app.full_name} ({app.phone})\n"

            for admin_id in settings.super_admin_list:
                try:
                    await bot.send_message(admin_id, text, parse_mode="HTML")
                except Exception:
                    pass


def setup_scheduler(bot):
    """Register all scheduled jobs."""
    from services.scheduled_service import process_due_scheduled

    async def run_scheduled_broadcasts():
        logger.debug("Scheduler job: checking scheduled broadcasts")
        await process_due_scheduled(bot)

    scheduler.add_job(
        send_exam_reminders,
        trigger=CronTrigger(hour=9, minute=0),
        args=[bot],
        id="exam_reminders",
        replace_existing=True,
    )
    scheduler.add_job(
        check_stale_applications,
        trigger=CronTrigger(hour=10, minute=0),
        args=[bot],
        id="stale_applications",
        replace_existing=True,
    )
    scheduler.add_job(
        run_scheduled_broadcasts,
        trigger=IntervalTrigger(minutes=1),
        id="scheduled_broadcasts",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    logger.info("✅ Scheduler started (exam reminders, stale apps, scheduled broadcasts every 1 min)")
