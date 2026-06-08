"""
scheduled_service.py — deferred news publication and scheduled broadcasts.
"""
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from aiogram import Bot
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import NewsPost

# Admin enters DD.MM.YYYY HH:MM in this timezone (matches APScheduler in scheduler.py).
SCHEDULE_TZ = ZoneInfo("Asia/Tashkent")
from database.repository import (
    create_scheduled_broadcast,
    get_news_post,
    get_scheduled_broadcast,
    update_news_post,
    update_scheduled_broadcast,
)
from services.broadcast_service import (
    archive_news_publication,
    build_audience_label,
    execute_broadcast,
    execute_news_broadcast,
)
from utils.broadcast_audience import (
    audience_meta_for_db,
    normalize_audience,
    parse_audience_meta_raw,
)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def format_schedule_local(dt: datetime) -> str:
    """Format stored UTC instant for display in admin local time."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(SCHEDULE_TZ).strftime("%d.%m.%Y %H:%M")


def parse_schedule_datetime(text: str) -> datetime | None:
    """Parse DD.MM.YYYY HH:MM as Asia/Tashkent; return UTC for DB storage."""
    text = text.strip()
    for fmt in ("%d.%m.%Y %H:%M", "%d.%m.%Y %H:%M:%S", "%d.%m.%Y"):
        try:
            dt = datetime.strptime(text, fmt)
            if fmt == "%d.%m.%Y":
                dt = dt.replace(hour=9, minute=0)
            local = dt.replace(tzinfo=SCHEDULE_TZ)
            return local.astimezone(timezone.utc)
        except ValueError:
            continue
    return None


async def schedule_news_publication(
    db: AsyncSession,
    *,
    post: NewsPost,
    sender_id: int,
    scheduled_at: datetime,
    do_broadcast: bool = False,
    audience_type: str = "all",
    audience_meta: dict | None = None,
) -> int:
    """Create scheduled task for news. Post stays inactive until due."""
    await update_news_post(db, post.id, {
        "is_active": False,
        "published_at": scheduled_at,
    })
    audience_type, audience_meta = normalize_audience(audience_type, audience_meta)
    audience_label = build_audience_label(audience_type, audience_meta, 0)
    if do_broadcast:
        from database.repository import count_broadcast_audience
        cnt = await count_broadcast_audience(db, audience_type, audience_meta)
        audience_label = build_audience_label(audience_type, audience_meta, cnt)
    row = await create_scheduled_broadcast(db, {
        "schedule_type": "news",
        "news_post_id": post.id,
        "sender_id": sender_id,
        "audience_type": audience_type,
        "audience_label": audience_label,
        "audience_meta": audience_meta_for_db(audience_meta),
        "content_type": post.attachment_type or "text",
        "message_text": post.body_json,
        "attachment_meta": post.attachment_meta,
        "do_broadcast": do_broadcast,
        "with_ack_button": True,
        "scheduled_at": scheduled_at,
        "status": "scheduled",
    })
    return row.id


async def schedule_admin_broadcast(
    db: AsyncSession,
    *,
    sender_id: int,
    scheduled_at: datetime,
    from_chat_id: int,
    from_message_id: int,
    audience_type: str,
    audience_meta: dict | None,
    message_text: str = "",
    content_type: str = "text",
    attachment_meta: str | None = None,
) -> int:
    from database.repository import count_broadcast_audience
    audience_type, audience_meta = normalize_audience(audience_type, audience_meta)
    cnt = await count_broadcast_audience(db, audience_type, audience_meta)
    audience_label = build_audience_label(audience_type, audience_meta, cnt)
    row = await create_scheduled_broadcast(db, {
        "schedule_type": "broadcast",
        "sender_id": sender_id,
        "audience_type": audience_type,
        "audience_label": audience_label,
        "audience_meta": audience_meta_for_db(audience_meta),
        "content_type": content_type,
        "message_text": message_text,
        "attachment_meta": attachment_meta,
        "from_chat_id": from_chat_id,
        "from_message_id": from_message_id,
        "do_broadcast": True,
        "scheduled_at": scheduled_at,
        "status": "scheduled",
    })
    return row.id


async def execute_scheduled_item(bot: Bot, db: AsyncSession, item_id: int) -> int | None:
    """Run a scheduled news publish or broadcast. Returns broadcast_id if any."""
    item = await get_scheduled_broadcast(db, item_id)
    if not item or item.status != "scheduled":
        return None

    meta = parse_audience_meta_raw(item.audience_meta)
    audience_type, meta = normalize_audience(item.audience_type or "all", meta)
    try:
        broadcast_id = None
        if item.schedule_type == "news":
            post = await get_news_post(db, item.news_post_id)
            if not post:
                raise ValueError("news post not found")
            now = utc_now()
            await update_news_post(db, post.id, {
                "is_active": True,
                "published_at": now,
            })
            post = await get_news_post(db, post.id)
            await archive_news_publication(bot, db, post, item.sender_id)
            if item.do_broadcast:
                sent, failed, total, broadcast_id = await execute_news_broadcast(
                    bot, db, post, item.sender_id,
                    audience_type=audience_type,
                    audience_meta=meta,
                    with_ack_button=item.with_ack_button,
                )
                logger.info(f"Scheduled news #{post.id} broadcast: {sent}/{total}")
        else:
            sent, failed, total, broadcast_id = await execute_broadcast(
                bot, db, item.sender_id, None,
                from_chat_id=item.from_chat_id,
                from_message_id=item.from_message_id,
                audience_type=audience_type,
                audience_meta=meta,
            )
            logger.info(f"Scheduled broadcast #{item.id} sent: {sent}/{total}")

        await update_scheduled_broadcast(db, item.id, {
            "status": "sent",
            "sent_at": utc_now(),
            "broadcast_id": broadcast_id,
        })
        return broadcast_id
    except Exception as e:
        logger.error(f"Scheduled item #{item_id} failed: {e}")
        await update_scheduled_broadcast(db, item.id, {
            "status": "failed",
            "error_reason": str(e)[:500],
        })
        raise


async def process_due_scheduled(bot: Bot) -> int:
    """Process all due scheduled items. Returns count processed."""
    from database.engine import AsyncSessionLocal
    from database.repository import list_due_scheduled_broadcasts

    now = utc_now()
    logger.debug(f"Checking scheduled broadcasts (now_utc={now.isoformat()})")
    processed = 0
    async with AsyncSessionLocal() as db:
        due = await list_due_scheduled_broadcasts(db, now=now)
        if not due:
            return 0
        logger.info(f"Found {len(due)} due scheduled task(s)")
        for item in due:
            logger.info(
                f"Sending scheduled #{item.id} "
                f"type={item.schedule_type} audience={item.audience_type} "
                f"scheduled_at={item.scheduled_at}"
            )
            try:
                bc_id = await execute_scheduled_item(bot, db, item.id)
                processed += 1
                logger.info(f"Scheduled #{item.id} sent successfully broadcast_id={bc_id}")
            except Exception as e:
                logger.error(f"Scheduled #{item.id} failed: {e}")
    if processed:
        logger.info(f"Processed {processed} scheduled broadcast(s)")
    return processed
