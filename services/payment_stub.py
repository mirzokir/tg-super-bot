"""
payment_stub.py — PayMe / Click payment flow (stub, no real payment gateway).

Flow:
1. User chooses PayMe or Click.
2. Bot sends QR-code image (stored as Telegram file_id in BotSettings).
3. Bot sends step-by-step manual instructions (editable via Super Admin).
4. User pays manually and uploads receipt photo/PDF.
5. Finance Admin confirms receipt → status changes.
"""
from aiogram import Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Language
from database.repository import get_setting
from services.content_settings import get_payme_instructions, get_click_instructions
from utils.msg_utils import send_question


async def get_payment_amount(db: AsyncSession) -> int:
    from config import settings
    raw = await get_setting(db, "payment_amount")
    try:
        return int(raw)
    except (TypeError, ValueError):
        return settings.DEFAULT_PAYMENT_AMOUNT


QR_NOTICE = {
    Language.UZ: (
        "💳 <b>To'lov — {method}</b>\n\n"
        "Ariza beruvchi <b>«{method}»</b> orqali to'lashi mumkin.\n\n"
        "⚠️ <b>Ro'yxatdan o'tish to'lovlari qaytarilmaydi!</b>\n\n"
        "To'lov summasi: <b>{amount} so'm</b>\n\n"
        "QR-kodni skaner qiling yoki quyidagi qo'llanmadan foydalaning 👇"
    ),
    Language.RU: (
        "💳 <b>Оплата — {method}</b>\n\n"
        "Оплата через приложение <b>«{method}»</b>.\n\n"
        "⚠️ <b>Регистрационные взносы возврату не подлежат!</b>\n\n"
        "Сумма: <b>{amount} сум</b>\n\n"
        "Отсканируйте QR-код или следуйте инструкции 👇"
    ),
    Language.EN: (
        "💳 <b>Payment — {method}</b>\n\n"
        "Pay via the <b>«{method}»</b> app.\n\n"
        "⚠️ <b>Registration fees are non-refundable!</b>\n\n"
        "Amount: <b>{amount} UZS</b>\n\n"
        "Scan the QR code or follow the instructions below 👇"
    ),
}


async def send_payment_instructions(
    message: Message,
    state: FSMContext,
    db: AsyncSession,
    lang: Language,
    method: str,
    bot: Bot,
) -> None:
    amount = await get_payment_amount(db)
    amount_fmt = f"{amount:,}".replace(",", " ")
    method_label = "PayMe" if method == "payme" else "Click"

    notice = QR_NOTICE.get(lang, QR_NOTICE[Language.RU]).format(
        method=method_label, amount=amount_fmt
    )
    await message.answer(notice, parse_mode="HTML")

    qr_key = f"qr_{method}"
    qr_file_id = await get_setting(db, qr_key)
    if qr_file_id:
        try:
            await bot.send_photo(
                message.chat.id,
                qr_file_id,
                caption=f"📷 {method_label} QR-kod",
            )
        except Exception:
            pass

    if method == "payme":
        manual_text = await get_payme_instructions(db, lang, amount_fmt)
    else:
        manual_text = await get_click_instructions(db, lang, amount_fmt)
    await message.answer(manual_text, parse_mode="HTML")

    ask_receipt = {
        Language.UZ: "📸 To'lov chekini yuboring (rasm yoki PDF):",
        Language.RU: "📸 Загрузите чек об оплате (фото или PDF):",
        Language.EN: "📸 Please upload your payment receipt (photo or PDF):",
    }
    await send_question(
        message, state,
        text=ask_receipt.get(lang, ask_receipt[Language.RU]),
        preserve=False,
    )
