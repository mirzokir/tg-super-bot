"""Stats visibility helper — enforces stats_visible_to BotSettings."""

from database.models import UserRole
from config import settings


ROLE_LEVEL = {
    UserRole.APPLICANT: 0,
    UserRole.VIEWER: 1,
    UserRole.OPERATOR: 2,
    UserRole.FINANCE: 2,
    UserRole.ADMIN: 3,
    UserRole.SUPER_ADMIN: 4,
}

VISIBILITY_LEVEL = {
    "all": 0,
    "operator": 2,
    "admin": 3,
    "super_admin": 4,
}


def can_view_stats(user_id: int, user_role: UserRole | None, visibility: str) -> bool:
    if user_id in settings.super_admin_list:
        return True
    if not user_role:
        return False
    required = VISIBILITY_LEVEL.get(visibility or "admin", 3)
    return ROLE_LEVEL.get(user_role, 0) >= required
