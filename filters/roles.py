from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery
from typing import Union

from database.models import UserRole
from database.engine import AsyncSessionLocal
from database.repository import get_user
from config import settings


class RoleFilter(BaseFilter):
    def __init__(self, *roles: UserRole):
        self.roles = set(roles)

    async def __call__(self, event: Union[Message, CallbackQuery]) -> bool:
        user_id = event.from_user.id

        # Super admins from config always pass
        if user_id in settings.super_admin_list:
            return True

        async with AsyncSessionLocal() as session:
            user = await get_user(session, user_id)
            if not user or user.is_blocked:
                return False
            return user.role in self.roles


# Shortcuts
IsAdmin = RoleFilter(UserRole.ADMIN, UserRole.SUPER_ADMIN)
CanBroadcast = RoleFilter(UserRole.ADMIN, UserRole.SUPER_ADMIN)
CanManageNews = RoleFilter(UserRole.SUPER_ADMIN)
IsOperator = RoleFilter(UserRole.OPERATOR, UserRole.ADMIN, UserRole.SUPER_ADMIN)
IsSuperAdmin = RoleFilter(UserRole.SUPER_ADMIN)
IsFinance = RoleFilter(UserRole.FINANCE, UserRole.ADMIN, UserRole.SUPER_ADMIN)
IsViewer = RoleFilter(UserRole.VIEWER, UserRole.OPERATOR, UserRole.ADMIN, UserRole.SUPER_ADMIN)
