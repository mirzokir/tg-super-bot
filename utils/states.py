from aiogram.fsm.state import State, StatesGroup


class RegistrationFSM(StatesGroup):
    language          = State()
    full_name         = State()
    phone             = State()
    phone_duplicate   = State()
    age               = State()
    education         = State()
    direction         = State()

    # Passport
    passport_type       = State()
    passport_image      = State()
    passport_image_more = State()   # ask "add back side?"
    passport_number     = State()

    # Certificate — correct order: type → score/level → upload/id
    cert_type           = State()
    ielts_score         = State()
    cefr_level          = State()
    other_cert_name     = State()
    other_cert_result   = State()
    cert_input_type     = State()
    cert_image          = State()
    cert_id             = State()

    # Exam & contact
    exam_date         = State()
    contact_time      = State()
    email             = State()

    # Payment
    payment_method    = State()
    payment_receipt   = State()

    # Confirm
    confirm           = State()


class AdminFSM(StatesGroup):
    waiting_broadcast_message = State()
    waiting_broadcast_specific_ids = State()
    waiting_schedule_datetime = State()
    waiting_operator_id       = State()
    waiting_exam_result       = State()
    waiting_comment           = State()
    waiting_payment_amount    = State()
    waiting_new_role          = State()


class SuperAdminFSM(StatesGroup):
    waiting_payment_amount = State()
    waiting_exam_dates     = State()
    waiting_qr_payme       = State()
    waiting_qr_click       = State()
    waiting_role_user_id   = State()
    waiting_new_role       = State()
    # Institution & content
    waiting_univ_name_lang = State()
    waiting_univ_name      = State()
    waiting_welcome_lang     = State()
    waiting_welcome_text     = State()
    waiting_contact_field    = State()
    waiting_contact_value    = State()
    waiting_faq_lang         = State()
    waiting_faq_question     = State()
    waiting_faq_answer       = State()
    waiting_guide_lang       = State()
    waiting_guide_text       = State()
    waiting_program_id       = State()
    waiting_program_emoji      = State()
    waiting_program_names      = State()
    waiting_payme_instr_lang   = State()
    waiting_payme_instr_text   = State()
    waiting_click_instr_lang   = State()
    waiting_click_instr_text   = State()
    waiting_merchant_field     = State()
    waiting_merchant_value       = State()
    waiting_ai_prompt            = State()
    waiting_news_lang            = State()
    waiting_news_text            = State()
    # News posts CRUD
    waiting_news_title           = State()
    waiting_news_short           = State()
    waiting_news_body            = State()
    waiting_news_attachment        = State()
    waiting_news_link            = State()
    waiting_news_category        = State()
    waiting_news_edit_field        = State()
    waiting_news_edit_value        = State()
    waiting_news_specific_ids      = State()
    waiting_schedule_datetime      = State()
    waiting_team_search          = State()


class AIAssistantFSM(StatesGroup):
    waiting_question = State()


class ConsultationFSM(StatesGroup):
    choose_type = State()
    choose_date = State()
    confirm     = State()
