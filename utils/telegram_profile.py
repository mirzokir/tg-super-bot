"""Format Telegram profile fields for cards and exports."""
from database.models import User


def telegram_username_display(user: User | None) -> str:
    if not user or not user.username:
        return "—"
    return f"@{user.username}"


def telegram_profile_link(user: User | None) -> str:
    if not user:
        return "—"
    if user.username:
        return f'<a href="https://t.me/{user.username}">@{user.username}</a>'
    return "—"


def telegram_profile_block_html(user: User | None) -> str:
    """HTML block for group/admin cards (UZ/RU bilingual labels)."""
    if not user:
        return (
            "🆔 <b>Telegram ID:</b> —\n"
            "👤 <b>Username:</b> —\n"
            "📛 <b>TG ism / Имя:</b> —\n"
            "📛 <b>TG familiya / Фамилия:</b> —\n"
        )
    first = user.telegram_first_name or "—"
    last = user.telegram_last_name or "—"
    return (
        f"🆔 <b>Telegram ID:</b> <code>{user.id}</code>\n"
        f"👤 <b>Username:</b> {telegram_profile_link(user)}\n"
        f"📛 <b>TG ism / Имя:</b> {first}\n"
        f"📛 <b>TG familiya / Фамилия:</b> {last}\n"
    )


def telegram_row_for_sheets(user: User | None) -> list:
    """Values for Google Sheets columns: id, username, first, last."""
    if not user:
        return ["", "", "", ""]
    return [
        str(user.id),
        telegram_username_display(user) if user.username else "",
        user.telegram_first_name or "",
        user.telegram_last_name or "",
    ]
