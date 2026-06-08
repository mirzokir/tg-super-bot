from aiogram import Bot
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from database.models import Application, Language
from database.repository import get_user
from locales.texts import t
from utils.telegram_profile import telegram_profile_link


async def notify_admins_new_application(bot: Bot, db: AsyncSession, app: Application):
    """Send new application notification to all super admins in their language."""
    from aiogram.utils.keyboard import InlineKeyboardBuilder

    applicant = await get_user(db, app.user_id)
    tg_id = str(app.user_id)
    tg_profile = telegram_profile_link(applicant)
    tg_first = (applicant.telegram_first_name if applicant else None) or "—"

    for admin_id in settings.super_admin_list:
        admin = await get_user(db, admin_id)
        lang = admin.language if admin and admin.language else Language.RU
        text = t(
            "admin_new_application", lang,
            full_name=app.full_name,
            phone=app.phone,
            direction=app.direction,
            exam_date=app.exam_date or "—",
            tg_id=tg_id,
            tg_profile=tg_profile,
            tg_first=tg_first,
        )
        text += t("notify_admin_view_hint", lang, app_id=app.id)

        builder = InlineKeyboardBuilder()
        builder.button(
            text=t("notify_admin_view_btn", lang, app_id=app.id),
            callback_data=f"app:view:{app.id}",
        )
        try:
            await bot.send_message(admin_id, text, reply_markup=builder.as_markup(), parse_mode="HTML")
        except Exception as e:
            logger.warning(f"Failed to notify admin {admin_id}: {e}")


async def notify_user_status_changed(
    bot: Bot, user_id: int, app_id: int, status_text: str,
    lang: Language = Language.RU, comment: str = None,
):
    """Notify applicant about status change."""
    if comment:
        text = t("notify_user_status_with_comment", lang, app_id=app_id, status=status_text, comment=comment)
    else:
        text = t("admin_status_changed_user_app", lang, app_id=app_id, status=status_text)
    try:
        await bot.send_message(user_id, text, parse_mode="HTML")
    except Exception as e:
        logger.warning(f"Failed to notify user {user_id}: {e}")


async def notify_user_payment_confirmed(bot: Bot, user_id: int, app_id: int, lang: Language):
    """Notify applicant that payment was confirmed."""
    text = {
        Language.UZ: f"✅ Ariza #{app_id} uchun to'lovingiz tasdiqlandi! Hujjatlar ko'rib chiqilmoqda.",
        Language.RU: f"✅ Оплата по заявке #{app_id} подтверждена! Документы на рассмотрении.",
        Language.EN: f"✅ Payment for application #{app_id} confirmed! Documents are under review.",
    }
    try:
        await bot.send_message(user_id, text.get(lang, text[Language.RU]))
    except Exception as e:
        logger.warning(f"Failed to notify user {user_id}: {e}")


async def notify_exam_reminder(bot: Bot, user_id: int, exam_date: str, lang: Language):
    """Send exam reminder to applicant."""
    text = t("reminder_exam_tomorrow", lang, date=exam_date)
    try:
        await bot.send_message(user_id, text)
    except Exception as e:
        logger.warning(f"Failed to send reminder to {user_id}: {e}")


async def notify_operator_new_assignment(
    bot: Bot, operator_id: int, app_id: int, app_name: str, lang: Language = Language.UZ,
):
    """Notify operator about new assignment in their language."""
    text = t("notify_operator_assigned", lang, name=app_name, app_id=app_id)
    try:
        await bot.send_message(operator_id, text)
    except Exception as e:
        logger.warning(f"Failed to notify operator {operator_id}: {e}")
