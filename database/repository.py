from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, desc
from sqlalchemy.orm import selectinload
from typing import Optional, List
from datetime import datetime

from database.models import (
    User, Application, ApplicationLog, OperatorStats,
    BotSettings, Reminder, Broadcast, BroadcastRecipient, NewsPost,
    ScheduledBroadcast, UserRole, ApplicationStatus, Language
)


# ── User ───────────────────────────────────────────────────────────────────────

async def get_or_create_user(
    session: AsyncSession,
    user_id: int,
    username: str = None,
    first_name: str = None,
    last_name: str = None,
) -> User:
    user = await session.get(User, user_id)
    if not user:
        user = User(
            id=user_id,
            username=username,
            telegram_first_name=first_name,
            telegram_last_name=last_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user

    changed = False
    if username is not None and user.username != username:
        user.username = username
        changed = True
    if first_name is not None and user.telegram_first_name != first_name:
        user.telegram_first_name = first_name
        changed = True
    if last_name is not None and user.telegram_last_name != last_name:
        user.telegram_last_name = last_name
        changed = True
    if changed:
        await session.commit()
        await session.refresh(user)
    return user


async def get_broadcast(session: AsyncSession, broadcast_id: int) -> Optional[Broadcast]:
    return await session.get(Broadcast, broadcast_id)


async def list_broadcasts(
    session: AsyncSession,
    *,
    limit: int = 30,
    standalone_only: bool = False,
) -> List[Broadcast]:
    """Recent broadcasts; standalone_only excludes news-attached sends."""
    q = select(Broadcast).order_by(Broadcast.created_at.desc())
    if standalone_only:
        q = q.where(Broadcast.news_post_id.is_(None))
    q = q.limit(limit)
    result = await session.execute(q)
    return result.scalars().all()


async def create_broadcast(session: AsyncSession, data: dict) -> Broadcast:
    row = Broadcast(**data)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


async def update_broadcast(session: AsyncSession, broadcast_id: int, values: dict) -> None:
    await session.execute(
        update(Broadcast).where(Broadcast.id == broadcast_id).values(**values)
    )
    await session.commit()


async def create_broadcast_recipients(
    session: AsyncSession,
    broadcast_id: int,
    rows: list[dict],
) -> None:
    for row in rows:
        session.add(BroadcastRecipient(broadcast_id=broadcast_id, **row))
    await session.commit()


async def get_broadcast_recipients(
    session: AsyncSession,
    broadcast_id: int,
) -> List[BroadcastRecipient]:
    result = await session.execute(
        select(BroadcastRecipient)
        .where(BroadcastRecipient.broadcast_id == broadcast_id)
        .order_by(BroadcastRecipient.delivery_status, BroadcastRecipient.user_id)
    )
    return result.scalars().all()


async def update_broadcast_recipient(
    session: AsyncSession,
    recipient_id: int,
    values: dict,
) -> None:
    await session.execute(
        update(BroadcastRecipient)
        .where(BroadcastRecipient.id == recipient_id)
        .values(**values)
    )
    await session.commit()


# ── News posts ────────────────────────────────────────────────────────────────

async def create_news_post(session: AsyncSession, data: dict) -> NewsPost:
    row = NewsPost(**data)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


async def update_news_post(session: AsyncSession, post_id: int, values: dict) -> None:
    await session.execute(
        update(NewsPost).where(NewsPost.id == post_id).values(**values)
    )
    await session.commit()


async def delete_news_post(session: AsyncSession, post_id: int) -> bool:
    post = await session.get(NewsPost, post_id)
    if not post:
        return False
    await session.delete(post)
    await session.commit()
    return True


async def get_news_post(session: AsyncSession, post_id: int) -> Optional[NewsPost]:
    return await session.get(NewsPost, post_id)


async def list_news_posts(
    session: AsyncSession,
    active_only: bool = False,
    for_user_lang: Language | None = None,
    category: str | None = None,
    limit: int = 20,
) -> List[NewsPost]:
    q = select(NewsPost).order_by(desc(NewsPost.is_pinned), desc(NewsPost.published_at))
    if active_only:
        q = q.where(NewsPost.is_active == True)
    if category:
        q = q.where(NewsPost.category == category)
    q = q.limit(limit)
    result = await session.execute(q)
    posts = result.scalars().all()
    if for_user_lang is None:
        return posts
    from services.news_service import has_lang_content
    return [p for p in posts if has_lang_content(p, for_user_lang)]


async def list_all_news_posts(session: AsyncSession, limit: int = 50) -> List[NewsPost]:
    result = await session.execute(
        select(NewsPost).order_by(desc(NewsPost.published_at)).limit(limit)
    )
    return result.scalars().all()


async def find_applications_by_phone(session: AsyncSession, phone: str) -> List[Application]:
    clean = phone.replace(" ", "").replace("-", "")
    result = await session.execute(
        select(Application).where(Application.phone.contains(clean[-9:]))
    )
    return result.scalars().all()


async def find_users_by_name(session: AsyncSession, name: str) -> List[User]:
    pattern = f"%{name.strip()}%"
    result = await session.execute(
        select(User).where(
            User.is_blocked == False,
            (
                User.full_name.ilike(pattern)
                | User.telegram_first_name.ilike(pattern)
                | User.telegram_last_name.ilike(pattern)
            ),
        ).limit(20)
    )
    return result.scalars().all()


async def get_users_by_application_status(
    session: AsyncSession, status: ApplicationStatus,
) -> List[int]:
    result = await session.execute(
        select(Application.user_id).where(Application.status == status).distinct()
    )
    return list(result.scalars().all())


async def resolve_users_from_tokens(session: AsyncSession, raw: str) -> List[int]:
    """Resolve user IDs from mixed tokens: ID, @username, phone, name, status:xxx."""
    tokens = raw.replace(",", " ").split()
    user_ids: list[int] = []

    for token in tokens:
        token = token.strip()
        if not token:
            continue
        if token.isdigit():
            user_ids.append(int(token))
        elif token.startswith("@"):
            u = await find_user_by_username(session, token)
            if u:
                user_ids.append(u.id)
        elif token.startswith("status:"):
            try:
                st = ApplicationStatus(token.split(":", 1)[1])
                user_ids.extend(await get_users_by_application_status(session, st))
            except ValueError:
                pass
        elif token.startswith("+") or (token.replace("+", "").isdigit() and len(token) >= 9):
            for app in await find_applications_by_phone(session, token):
                user_ids.append(app.user_id)
        else:
            for u in await find_users_by_name(session, token):
                user_ids.append(u.id)

    seen = set()
    out = []
    for uid in user_ids:
        if uid not in seen:
            seen.add(uid)
            out.append(uid)
    return out


async def resolve_broadcast_audience(
    session: AsyncSession,
    audience_type: str,
    audience_meta: dict | None = None,
) -> List[tuple[User, Application | None]]:
    """
    Returns list of (User, latest Application or None) for broadcast targeting.
    audience_type: all | group | specific
    audience_meta keys for group: filter (lang|status|no_app|active_app|exam_scheduled)
    audience_meta keys for specific: user_ids (list[int])
    """
    meta = audience_meta or {}

    if audience_type == "specific":
        ids = meta.get("user_ids") or []
        if not ids:
            return []
        result = await session.execute(
            select(User).where(User.id.in_(ids), User.is_blocked == False)
        )
        users = result.scalars().all()
        out = []
        for u in users:
            app = await get_latest_application(session, u.id)
            out.append((u, app))
        return out

    q = select(User).where(User.is_blocked == False)

    if audience_type == "group":
        filt = meta.get("filter", "")
        if filt.startswith("lang:"):
            lang_code = filt.split(":", 1)[1]
            try:
                lang_enum = Language(lang_code)
                q = q.where(User.language == lang_enum)
            except ValueError:
                pass
        elif filt == "no_app":
            subq = select(Application.user_id).distinct()
            q = q.where(User.id.notin_(subq))
        elif filt == "active_app":
            subq = (
                select(Application.user_id)
                .where(Application.status.notin_([
                    ApplicationStatus.COMPLETED,
                    ApplicationStatus.REJECTED,
                ]))
                .distinct()
            )
            q = q.where(User.id.in_(subq))
        elif filt.startswith("status:"):
            status_val = filt.split(":", 1)[1]
            try:
                st = ApplicationStatus(status_val)
                subq = select(Application.user_id).where(Application.status == st).distinct()
                q = q.where(User.id.in_(subq))
            except ValueError:
                pass
        elif filt.startswith("direction:"):
            direction = filt.split(":", 1)[1]
            subq = select(Application.user_id).where(Application.direction == direction).distinct()
            q = q.where(User.id.in_(subq))
        elif filt == "has_exam":
            subq = select(Application.user_id).where(
                Application.exam_date.isnot(None),
                Application.exam_date != "",
            ).distinct()
            q = q.where(User.id.in_(subq))
        elif filt == "payment_unconfirmed":
            subq = select(Application.user_id).where(
                Application.payment_confirmed == False,
                Application.status.in_([
                    ApplicationStatus.WAITING_PAYMENT,
                    ApplicationStatus.PAYMENT_REVIEW,
                ]),
            ).distinct()
            q = q.where(User.id.in_(subq))
        elif filt == "registered":
            subq = select(Application.user_id).distinct()
            q = q.where(User.id.in_(subq))
        elif filt.startswith("exam_date:"):
            exam_date = filt.split(":", 1)[1]
            subq = select(Application.user_id).where(Application.exam_date == exam_date).distinct()
            q = q.where(User.id.in_(subq))

    result = await session.execute(q)
    users = result.scalars().all()
    out = []
    for u in users:
        app = await get_latest_application(session, u.id)
        if audience_type == "group" and meta.get("filter") == "no_app" and app:
            continue
        out.append((u, app))
    return out


async def get_user(session: AsyncSession, user_id: int) -> Optional[User]:
    return await session.get(User, user_id)


async def update_user_language(session: AsyncSession, user_id: int, lang: Language):
    await session.execute(
        update(User).where(User.id == user_id).values(language=lang)
    )
    await session.commit()


async def update_user_role(session: AsyncSession, user_id: int, role: UserRole):
    await session.execute(
        update(User).where(User.id == user_id).values(role=role)
    )
    await session.commit()


async def toggle_user_blocked(session: AsyncSession, user_id: int) -> bool:
    user = await session.get(User, user_id)
    if not user:
        return False
    user.is_blocked = not user.is_blocked
    await session.commit()
    return user.is_blocked


async def find_user_by_username(session: AsyncSession, username: str) -> Optional[User]:
    clean = username.lstrip("@").lower()
    result = await session.execute(
        select(User).where(func.lower(User.username) == clean)
    )
    return result.scalar_one_or_none()


async def get_staff_by_role(session: AsyncSession, role: UserRole = None) -> List[User]:
    roles = [UserRole.OPERATOR, UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.FINANCE, UserRole.VIEWER]
    q = select(User).where(User.role.in_(roles if role is None else [role]))
    q = q.order_by(User.role, User.id)
    result = await session.execute(q)
    return result.scalars().all()


async def get_operators(session: AsyncSession) -> List[User]:
    result = await session.execute(
        select(User).where(User.role == UserRole.OPERATOR, User.is_blocked == False)
    )
    return result.scalars().all()


async def get_all_staff(session: AsyncSession) -> List[User]:
    result = await session.execute(
        select(User).where(
            User.role.in_([UserRole.OPERATOR, UserRole.ADMIN, UserRole.SUPER_ADMIN, UserRole.FINANCE, UserRole.VIEWER])
        ).order_by(User.role, User.id)
    )
    return result.scalars().all()


async def remove_user_from_team(session: AsyncSession, user_id: int) -> bool:
    """Demote staff member to applicant (remove team access)."""
    user = await session.get(User, user_id)
    if not user:
        return False
    user.role = UserRole.APPLICANT
    await session.commit()
    return True


# ── Application ────────────────────────────────────────────────────────────────

async def create_application(session: AsyncSession, data: dict) -> Application:
    app = Application(**data)
    session.add(app)
    await session.commit()
    await session.refresh(app)
    return app


async def get_application(session: AsyncSession, app_id: int) -> Optional[Application]:
    return await session.get(Application, app_id, options=[selectinload(Application.user)])


async def get_user_applications(session: AsyncSession, user_id: int) -> List[Application]:
    result = await session.execute(
        select(Application)
        .where(Application.user_id == user_id)
        .order_by(desc(Application.created_at))
    )
    return result.scalars().all()


async def get_latest_application(session: AsyncSession, user_id: int) -> Optional[Application]:
    result = await session.execute(
        select(Application)
        .where(Application.user_id == user_id)
        .order_by(desc(Application.created_at))
        .limit(1)
    )
    return result.scalar_one_or_none()


async def update_application(session: AsyncSession, app_id: int, data: dict):
    await session.execute(
        update(Application).where(Application.id == app_id).values(**data)
    )
    await session.commit()


async def update_application_status(
    session: AsyncSession,
    app_id: int,
    new_status: ApplicationStatus,
    changed_by: int,
    comment: str = None,
):
    app = await session.get(Application, app_id)
    if not app:
        return
    old_status = app.status.value if app.status else None
    app.status = new_status
    log = ApplicationLog(
        application_id=app_id,
        changed_by=changed_by,
        old_status=old_status,
        new_status=new_status.value,
        comment=comment,
    )
    session.add(log)
    await session.commit()


async def assign_operator(session: AsyncSession, app_id: int, operator_id: int):
    await session.execute(
        update(Application)
        .where(Application.id == app_id)
        .values(operator_id=operator_id, status=ApplicationStatus.ASSIGNED)
    )
    await session.commit()


async def get_operator_applications(session: AsyncSession, operator_id: int) -> List[Application]:
    result = await session.execute(
        select(Application)
        .where(Application.operator_id == operator_id)
        .options(selectinload(Application.user))
        .order_by(desc(Application.created_at))
    )
    return result.scalars().all()


async def get_all_applications(
    session: AsyncSession,
    status: ApplicationStatus = None,
    limit: int = 20,
    offset: int = 0,
) -> List[Application]:
    q = select(Application).options(selectinload(Application.user))
    if status:
        q = q.where(Application.status == status)
    q = q.order_by(desc(Application.created_at)).limit(limit).offset(offset)
    result = await session.execute(q)
    return result.scalars().all()


async def get_applications_count(session: AsyncSession, status: ApplicationStatus = None) -> int:
    q = select(func.count()).select_from(Application)
    if status:
        q = q.where(Application.status == status)
    result = await session.execute(q)
    return result.scalar()


async def check_duplicate(session: AsyncSession, phone: str) -> Optional[Application]:
    result = await session.execute(
        select(Application)
        .where(Application.phone == phone)
        .order_by(desc(Application.created_at))
        .limit(1)
    )
    return result.scalar_one_or_none()


# ── Operator Stats ─────────────────────────────────────────────────────────────

async def get_or_create_stats(session: AsyncSession, operator_id: int) -> OperatorStats:
    stats = await session.execute(
        select(OperatorStats).where(OperatorStats.operator_id == operator_id)
    )
    stats = stats.scalar_one_or_none()
    if not stats:
        stats = OperatorStats(operator_id=operator_id)
        session.add(stats)
        await session.commit()
        await session.refresh(stats)
    return stats


async def increment_stat(session: AsyncSession, operator_id: int, field: str, value: int = 1):
    stats = await get_or_create_stats(session, operator_id)
    current = getattr(stats, field, 0) or 0
    await session.execute(
        update(OperatorStats)
        .where(OperatorStats.operator_id == operator_id)
        .values(**{field: current + value})
    )
    await session.commit()


async def get_leaderboard(session: AsyncSession, limit: int = 10) -> List[OperatorStats]:
    result = await session.execute(
        select(OperatorStats)
        .options(selectinload(OperatorStats.operator))
        .order_by(desc(OperatorStats.total_completed))
        .limit(limit)
    )
    return result.scalars().all()


# ── Bot Settings ───────────────────────────────────────────────────────────────

async def get_setting(session: AsyncSession, key: str) -> Optional[str]:
    setting = await session.get(BotSettings, key)
    return setting.value if setting else None


async def set_setting(session: AsyncSession, key: str, value: str):
    setting = await session.get(BotSettings, key)
    if setting:
        setting.value = value
    else:
        setting = BotSettings(key=key, value=value)
        session.add(setting)
    await session.commit()


# ── Reminders ──────────────────────────────────────────────────────────────────

async def create_reminder(session: AsyncSession, data: dict) -> Reminder:
    r = Reminder(**data)
    session.add(r)
    await session.commit()
    return r


async def get_pending_reminders(session: AsyncSession) -> List[Reminder]:
    now = datetime.utcnow()
    result = await session.execute(
        select(Reminder).where(Reminder.remind_at <= now, Reminder.is_sent == False)
    )
    return result.scalars().all()


async def mark_reminder_sent(session: AsyncSession, reminder_id: int):
    await session.execute(
        update(Reminder).where(Reminder.id == reminder_id).values(is_sent=True)
    )
    await session.commit()


# ── Scheduled broadcasts ───────────────────────────────────────────────────────

async def create_scheduled_broadcast(session: AsyncSession, data: dict) -> ScheduledBroadcast:
    row = ScheduledBroadcast(**data)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row


async def get_scheduled_broadcast(session: AsyncSession, item_id: int) -> Optional[ScheduledBroadcast]:
    return await session.get(ScheduledBroadcast, item_id)


async def update_scheduled_broadcast(session: AsyncSession, item_id: int, values: dict) -> None:
    await session.execute(
        update(ScheduledBroadcast).where(ScheduledBroadcast.id == item_id).values(**values)
    )
    await session.commit()


async def delete_scheduled_broadcast(session: AsyncSession, item_id: int) -> bool:
    row = await session.get(ScheduledBroadcast, item_id)
    if not row:
        return False
    await session.delete(row)
    await session.commit()
    return True


async def list_scheduled_broadcasts(
    session: AsyncSession,
    status: str | None = "scheduled",
    limit: int = 50,
) -> List[ScheduledBroadcast]:
    q = select(ScheduledBroadcast).order_by(ScheduledBroadcast.scheduled_at)
    if status:
        q = q.where(ScheduledBroadcast.status == status)
    q = q.limit(limit)
    result = await session.execute(q)
    return result.scalars().all()


async def list_due_scheduled_broadcasts(
    session: AsyncSession,
    now: datetime | None = None,
) -> List[ScheduledBroadcast]:
    from datetime import timezone
    if now is None:
        now = datetime.now(timezone.utc)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    result = await session.execute(
        select(ScheduledBroadcast)
        .where(
            ScheduledBroadcast.status == "scheduled",
            ScheduledBroadcast.scheduled_at <= now,
        )
        .order_by(ScheduledBroadcast.scheduled_at)
    )
    return result.scalars().all()


async def count_broadcast_audience(
    session: AsyncSession,
    audience_type: str,
    audience_meta: dict | None = None,
) -> int:
    audience = await resolve_broadcast_audience(session, audience_type, audience_meta)
    return len(audience)


# ── Auto-assign logic ──────────────────────────────────────────────────────────

async def get_least_loaded_operator(session: AsyncSession) -> Optional[User]:
    """Возвращает оператора с наименьшим числом активных заявок."""
    operators = await get_operators(session)
    if not operators:
        return None
    
    min_op = None
    min_count = float("inf")
    for op in operators:
        result = await session.execute(
            select(func.count())
            .select_from(Application)
            .where(
                Application.operator_id == op.id,
                Application.status.notin_([
                    ApplicationStatus.COMPLETED,
                    ApplicationStatus.REJECTED,
                ])
            )
        )
        count = result.scalar()
        if count < min_count:
            min_count = count
            min_op = op
    return min_op
