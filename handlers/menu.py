from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.models import Language
from database.repository import get_latest_application
from keyboards.keyboards import main_menu_kb, back_to_main_kb
from locales.texts import t, get_status_text
from services.content_settings import get_welcome, get_faq, get_guide, get_contacts
from database.repository import list_news_posts, get_news_post
from services.news_service import format_news_message, news_field

router = Router()


# ── Main menu ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:main")
async def main_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    welcome = await get_welcome(db, lang)
    await call.message.edit_text(welcome, reply_markup=main_menu_kb(lang), parse_mode="HTML")
    await call.answer()


# ── News ──────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:news")
async def show_news_list(call: CallbackQuery, db: AsyncSession, lang: Language):
    await _render_news_list(call, db, lang, category=None)


@router.callback_query(F.data.startswith("menu:news_cat:"))
async def show_news_by_category(call: CallbackQuery, db: AsyncSession, lang: Language):
    category = call.data.split(":")[2]
    await _render_news_list(call, db, lang, category=category)


async def _render_news_list(call: CallbackQuery, db: AsyncSession, lang: Language, category: str | None):
    from services.news_service import NEWS_CATEGORIES, category_button_text

    posts = await list_news_posts(
        db, active_only=True, for_user_lang=lang, category=category, limit=20,
    )
    builder = InlineKeyboardBuilder()
    cat_keys = list(NEWS_CATEGORIES.keys())
    for i in range(0, len(cat_keys), 2):
        row = [
            InlineKeyboardButton(
                text=category_button_text(cat_keys[i], lang),
                callback_data=f"menu:news_cat:{cat_keys[i]}",
            )
        ]
        if i + 1 < len(cat_keys):
            row.append(InlineKeyboardButton(
                text=category_button_text(cat_keys[i + 1], lang),
                callback_data=f"menu:news_cat:{cat_keys[i + 1]}",
            ))
        builder.row(*row)
    if category:
        builder.row(InlineKeyboardButton(
            text=t("news_all_categories", lang), callback_data="menu:news",
        ))

    if not posts:
        builder.row(InlineKeyboardButton(text=t("btn_main_menu", lang), callback_data="menu:main"))
        await call.message.edit_text(
            t("news_list_empty", lang),
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )
        await call.answer()
        return

    for p in posts[:10]:
        title = news_field(p, "title", lang)[:45] or f"#{p.id}"
        if p.is_pinned:
            title = f"📌 {title}"
        builder.row(InlineKeyboardButton(text=title, callback_data=f"usernews:{p.id}"))
    builder.row(InlineKeyboardButton(text=t("btn_main_menu", lang), callback_data="menu:main"))

    header = t("news_list_title", lang)
    if category:
        from services.news_service import category_label
        header = t("news_list_category", lang, category=category_label(category, lang))
    preview_lines = []
    for p in posts[:5]:
        title = news_field(p, "title", lang)
        if title:
            pin = "📌 " if p.is_pinned else "• "
            preview_lines.append(f"{pin}{title}")
    if preview_lines:
        header += "\n\n" + "\n".join(preview_lines)

    await call.message.edit_text(
        header,
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("usernews:"))
async def show_news_item(call: CallbackQuery, db: AsyncSession, lang: Language):
    post_id = int(call.data.split(":")[1])
    post = await get_news_post(db, post_id)
    if not post or not post.is_active:
        await call.answer("—", show_alert=True)
        return
    text = format_news_message(post, lang)
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_news", lang), callback_data="menu:news")
    builder.button(text=t("btn_main_menu", lang), callback_data="menu:main")
    builder.adjust(1)
    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


# ── FAQ ───────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:faq")
async def show_faq_menu(call: CallbackQuery, db: AsyncSession, lang: Language):
    items = await get_faq(db, lang)
    builder = InlineKeyboardBuilder()
    for i, (question, _) in enumerate(items):
        builder.button(text=question, callback_data=f"faq:{i}")
    builder.button(text=t("btn_main_menu", lang), callback_data="menu:main")
    builder.adjust(1)
    await call.message.edit_text("❓ <b>FAQ</b>", reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("faq:"))
async def show_faq_answer(call: CallbackQuery, db: AsyncSession, lang: Language):
    idx = int(call.data.split(":")[1])
    items = await get_faq(db, lang)
    if idx >= len(items):
        await call.answer("Topilmadi", show_alert=True)
        return

    question, answer = items[idx]
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ FAQ ga qaytish", callback_data="menu:faq")
    builder.button(text=t("btn_main_menu", lang), callback_data="menu:main")
    builder.adjust(1)
    await call.message.edit_text(
        f"❓ <b>{question}</b>\n\n{answer}",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await call.answer()


# ── Guide ─────────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:guide")
async def show_guide(call: CallbackQuery, db: AsyncSession, lang: Language):
    text = await get_guide(db, lang)
    await call.message.edit_text(text, reply_markup=back_to_main_kb(lang), parse_mode="HTML")
    await call.answer()


# ── Application status ────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:status")
async def show_status(call: CallbackQuery, db: AsyncSession, lang: Language, user):
    app = await get_latest_application(db, user.id)
    if not app:
        await call.message.edit_text(
            t("status_no_application", lang),
            reply_markup=back_to_main_kb(lang)
        )
        await call.answer()
        return

    status_text = get_status_text(app.status.value, lang)
    text = t(
        "status_header", lang,
        app_id=app.id,
        status=status_text,
        date=app.created_at.strftime("%d.%m.%Y %H:%M") if app.created_at else "—"
    )
    if app.admin_comment:
        text += f"\n\n💬 Izoh: {app.admin_comment}"
    if app.exam_result:
        text += f"\n\n🎓 Natija: {app.exam_result}"

    await call.message.edit_text(text, reply_markup=back_to_main_kb(lang), parse_mode="HTML")
    await call.answer()


# ── Consultation ──────────────────────────────────────────────────────────────

@router.callback_query(F.data == "menu:consultation")
async def show_consultation(call: CallbackQuery, db: AsyncSession, lang: Language):
    c = await get_contacts(db)
    address = c.get("address", {})
    hours = c.get("hours", {})
    addr = address.get(lang.value) or address.get("ru", "—")
    hrs = hours.get(lang.value) or hours.get("ru", "—")
    phone = c.get("phone", "—")
    email = c.get("email", "—")

    headers = {
        Language.UZ: "💬 <b>Konsultatsiya</b>\n\nQabul komissiyasi bilan bog'laning:\n\n",
        Language.RU: "💬 <b>Консультация</b>\n\nСвяжитесь с приёмной комиссией:\n\n",
        Language.EN: "💬 <b>Consultation</b>\n\nContact the admissions office:\n\n",
    }
    text = headers.get(lang, headers[Language.RU])
    text += f"📞 Telefon: {phone}\n📧 Email: {email}\n📍 Manzil: {addr}\n🕐 Ish vaqti: {hrs}"

    builder = InlineKeyboardBuilder()
    builder.button(text="📞 Telefon", callback_data="consult:phone")
    builder.button(text="✉️ Email", callback_data="consult:email")
    builder.button(text=t("btn_main_menu", lang), callback_data="menu:main")
    builder.adjust(2, 1)

    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "consult:phone")
async def consult_show_phone(call: CallbackQuery, db: AsyncSession, lang: Language):
    c = await get_contacts(db)
    phone = c.get("phone", "—")
    labels = {
        Language.UZ: f"📞 Telefon: {phone}",
        Language.RU: f"📞 Телефон: {phone}",
        Language.EN: f"📞 Phone: {phone}",
    }
    await call.answer(labels.get(lang, labels[Language.RU]), show_alert=True)


@router.callback_query(F.data == "consult:email")
async def consult_show_email(call: CallbackQuery, db: AsyncSession, lang: Language):
    c = await get_contacts(db)
    email = c.get("email", "—")
    labels = {
        Language.UZ: f"📧 Email: {email}",
        Language.RU: f"📧 Email: {email}",
        Language.EN: f"📧 Email: {email}",
    }
    await call.answer(labels.get(lang, labels[Language.EN]), show_alert=True)
