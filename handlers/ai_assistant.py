from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Language
from keyboards.keyboards import back_to_main_kb
from locales.texts import t
from utils.states import AIAssistantFSM
from utils.msg_utils import thread_kw
from services.content_settings import get_ai_prompt
from services.ai.service import ask_ai, is_ai_available

router = Router()


@router.callback_query(F.data == "menu:ai")
async def ai_intro(call: CallbackQuery, state: FSMContext, lang: Language):
    await call.message.edit_text(t("ai_intro", lang), reply_markup=back_to_main_kb(lang))
    await state.set_state(AIAssistantFSM.waiting_question)
    await call.answer()


@router.message(AIAssistantFSM.waiting_question)
async def ai_answer(message: Message, state: FSMContext, db: AsyncSession, lang: Language):
    if not message.text or not message.text.strip():
        await message.answer(t("ai_intro", lang), reply_markup=back_to_main_kb(lang), **thread_kw(message))
        return

    if not await is_ai_available(db):
        await message.answer(t("ai_fallback", lang), reply_markup=back_to_main_kb(lang), **thread_kw(message))
        return

    thinking_msg = await message.answer(t("ai_thinking", lang), **thread_kw(message))
    system_prompt = await get_ai_prompt(db, lang)

    try:
        answer = await ask_ai(message.text.strip(), system_prompt, db=db)
        if not answer:
            answer = t("ai_fallback", lang)
        await thinking_msg.delete()
        await message.answer(answer, reply_markup=back_to_main_kb(lang), **thread_kw(message))
    except Exception:
        await thinking_msg.delete()
        await message.answer(
            t("ai_fallback", lang), reply_markup=back_to_main_kb(lang), **thread_kw(message),
        )
