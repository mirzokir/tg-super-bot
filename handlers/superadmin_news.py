"""
superadmin_news.py — News posts CRUD and broadcast from Super Admin panel.
"""
import json

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database.models import Language
from database.repository import (
    create_news_post,
    delete_news_post,
    get_news_post,
    list_all_news_posts,
    update_news_post,
)
from filters.roles import IsSuperAdmin
from locales.texts import t
from services.broadcast_service import (
    execute_news_broadcast, archive_news_publication,
    build_audience_type_kb, build_group_filter_kb,
)
from services.news_service import (
    attachment_meta_from_message,
    build_news_preview,
    category_label,
    category_button_text,
    dumps_localized,
    format_news_message,
    news_field,
    NEWS_CATEGORIES,
)
from utils.admin_navigation import enter_fsm, cancel_kb
from utils.states import SuperAdminFSM

router = Router()

LANG_CODES = ["uz", "ru", "en"]


def _back_news_kb(lang: Language):
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_btn_back_settings", lang), callback_data="sa:news")
    return b.as_markup()


def _draft_lang_step(data: dict, field: str) -> str | None:
    """Return next lang code to collect for field, or None if done."""
    done = data.get(f"{field}_done", [])
    for code in LANG_CODES:
        if code not in done:
            return code
    return None


def _mark_lang_done(data: dict, field: str, code: str) -> dict:
    done = list(data.get(f"{field}_done", []))
    if code not in done:
        done.append(code)
    return {f"{field}_done": done}


async def _save_draft_field(state: FSMContext, field: str, lang_code: str, value: str):
    data = await state.get_data()
    key = f"draft_{field}"
    loc = dict(data.get(key, {"uz": "", "ru": "", "en": ""}))
    if value != "-":
        loc[lang_code] = value
    await state.update_data(**{key: loc, **_mark_lang_done(data, field, lang_code)})


# ── Main menu ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:news", IsSuperAdmin)
async def news_menu(call: CallbackQuery, state: FSMContext, db, lang: Language):
    await state.clear()
    posts = await list_all_news_posts(db, limit=30)
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_btn_add", lang), callback_data="sa:news_add")
    for p in posts[:15]:
        b.button(text=build_news_preview(p, lang), callback_data=f"sa:news_view:{p.id}")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:back")
    b.adjust(1)
    await call.message.edit_text(
        t("sa_news_menu_title", lang, count=len(posts)),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


# ── Create wizard ─────────────────────────────────────────────────────────────

@router.callback_query(F.data == "sa:news_add", IsSuperAdmin)
async def news_add_start(call: CallbackQuery, state: FSMContext, lang: Language):
    await state.clear()
    await state.update_data(
        draft_title={"uz": "", "ru": "", "en": ""},
        draft_short={"uz": "", "ru": "", "en": ""},
        draft_body={"uz": "", "ru": "", "en": ""},
        title_done=[], short_done=[], body_done=[],
    )
    await enter_fsm(state, SuperAdminFSM.waiting_news_title, "sa:news")
    await call.message.edit_text(
        t("sa_news_ask_title", lang, code="UZ"),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_news_title, IsSuperAdmin)
async def news_collect_title(message: Message, state: FSMContext, lang: Language):
    data = await state.get_data()
    code = _draft_lang_step(data, "title")
    if not code:
        return
    await _save_draft_field(state, "title", code, message.text.strip())
    data = await state.get_data()
    nxt = _draft_lang_step(data, "title")
    if nxt:
        await message.answer(t("sa_news_ask_title", lang, code=nxt.upper()))
        return
    await enter_fsm(state, SuperAdminFSM.waiting_news_short, "sa:news")
    await message.answer(t("sa_news_ask_short", lang, code="UZ"))


@router.message(SuperAdminFSM.waiting_news_short, IsSuperAdmin)
async def news_collect_short(message: Message, state: FSMContext, lang: Language):
    data = await state.get_data()
    code = _draft_lang_step(data, "short")
    if not code:
        return
    await _save_draft_field(state, "short", code, message.text.strip())
    data = await state.get_data()
    nxt = _draft_lang_step(data, "short")
    if nxt:
        await message.answer(t("sa_news_ask_short", lang, code=nxt.upper()))
        return
    await enter_fsm(state, SuperAdminFSM.waiting_news_body, "sa:news")
    await message.answer(t("sa_news_ask_body", lang, code="UZ"))


@router.message(SuperAdminFSM.waiting_news_body, IsSuperAdmin)
async def news_collect_body(message: Message, state: FSMContext, lang: Language):
    data = await state.get_data()
    code = _draft_lang_step(data, "body")
    if not code:
        return
    await _save_draft_field(state, "body", code, message.text.strip())
    data = await state.get_data()
    nxt = _draft_lang_step(data, "body")
    if nxt:
        await message.answer(t("sa_news_ask_body", lang, code=nxt.upper()))
        return
    body = data.get("draft_body", {})
    if not any((body.get(c) or "").strip() for c in LANG_CODES):
        await message.answer(t("sa_news_body_required", lang))
        return
    await enter_fsm(state, SuperAdminFSM.waiting_news_category, "sa:news")
    await _show_category_picker_msg(message, lang)


async def _show_category_picker_msg(message: Message, lang: Language):
    b = InlineKeyboardBuilder()
    for key in NEWS_CATEGORIES:
        b.button(text=category_button_text(key, lang), callback_data=f"sa:news_cat:{key}")
    b.adjust(2)
    await message.answer(t("sa_news_pick_category", lang), reply_markup=b.as_markup(), parse_mode="HTML")


@router.callback_query(SuperAdminFSM.waiting_news_category, F.data.startswith("sa:news_cat:"), IsSuperAdmin)
async def news_category_picked(call: CallbackQuery, state: FSMContext, lang: Language):
    cat = call.data.split(":")[2]
    await state.update_data(draft_category=cat)
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_attach_skip", lang), callback_data="sa:news_attach:skip")
    b.button(text=t("sa_news_attach_photo", lang), callback_data="sa:news_attach:photo")
    b.button(text=t("sa_news_attach_doc", lang), callback_data="sa:news_attach:doc")
    b.button(text=t("sa_news_attach_link", lang), callback_data="sa:news_attach:link")
    b.adjust(2, 2)
    await enter_fsm(state, SuperAdminFSM.waiting_news_attachment, "sa:news")
    await call.message.edit_text(t("sa_news_ask_attach", lang), reply_markup=b.as_markup())
    await call.answer()


@router.callback_query(SuperAdminFSM.waiting_news_attachment, F.data.startswith("sa:news_attach:"), IsSuperAdmin)
async def news_attach_choice(call: CallbackQuery, state: FSMContext, lang: Language):
    kind = call.data.split(":")[2]
    if kind == "skip":
        await state.update_data(draft_attachment_type=None, draft_attachment_meta=None)
        await _news_confirm_options(call, state, lang)
        return
    if kind == "link":
        await enter_fsm(state, SuperAdminFSM.waiting_news_link, "sa:news")
        await call.message.edit_text(
            t("sa_news_ask_link", lang),
            reply_markup=cancel_kb(lang, "sa"),
        )
        await call.answer()
        return
    await state.update_data(draft_attachment_type="document" if kind == "doc" else kind)
    await call.message.edit_text(
        t("sa_news_send_attach", lang, kind=kind),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_news_attachment, IsSuperAdmin)
async def news_attach_file(message: Message, state: FSMContext, lang: Language):
    data = await state.get_data()
    kind = data.get("draft_attachment_type")
    if kind not in ("photo", "doc", "document"):
        return
    att_type, att_meta = attachment_meta_from_message(message)
    if not att_type:
        await message.answer(t("sa_news_attach_invalid", lang))
        return
    await state.update_data(
        draft_attachment_type="document" if att_type == "document" else att_type,
        draft_attachment_meta=att_meta,
    )
    await _news_confirm_options_msg(message, state, lang)


@router.message(SuperAdminFSM.waiting_news_link, IsSuperAdmin)
async def news_attach_link(message: Message, state: FSMContext, lang: Language):
    url = message.text.strip()
    if not url.startswith("http"):
        await message.answer(t("sa_news_link_invalid", lang))
        return
    await state.update_data(
        draft_attachment_type="link",
        draft_attachment_meta=json.dumps({"url": url}, ensure_ascii=False),
    )
    await _news_confirm_options_msg(message, state, lang)


async def _news_confirm_options(call: CallbackQuery, state: FSMContext, lang: Language):
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_opt_active", lang), callback_data="sa:news_save:1:0:0")
    b.button(text=t("sa_news_opt_hidden", lang), callback_data="sa:news_save:0:0:0")
    b.button(text=t("sa_news_opt_pin", lang), callback_data="sa:news_save:1:1:0")
    b.button(text=t("sa_news_opt_pin_bc", lang), callback_data="sa:news_save:1:1:1")
    b.button(text=t("sa_news_opt_schedule", lang), callback_data="sa:news_save_sched:0")
    b.button(text=t("sa_news_opt_schedule_bc", lang), callback_data="sa:news_save_sched:1")
    b.adjust(1)
    await call.message.edit_text(
        t("sa_news_confirm_opts", lang),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


async def _news_confirm_options_msg(message: Message, state: FSMContext, lang: Language):
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_opt_active", lang), callback_data="sa:news_save:1:0:0")
    b.button(text=t("sa_news_opt_hidden", lang), callback_data="sa:news_save:0:0:0")
    b.button(text=t("sa_news_opt_pin", lang), callback_data="sa:news_save:1:1:0")
    b.button(text=t("sa_news_opt_pin_bc", lang), callback_data="sa:news_save:1:1:1")
    b.button(text=t("sa_news_opt_schedule", lang), callback_data="sa:news_save_sched:0")
    b.button(text=t("sa_news_opt_schedule_bc", lang), callback_data="sa:news_save_sched:1")
    b.adjust(1)
    await message.answer(
        t("sa_news_confirm_opts", lang),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("sa:news_save:"), IsSuperAdmin)
async def news_save(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    parts = call.data.split(":")
    is_active = parts[2] == "1"
    is_pinned = parts[3] == "1"
    do_broadcast = parts[4] == "1"
    data = await state.get_data()

    post = await create_news_post(db, {
        "title_json": dumps_localized(data.get("draft_title", {})),
        "short_desc_json": dumps_localized(data.get("draft_short", {})),
        "body_json": dumps_localized(data.get("draft_body", {})),
        "attachment_type": data.get("draft_attachment_type"),
        "attachment_meta": data.get("draft_attachment_meta"),
        "is_active": is_active,
        "is_pinned": is_pinned,
        "is_important": is_pinned,
        "category": data.get("draft_category", "general"),
        "author_id": call.from_user.id,
    })
    await state.clear()

    if do_broadcast:
        await state.update_data(broadcast_post_id=post.id)
        await _show_audience_menu(call, lang, post.id)
        return

    if is_active:
        await archive_news_publication(bot, db, post, call.from_user.id)

    await call.message.edit_text(
        t("sa_news_created", lang, id=post.id),
        reply_markup=_back_news_kb(lang),
        parse_mode="HTML",
    )
    await call.answer()


# ── View / manage post ────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("sa:news_view:"), IsSuperAdmin)
async def news_view(call: CallbackQuery, db, lang: Language):
    post_id = int(call.data.split(":")[2])
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    text = format_news_message(post, lang)
    status = t("sa_news_status_active", lang) if post.is_active else t("sa_news_status_hidden", lang)
    pin = t("sa_news_pinned_yes", lang) if post.is_pinned else t("sa_news_pinned_no", lang)
    imp = t("sa_news_important_yes", lang) if post.is_important else t("sa_news_important_no", lang)
    text = f"{text}\n\n<b>{status}</b> | {pin} | {imp}"

    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_btn_edit", lang), callback_data=f"sa:news_edit:{post_id}")
    b.button(text=t("sa_news_btn_broadcast", lang), callback_data=f"sa:news_bc:{post_id}")
    b.button(text=t("sa_news_btn_toggle", lang), callback_data=f"sa:news_toggle:{post_id}")
    b.button(text=t("sa_news_btn_pin", lang), callback_data=f"sa:news_pin:{post_id}")
    b.button(text=t("sa_news_btn_delete", lang), callback_data=f"sa:news_del:{post_id}")
    b.button(text=t("adm_btn_back", lang), callback_data="sa:news")
    b.adjust(2, 2, 1)
    await call.message.edit_text(text, reply_markup=b.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("sa:news_toggle:"), IsSuperAdmin)
async def news_toggle(call: CallbackQuery, db, lang: Language):
    post_id = int(call.data.split(":")[2])
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    await update_news_post(db, post_id, {"is_active": not post.is_active})
    await call.answer(t("sa_news_toggled", lang), show_alert=True)
    call.data = f"sa:news_view:{post_id}"
    await news_view(call, db, lang)


@router.callback_query(F.data.startswith("sa:news_pin:"), IsSuperAdmin)
async def news_pin(call: CallbackQuery, db, lang: Language):
    post_id = int(call.data.split(":")[2])
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    await update_news_post(db, post_id, {"is_pinned": not post.is_pinned})
    await call.answer(t("sa_news_pinned_toggle", lang), show_alert=True)
    call.data = f"sa:news_view:{post_id}"
    await news_view(call, db, lang)


@router.callback_query(F.data.startswith("sa:news_del:"), IsSuperAdmin)
async def news_delete(call: CallbackQuery, state: FSMContext, db, lang: Language):
    post_id = int(call.data.split(":")[2])
    ok = await delete_news_post(db, post_id)
    await call.answer(
        t("sa_removed_ok", lang) if ok else t("sa_error", lang),
        show_alert=True,
    )
    await news_menu(call, state, db, lang)


# ── Broadcast audience ────────────────────────────────────────────────────────

async def _show_audience_menu(call: CallbackQuery, lang: Language, post_id: int):
    await call.message.edit_text(
        t("sa_bc_pick_type", lang),
        reply_markup=build_audience_type_kb("sa:news_bca", str(post_id), f"sa:news_view:{post_id}", lang),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:news_bca:"), IsSuperAdmin)
async def news_broadcast_audience(call: CallbackQuery, state: FSMContext, db, bot: Bot, lang: Language):
    parts = call.data.split(":")
    post_id = int(parts[2])
    audience_type = parts[3]

    if audience_type == "group":
        await state.update_data(bc_audience_type="group", bc_audience_meta=None, bc_filter=None)
        await call.message.edit_text(
            t("sa_bc_pick_group", lang),
            reply_markup=build_group_filter_kb("sa:news_bcg", str(post_id), f"sa:news_bc:{post_id}", lang),
            parse_mode="HTML",
        )
        await call.answer()
        return

    if audience_type == "specific":
        await state.update_data(broadcast_post_id=post_id)
        await enter_fsm(state, SuperAdminFSM.waiting_news_specific_ids, f"sa:news_bc:{post_id}")
        await call.message.edit_text(
            t("adm_bc_ask_recipients", lang),
            reply_markup=cancel_kb(lang, "sa"),
            parse_mode="HTML",
        )
        await call.answer()
        return

    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    await state.update_data(
        broadcast_post_id=post_id,
        bc_audience_type="all",
        bc_audience_meta={},
    )
    from handlers.scheduled import news_show_timing
    await news_show_timing(call, state, lang, post_id)


@router.callback_query(F.data.startswith("sa:news_bc:"), IsSuperAdmin)
async def news_broadcast_start(call: CallbackQuery, lang: Language):
    post_id = int(call.data.split(":")[2])
    await _show_audience_menu(call, lang, post_id)


@router.callback_query(F.data.startswith("sa:news_bcg:"), IsSuperAdmin)
async def news_broadcast_group(call: CallbackQuery, state: FSMContext, db, lang: Language):
    parts = call.data.split(":")
    post_id = int(parts[-1])
    filt = ":".join(parts[2:-1])
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    await state.update_data(
        broadcast_post_id=post_id,
        bc_audience_type="group",
        bc_audience_meta={"filter": filt},
        bc_filter=filt,
    )
    from handlers.scheduled import news_show_timing
    await news_show_timing(call, state, lang, post_id)


@router.message(SuperAdminFSM.waiting_news_specific_ids, IsSuperAdmin)
async def news_broadcast_specific(message: Message, state: FSMContext, db, bot: Bot, lang: Language):
    from database.repository import resolve_users_from_tokens

    data = await state.get_data()
    post_id = data.get("broadcast_post_id")
    if not post_id:
        cancel_return = data.get("cancel_return", "sa:news")
        if cancel_return.startswith("sa:news_bc:"):
            post_id = int(cancel_return.split(":")[2])
    if not post_id:
        await message.answer(t("sa_error", lang))
        return

    user_ids = await resolve_users_from_tokens(db, message.text)
    if not user_ids:
        await message.answer(t("sa_bc_no_users", lang))
        return

    await state.update_data(
        bc_audience_type="specific",
        bc_audience_meta={"user_ids": user_ids},
        bc_user_ids=user_ids,
        bc_filter=None,
    )
    from services.broadcast_service import build_timing_kb
    await message.answer(
        t("bc_pick_timing", lang),
        reply_markup=build_timing_kb("sa:nbt", f"sa:news_view:{post_id}", lang),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("sa:news_save_sched:"), IsSuperAdmin)
async def news_save_scheduled(call: CallbackQuery, state: FSMContext, lang: Language):
    do_bc = call.data.split(":")[2] == "1"
    await state.update_data(
        draft_do_broadcast=do_bc,
        draft_is_pinned=False,
        draft_is_important=False,
        sched_flow="news",
        pending_news_post_id=None,
        bc_audience_type=None,
        bc_audience_meta=None,
        bc_filter=None,
        bc_user_ids=None,
        pending_scheduled_at=None,
    )
    await enter_fsm(state, SuperAdminFSM.waiting_schedule_datetime, "sa:news")
    await call.message.edit_text(
        t("sched_ask_datetime", lang),
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


# ── Edit news ─────────────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("sa:news_edit:"), IsSuperAdmin)
async def news_edit_menu(call: CallbackQuery, lang: Language):
    post_id = int(call.data.split(":")[2])
    b = InlineKeyboardBuilder()
    b.button(text=t("sa_news_ed_title", lang), callback_data=f"sa:news_edf:{post_id}:title")
    b.button(text=t("sa_news_ed_short", lang), callback_data=f"sa:news_edf:{post_id}:short")
    b.button(text=t("sa_news_ed_body", lang), callback_data=f"sa:news_edf:{post_id}:body")
    b.button(text=t("sa_news_ed_category", lang), callback_data=f"sa:news_edf:{post_id}:category")
    b.button(text=t("sa_news_ed_attach", lang), callback_data=f"sa:news_edf:{post_id}:attach")
    b.button(text=t("sa_news_ed_important", lang), callback_data=f"sa:news_edf:{post_id}:important")
    b.button(text=t("sa_news_ed_published", lang), callback_data=f"sa:news_edf:{post_id}:published")
    b.button(text=t("adm_btn_back", lang), callback_data=f"sa:news_view:{post_id}")
    b.adjust(2, 2, 2, 1)
    await call.message.edit_text(
        t("sa_news_edit_menu", lang, id=post_id),
        reply_markup=b.as_markup(),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:news_edf:"), IsSuperAdmin)
async def news_edit_field(call: CallbackQuery, state: FSMContext, db, lang: Language):
    parts = call.data.split(":")
    post_id = int(parts[2])
    field = parts[3]
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return

    if field == "category":
        b = InlineKeyboardBuilder()
        for key in NEWS_CATEGORIES:
            b.button(
                text=category_button_text(key, lang),
                callback_data=f"sa:news_edc:{post_id}:{key}",
            )
        b.button(text=t("adm_btn_back", lang), callback_data=f"sa:news_edit:{post_id}")
        b.adjust(2)
        await call.message.edit_text(t("sa_news_pick_category", lang), reply_markup=b.as_markup())
        await call.answer()
        return

    if field == "important":
        await update_news_post(db, post_id, {"is_important": not post.is_important})
        await call.answer(t("sa_news_ed_saved", lang), show_alert=True)
        call.data = f"sa:news_view:{post_id}"
        await news_view(call, db, lang)
        return

    if field in ("title", "short", "body"):
        b = InlineKeyboardBuilder()
        for label, code in [("🇺🇿 UZ", "uz"), ("🇷🇺 RU", "ru"), ("🇬🇧 EN", "en")]:
            b.button(text=label, callback_data=f"sa:news_edl:{post_id}:{field}:{code}")
        b.button(text=t("adm_btn_back", lang), callback_data=f"sa:news_edit:{post_id}")
        b.adjust(3, 1)
        await call.message.edit_text(t("sa_news_ed_pick_lang", lang), reply_markup=b.as_markup())
        await call.answer()
        return

    if field == "attach":
        await state.update_data(edit_post_id=post_id, edit_field="attach")
        b = InlineKeyboardBuilder()
        b.button(text=t("sa_news_attach_skip", lang), callback_data=f"sa:news_eda:{post_id}:clear")
        b.button(text=t("sa_news_attach_photo", lang), callback_data=f"sa:news_eda:{post_id}:photo")
        b.button(text=t("sa_news_attach_doc", lang), callback_data=f"sa:news_eda:{post_id}:doc")
        b.button(text=t("sa_news_attach_link", lang), callback_data=f"sa:news_eda:{post_id}:link")
        b.adjust(2, 2)
        await call.message.edit_text(t("sa_news_ask_attach", lang), reply_markup=b.as_markup())
        await call.answer()
        return

    if field == "published":
        await state.update_data(edit_post_id=post_id, edit_field="published")
        await enter_fsm(state, SuperAdminFSM.waiting_news_edit_value, f"sa:news_edit:{post_id}")
        await call.message.edit_text(
            t("sa_news_ed_ask_date", lang),
            reply_markup=cancel_kb(lang, "sa"),
            parse_mode="HTML",
        )
        await call.answer()


@router.callback_query(F.data.startswith("sa:news_edc:"), IsSuperAdmin)
async def news_edit_category_save(call: CallbackQuery, db, lang: Language):
    parts = call.data.split(":")
    post_id = int(parts[2])
    cat = parts[3]
    await update_news_post(db, post_id, {"category": cat})
    await call.answer(t("sa_news_ed_saved", lang), show_alert=True)
    call.data = f"sa:news_view:{post_id}"
    await news_view(call, db, lang)


@router.callback_query(F.data.startswith("sa:news_edl:"), IsSuperAdmin)
async def news_edit_lang_picked(call: CallbackQuery, state: FSMContext, db, lang: Language):
    parts = call.data.split(":")
    post_id, field, code = int(parts[2]), parts[3], parts[4]
    post = await get_news_post(db, post_id)
    if not post:
        await call.answer(t("sa_error", lang), show_alert=True)
        return
    nf = "short_desc" if field == "short" else field
    current = news_field(post, nf, Language(code))
    await state.update_data(edit_post_id=post_id, edit_field=field, edit_lang=code)
    await enter_fsm(state, SuperAdminFSM.waiting_news_edit_value, f"sa:news_edit:{post_id}")
    ask_key = {"title": "sa_news_ask_title", "short": "sa_news_ask_short", "body": "sa_news_ask_body"}[field]
    await call.message.edit_text(
        t(ask_key, lang, code=code.upper()) + f"\n\n<i>{t('sa_news_ed_current', lang)}</i>\n{current or '—'}",
        reply_markup=cancel_kb(lang, "sa"),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("sa:news_eda:"), IsSuperAdmin)
async def news_edit_attach_choice(call: CallbackQuery, state: FSMContext, db, lang: Language):
    parts = call.data.split(":")
    post_id = int(parts[2])
    kind = parts[3]
    if kind == "clear":
        await update_news_post(db, post_id, {"attachment_type": None, "attachment_meta": None})
        await call.answer(t("sa_news_ed_saved", lang), show_alert=True)
        call.data = f"sa:news_view:{post_id}"
        await news_view(call, db, lang)
        return
    if kind == "link":
        await state.update_data(edit_post_id=post_id, edit_attach=kind)
        await enter_fsm(state, SuperAdminFSM.waiting_news_edit_value, f"sa:news_edit:{post_id}")
        await call.message.edit_text(t("sa_news_ask_link", lang), reply_markup=cancel_kb(lang, "sa"))
        await call.answer()
        return
    await state.update_data(edit_post_id=post_id, edit_attach=kind)
    await enter_fsm(state, SuperAdminFSM.waiting_news_edit_value, f"sa:news_edit:{post_id}")
    await call.message.edit_text(
        t("sa_news_send_attach", lang, kind=kind),
        reply_markup=cancel_kb(lang, "sa"),
    )
    await call.answer()


@router.message(SuperAdminFSM.waiting_news_edit_value, IsSuperAdmin)
async def news_edit_value_save(message: Message, state: FSMContext, db, lang: Language):
    from datetime import datetime

    data = await state.get_data()
    post_id = data.get("edit_post_id")
    if not post_id:
        await message.answer(t("sa_error", lang))
        return

    field = data.get("edit_field")
    attach_kind = data.get("edit_attach")

    if attach_kind == "link":
        url = message.text.strip()
        if not url.startswith("http"):
            await message.answer(t("sa_news_link_invalid", lang))
            return
        await update_news_post(db, post_id, {
            "attachment_type": "link",
            "attachment_meta": json.dumps({"url": url}, ensure_ascii=False),
        })
    elif attach_kind in ("photo", "doc", "document"):
        att_type, att_meta = attachment_meta_from_message(message)
        if not att_type:
            await message.answer(t("sa_news_attach_invalid", lang))
            return
        await update_news_post(db, post_id, {
            "attachment_type": "document" if att_type == "document" else att_type,
            "attachment_meta": att_meta,
        })
    elif field == "published":
        try:
            dt = datetime.strptime(message.text.strip(), "%d.%m.%Y %H:%M")
            await update_news_post(db, post_id, {"published_at": dt})
        except ValueError:
            await message.answer(t("sa_news_ed_date_invalid", lang))
            return
    elif field in ("title", "short", "body"):
        post = await get_news_post(db, post_id)
        if not post:
            await message.answer(t("sa_error", lang))
            return
        json_col = {"title": "title_json", "short": "short_desc_json", "body": "body_json"}[field]
        loc = json.loads(getattr(post, json_col) or dumps_localized({}))
        code = data.get("edit_lang", "ru")
        if message.text.strip() != "-":
            loc[code] = message.text.strip()
        await update_news_post(db, post_id, {json_col: dumps_localized(loc)})

    await state.clear()
    await message.answer(
        t("sa_news_ed_saved", lang),
        reply_markup=_back_news_kb(lang),
    )


# ── Acknowledgment callback ───────────────────────────────────────────────────

@router.callback_query(F.data.startswith("bcack:"))
async def broadcast_ack(call: CallbackQuery, db):
    from datetime import datetime, timezone
    from database.repository import update_broadcast_recipient, get_broadcast_recipients

    bc_id = int(call.data.split(":")[1])
    recipients = await get_broadcast_recipients(db, bc_id)
    rec = next((r for r in recipients if r.user_id == call.from_user.id), None)
    if rec and not rec.acknowledged_at:
        await update_broadcast_recipient(db, rec.id, {
            "acknowledged_at": datetime.now(timezone.utc),
        })
    labels = {
        Language.UZ: "✅ Qabul qilindi",
        Language.RU: "✅ Принято",
        Language.EN: "✅ Acknowledged",
    }
    lang = Language.RU
    await call.answer(labels.get(lang, "✅"), show_alert=False)
