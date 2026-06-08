"""Super Admin screen strings (UZ / RU / EN) — prompts, menus, errors."""
from database.models import Language

SA_SCREEN_TEXTS = {
    # Payment amount
    "sa_pay_amount_title": {
        Language.UZ: "💰 <b>To'lov summasi</b>\n\nHozirgi summa: <code>{current} so'm</code>\n\nYangi summani kiriting (faqat raqam):",
        Language.RU: "💰 <b>Сумма оплаты</b>\n\nТекущая сумма: <code>{current} сум</code>\n\nВведите новую сумму (только цифры):",
        Language.EN: "💰 <b>Payment amount</b>\n\nCurrent: <code>{current} UZS</code>\n\nEnter new amount (digits only):",
    },
    "sa_pay_amount_invalid": {
        Language.UZ: "❌ Noto'g'ri summa. 10,000 dan 10,000,000 gacha son kiriting.",
        Language.RU: "❌ Неверная сумма. Введите число от 10,000 до 10,000,000.",
        Language.EN: "❌ Invalid amount. Enter a number between 10,000 and 10,000,000.",
    },
    "sa_pay_amount_saved": {
        Language.UZ: "✅ To'lov summasi yangilandi: <b>{amount} so'm</b>",
        Language.RU: "✅ Сумма оплаты обновлена: <b>{amount} сум</b>",
        Language.EN: "✅ Payment amount updated: <b>{amount} UZS</b>",
    },
    # Exam dates
    "sa_exam_dates_title": {
        Language.UZ: "📅 <b>Imtihon sanalari</b>\n\n{dates}\n\nO'chirish uchun sanani bosing:",
        Language.RU: "📅 <b>Даты экзаменов</b>\n\n{dates}\n\nНажмите на дату для удаления:",
        Language.EN: "📅 <b>Exam dates</b>\n\n{dates}\n\nTap a date to delete:",
    },
    "sa_exam_btn_add": {
        Language.UZ: "➕ Yangi sana qo'shish",
        Language.RU: "➕ Добавить дату",
        Language.EN: "➕ Add date",
    },
    "sa_exam_deleted": {
        Language.UZ: "✅ {date} o'chirildi",
        Language.RU: "✅ {date} удалена",
        Language.EN: "✅ {date} deleted",
    },
    "sa_exam_add_prompt": {
        Language.UZ: "📅 Yangi sanani kiriting\n\nFormat: <code>DD.MM.YYYY</code>\nMasalan: <code>20.08.2026</code>",
        Language.RU: "📅 Введите новую дату\n\nФормат: <code>DD.MM.YYYY</code>\nНапример: <code>20.08.2026</code>",
        Language.EN: "📅 Enter a new date\n\nFormat: <code>DD.MM.YYYY</code>\nExample: <code>20.08.2026</code>",
    },
    "sa_exam_format_error": {
        Language.UZ: "❌ Format noto'g'ri. Masalan: 20.08.2026",
        Language.RU: "❌ Неверный формат. Например: 20.08.2026",
        Language.EN: "❌ Invalid format. Example: 20.08.2026",
    },
    "sa_exam_added": {
        Language.UZ: "✅ Sana qo'shildi: <b>{date}</b>",
        Language.RU: "✅ Дата добавлена: <b>{date}</b>",
        Language.EN: "✅ Date added: <b>{date}</b>",
    },
    "sa_exam_btn_list": {
        Language.UZ: "📅 Sanalar ro'yxati",
        Language.RU: "📅 Список дат",
        Language.EN: "📅 Date list",
    },
    # QR
    "sa_qr_prompt": {
        Language.UZ: "📷 <b>{label} QR-kodi</b>\n\nYangi QR-kod rasmini yuboring.\nRasm Telegram file_id sifatida saqlanadi.",
        Language.RU: "📷 <b>QR-код {label}</b>\n\nОтправьте новое изображение QR-кода.\nОно сохранится как file_id Telegram.",
        Language.EN: "📷 <b>{label} QR code</b>\n\nSend a new QR code image.\nIt will be stored as a Telegram file_id.",
    },
    "sa_qr_saved": {
        Language.UZ: "✅ {label} QR-kodi yangilandi.",
        Language.RU: "✅ QR-код {label} обновлён.",
        Language.EN: "✅ {label} QR code updated.",
    },
    # Institution
    "sa_inst_title": {
        Language.UZ: "🏛 <b>Universitet sozlamalari</b>\n\n🇺🇿 {uz}\n🇷🇺 {ru}\n🇬🇧 {en}",
        Language.RU: "🏛 <b>Настройки университета</b>\n\n🇺🇿 {uz}\n🇷🇺 {ru}\n🇬🇧 {en}",
        Language.EN: "🏛 <b>Institution settings</b>\n\n🇺🇿 {uz}\n🇷🇺 {ru}\n🇬🇧 {en}",
    },
    "sa_inst_btn_name": {
        Language.UZ: "✏️ Universitet nomi",
        Language.RU: "✏️ Название университета",
        Language.EN: "✏️ University name",
    },
    "sa_inst_btn_welcome": {
        Language.UZ: "✏️ Salomlash xabari",
        Language.RU: "✏️ Приветственное сообщение",
        Language.EN: "✏️ Welcome message",
    },
    "sa_inst_pick_lang_name": {
        Language.UZ: "🏛 Universitet nomi — tilni tanlang:",
        Language.RU: "🏛 Название университета — выберите язык:",
        Language.EN: "🏛 University name — select language:",
    },
    "sa_inst_ask_name": {
        Language.UZ: "🏛 Yangi nom ({code}) kiriting:",
        Language.RU: "🏛 Введите новое название ({code}):",
        Language.EN: "🏛 Enter new name ({code}):",
    },
    "sa_inst_name_saved": {
        Language.UZ: "✅ Universitet nomi ({code}) yangilandi.",
        Language.RU: "✅ Название университета ({code}) обновлено.",
        Language.EN: "✅ University name ({code}) updated.",
    },
    "sa_inst_pick_lang_welcome": {
        Language.UZ: "👋 Salomlash xabari — tilni tanlang:\n\n<i>{{university_name}} o'rniga universitet nomi qo'yiladi</i>",
        Language.RU: "👋 Приветствие — выберите язык:\n\n<i>Вместо {{university_name}} подставится название университета</i>",
        Language.EN: "👋 Welcome message — select language:\n\n<i>{{university_name}} will be replaced with the university name</i>",
    },
    "sa_inst_ask_welcome": {
        Language.UZ: "👋 Yangi salomlash ({code}):\n\nHozirgi:\n{current}",
        Language.RU: "👋 Новое приветствие ({code}):\n\nТекущее:\n{current}",
        Language.EN: "👋 New welcome ({code}):\n\nCurrent:\n{current}",
    },
    "sa_inst_welcome_saved": {
        Language.UZ: "✅ Salomlash xabari yangilandi.",
        Language.RU: "✅ Приветственное сообщение обновлено.",
        Language.EN: "✅ Welcome message updated.",
    },
    # Contacts
    "sa_contacts_title": {
        Language.UZ: "📞 <b>Kontaktlar</b>\n\n📱 Telefon: {phone}\n📧 Email: {email}\n📍 Manzil (UZ): {addr_uz}\n🕐 Ish vaqti (UZ): {hours_uz}",
        Language.RU: "📞 <b>Контакты</b>\n\n📱 Телефон: {phone}\n📧 Email: {email}\n📍 Адрес (UZ): {addr_uz}\n🕐 Часы работы (UZ): {hours_uz}",
        Language.EN: "📞 <b>Contacts</b>\n\n📱 Phone: {phone}\n📧 Email: {email}\n📍 Address (UZ): {addr_uz}\n🕐 Hours (UZ): {hours_uz}",
    },
    "sa_cont_btn_phone": {Language.UZ: "📱 Telefon", Language.RU: "📱 Телефон", Language.EN: "📱 Phone"},
    "sa_cont_btn_email": {Language.UZ: "📧 Email", Language.RU: "📧 Email", Language.EN: "📧 Email"},
    "sa_cont_btn_address": {
        Language.UZ: "📍 Manzil (UZ/RU/EN)",
        Language.RU: "📍 Адрес (UZ/RU/EN)",
        Language.EN: "📍 Address (UZ/RU/EN)",
    },
    "sa_cont_btn_hours": {
        Language.UZ: "🕐 Ish vaqti",
        Language.RU: "🕐 Часы работы",
        Language.EN: "🕐 Working hours",
    },
    "sa_cont_pick_lang": {
        Language.UZ: "📝 {field} — tilni tanlang:",
        Language.RU: "📝 {field} — выберите язык:",
        Language.EN: "📝 {field} — select language:",
    },
    "sa_cont_ask_value": {
        Language.UZ: "📝 Yangi qiymat kiriting ({field}):",
        Language.RU: "📝 Введите новое значение ({field}):",
        Language.EN: "📝 Enter new value ({field}):",
    },
    "sa_cont_ask_value_lang": {
        Language.UZ: "📝 Yangi qiymat ({field}, {code}):",
        Language.RU: "📝 Новое значение ({field}, {code}):",
        Language.EN: "📝 New value ({field}, {code}):",
    },
    "sa_cont_saved": {
        Language.UZ: "✅ Kontakt yangilandi.",
        Language.RU: "✅ Контакт обновлён.",
        Language.EN: "✅ Contact updated.",
    },
    # FAQ
    "sa_faq_title": {
        Language.UZ: "❓ <b>FAQ boshqaruvi</b>",
        Language.RU: "❓ <b>Управление FAQ</b>",
        Language.EN: "❓ <b>FAQ management</b>",
    },
    "sa_faq_btn_add": {Language.UZ: "➕ Savol qo'shish", Language.RU: "➕ Добавить вопрос", Language.EN: "➕ Add question"},
    "sa_faq_btn_del": {Language.UZ: "🗑 Savol o'chirish", Language.RU: "🗑 Удалить вопрос", Language.EN: "🗑 Delete question"},
    "sa_faq_pick_lang": {
        Language.UZ: "❓ FAQ — tilni tanlang:",
        Language.RU: "❓ FAQ — выберите язык:",
        Language.EN: "❓ FAQ — select language:",
    },
    "sa_faq_ask_question": {
        Language.UZ: "❓ Savol matnini kiriting:",
        Language.RU: "❓ Введите текст вопроса:",
        Language.EN: "❓ Enter the question text:",
    },
    "sa_faq_ask_answer": {
        Language.UZ: "💬 Javob matnini kiriting:",
        Language.RU: "💬 Введите текст ответа:",
        Language.EN: "💬 Enter the answer text:",
    },
    "sa_faq_saved": {
        Language.UZ: "✅ FAQ qo'shildi.",
        Language.RU: "✅ FAQ добавлен.",
        Language.EN: "✅ FAQ item added.",
    },
    "sa_faq_del_pick_lang": {
        Language.UZ: "🗑 O'chirish — tilni tanlang:",
        Language.RU: "🗑 Удаление — выберите язык:",
        Language.EN: "🗑 Delete — select language:",
    },
    "sa_faq_empty": {Language.UZ: "FAQ bo'sh", Language.RU: "FAQ пуст", Language.EN: "FAQ is empty"},
    "sa_faq_del_pick_q": {
        Language.UZ: "🗑 O'chirish uchun savolni tanlang:",
        Language.RU: "🗑 Выберите вопрос для удаления:",
        Language.EN: "🗑 Select a question to delete:",
    },
  # Guide
    "sa_guide_pick_lang": {
        Language.UZ: "📋 Yo'riqnoma — tilni tanlang:",
        Language.RU: "📋 Гайд — выберите язык:",
        Language.EN: "📋 Guide — select language:",
    },
    "sa_guide_ask": {
        Language.UZ: "📋 Yangi yo'riqnoma ({code}):\n\nHozirgi:\n{current}",
        Language.RU: "📋 Новый гайд ({code}):\n\nТекущий:\n{current}",
        Language.EN: "📋 New guide ({code}):\n\nCurrent:\n{current}",
    },
    "sa_guide_saved": {
        Language.UZ: "✅ Yo'riqnoma yangilandi.",
        Language.RU: "✅ Гайд обновлён.",
        Language.EN: "✅ Guide updated.",
    },
    # Programs
    "sa_prog_title": {
        Language.UZ: "🎓 <b>Yo'nalishlar</b>\n\n{list}",
        Language.RU: "🎓 <b>Направления</b>\n\n{list}",
        Language.EN: "🎓 <b>Programs</b>\n\n{list}",
    },
    "sa_prog_empty": {Language.UZ: "Bo'sh", Language.RU: "Пусто", Language.EN: "Empty"},
    "sa_prog_btn_add": {
        Language.UZ: "➕ Yo'nalish qo'shish",
        Language.RU: "➕ Добавить направление",
        Language.EN: "➕ Add program",
    },
    "sa_prog_ask_id": {
        Language.UZ: "🎓 Yangi yo'nalish:\n\nID kiriting (masalan: <code>medicine</code>) yoki nom yuboring:",
        Language.RU: "🎓 Новое направление:\n\nВведите ID (например: <code>medicine</code>) или отправьте название:",
        Language.EN: "🎓 New program:\n\nEnter ID (e.g. <code>medicine</code>) or send a name:",
    },
    "sa_prog_ask_emoji": {
        Language.UZ: "Emoji kiriting (masalan: 💻):",
        Language.RU: "Введите emoji (например: 💻):",
        Language.EN: "Enter an emoji (e.g. 💻):",
    },
    "sa_prog_ask_names": {
        Language.UZ: "Nom kiriting (3 til, vergul bilan):\n<code>UZ nomi, RU nomi, EN nomi</code>",
        Language.RU: "Введите названия (3 языка через запятую):\n<code>UZ, RU, EN</code>",
        Language.EN: "Enter names (3 languages, comma-separated):\n<code>UZ name, RU name, EN name</code>",
    },
    "sa_prog_saved": {
        Language.UZ: "✅ Yo'nalish qo'shildi: {id}",
        Language.RU: "✅ Направление добавлено: {id}",
        Language.EN: "✅ Program added: {id}",
    },
    # Payment texts
    "sa_pt_title": {
        Language.UZ: "💳 <b>To'lov matnlari</b>\n\nPayMe qidiruv: {payme_search}\nPayMe: {payme_name}\nClick: {click_name}",
        Language.RU: "💳 <b>Тексты оплаты</b>\n\nPayMe поиск: {payme_search}\nPayMe: {payme_name}\nClick: {click_name}",
        Language.EN: "💳 <b>Payment texts</b>\n\nPayMe search: {payme_search}\nPayMe: {payme_name}\nClick: {click_name}",
    },
    "sa_pt_btn_payme_search": {
        Language.UZ: "PayMe qidiruv",
        Language.RU: "PayMe поиск",
        Language.EN: "PayMe search",
    },
    "sa_pt_btn_payme_name": {Language.UZ: "PayMe nomi", Language.RU: "PayMe имя", Language.EN: "PayMe name"},
    "sa_pt_btn_click_name": {Language.UZ: "Click nomi", Language.RU: "Click имя", Language.EN: "Click name"},
    "sa_pt_btn_payme_instr": {
        Language.UZ: "PayMe yo'riqnoma",
        Language.RU: "Инструкция PayMe",
        Language.EN: "PayMe instructions",
    },
    "sa_pt_btn_click_instr": {
        Language.UZ: "Click yo'riqnoma",
        Language.RU: "Инструкция Click",
        Language.EN: "Click instructions",
    },
    "sa_pt_ask_value": {
        Language.UZ: "📝 Yangi qiymat ({field}):",
        Language.RU: "📝 Новое значение ({field}):",
        Language.EN: "📝 New value ({field}):",
    },
    "sa_pt_saved": {Language.UZ: "✅ Saqlandi.", Language.RU: "✅ Сохранено.", Language.EN: "✅ Saved."},
    "sa_pt_payme_pick_lang": {
        Language.UZ: "PayMe yo'riqnoma — til:",
        Language.RU: "Инструкция PayMe — язык:",
        Language.EN: "PayMe instructions — language:",
    },
    "sa_pt_payme_ask": {
        Language.UZ: "PayMe yo'riqnoma ({code}).\nO'zgaruvchilar: {{merchant_search}}, {{merchant_name}}, {{amount}}",
        Language.RU: "Инструкция PayMe ({code}).\nПеременные: {{merchant_search}}, {{merchant_name}}, {{amount}}",
        Language.EN: "PayMe instructions ({code}).\nVariables: {{merchant_search}}, {{merchant_name}}, {{amount}}",
    },
    "sa_pt_payme_saved": {
        Language.UZ: "✅ PayMe yo'riqnoma yangilandi.",
        Language.RU: "✅ Инструкция PayMe обновлена.",
        Language.EN: "✅ PayMe instructions updated.",
    },
    "sa_pt_click_pick_lang": {
        Language.UZ: "Click yo'riqnoma — til:",
        Language.RU: "Инструкция Click — язык:",
        Language.EN: "Click instructions — language:",
    },
    "sa_pt_click_ask": {
        Language.UZ: "Click yo'riqnoma ({code}).\nO'zgaruvchilar: {{merchant_name}}, {{amount}}",
        Language.RU: "Инструкция Click ({code}).\nПеременные: {{merchant_name}}, {{amount}}",
        Language.EN: "Click instructions ({code}).\nVariables: {{merchant_name}}, {{amount}}",
    },
    "sa_pt_click_saved": {
        Language.UZ: "✅ Click yo'riqnoma yangilandi.",
        Language.RU: "✅ Инструкция Click обновлена.",
        Language.EN: "✅ Click instructions updated.",
    },
    # AI
    "sa_ai_title": {
        Language.UZ: "🤖 <b>AI provider</b>\n\nJoriy: <b>{current}</b>\n\n<b>API kalitlar:</b>\n{keys}\n\n.env: <code>AI_PROVIDER={env_default}</code>\n\nProvayderni tanlang:",
        Language.RU: "🤖 <b>AI-провайдер</b>\n\nТекущий: <b>{current}</b>\n\n<b>API-ключи:</b>\n{keys}\n\n.env: <code>AI_PROVIDER={env_default}</code>\n\nВыберите провайдера:",
        Language.EN: "🤖 <b>AI provider</b>\n\nCurrent: <b>{current}</b>\n\n<b>API keys:</b>\n{keys}\n\n.env: <code>AI_PROVIDER={env_default}</code>\n\nSelect a provider:",
    },
    "sa_ai_btn_prompt": {
        Language.UZ: "📝 AI prompt",
        Language.RU: "📝 AI prompt",
        Language.EN: "📝 AI prompt",
    },
    "sa_ai_btn_back_panel": {
        Language.UZ: "🔙 Super Admin",
        Language.RU: "🔙 Super Admin",
        Language.EN: "🔙 Super Admin",
    },
    "sa_ai_prompt_title": {
        Language.UZ: "🤖 <b>AI system prompt</b>\n\n<code>{preview}</code>\n\nYangi prompt yuboring. {{university_name}} ishlatishingiz mumkin.",
        Language.RU: "🤖 <b>AI system prompt</b>\n\n<code>{preview}</code>\n\nОтправьте новый prompt. Можно использовать {{university_name}}.",
        Language.EN: "🤖 <b>AI system prompt</b>\n\n<code>{preview}</code>\n\nSend a new prompt. You may use {{university_name}}.",
    },
    "sa_ai_prompt_saved": {
        Language.UZ: "✅ AI prompt yangilandi.",
        Language.RU: "✅ AI prompt обновлён.",
        Language.EN: "✅ AI prompt updated.",
    },
    "sa_ai_key_line": {
        Language.UZ: "{status} {provider} (<code>{env_hint}</code>)",
        Language.RU: "{status} {provider} (<code>{env_hint}</code>)",
        Language.EN: "{status} {provider} (<code>{env_hint}</code>)",
    },
    "sa_ai_provider_set": {
        Language.UZ: "✅ {provider}",
        Language.RU: "✅ {provider}",
        Language.EN: "✅ {provider}",
    },
    # News
    "sa_news_menu_title": {
        Language.UZ: "📰 <b>Yangiliklar boshqaruvi</b>\n\nJami: {count}",
        Language.RU: "📰 <b>Управление новостями</b>\n\nВсего: {count}",
        Language.EN: "📰 <b>News management</b>\n\nTotal: {count}",
    },
    "sa_news_btn_add": {
        Language.UZ: "➕ Yangilik qo'shish",
        Language.RU: "➕ Добавить новость",
        Language.EN: "➕ Add news",
    },
    "sa_news_ask_title": {
        Language.UZ: "📌 Sarlavha ({code}):\n\n<i>Bo'sh qoldirish: -</i>",
        Language.RU: "📌 Заголовок ({code}):\n\n<i>Пропустить: -</i>",
        Language.EN: "📌 Title ({code}):\n\n<i>Skip: -</i>",
    },
    "sa_news_ask_short": {
        Language.UZ: "📝 Qisqa tavsif ({code}):\n\n<i>Bo'sh: -</i>",
        Language.RU: "📝 Краткое описание ({code}):\n\n<i>Пропустить: -</i>",
        Language.EN: "📝 Short description ({code}):\n\n<i>Skip: -</i>",
    },
    "sa_news_ask_body": {
        Language.UZ: "📄 To'liq matn ({code}):\n\n<i>Bo'sh: -</i>",
        Language.RU: "📄 Полный текст ({code}):\n\n<i>Пропустить: -</i>",
        Language.EN: "📄 Full text ({code}):\n\n<i>Skip: -</i>",
    },
    "sa_news_body_required": {
        Language.UZ: "❌ Kamida bitta tilda to'liq matn kerak.",
        Language.RU: "❌ Нужен полный текст хотя бы на одном языке.",
        Language.EN: "❌ Full text required in at least one language.",
    },
    "sa_news_ask_attach": {
        Language.UZ: "📎 Ilova qo'shasizmi?",
        Language.RU: "📎 Добавить вложение?",
        Language.EN: "📎 Add attachment?",
    },
    "sa_news_attach_skip": {Language.UZ: "⏩ O'tkazish", Language.RU: "⏩ Пропустить", Language.EN: "⏩ Skip"},
    "sa_news_attach_photo": {Language.UZ: "🖼 Rasm", Language.RU: "🖼 Фото", Language.EN: "🖼 Photo"},
    "sa_news_attach_doc": {Language.UZ: "📄 PDF/Hujjat", Language.RU: "📄 PDF/Документ", Language.EN: "📄 PDF/Document"},
    "sa_news_attach_link": {Language.UZ: "🔗 Havola", Language.RU: "🔗 Ссылка", Language.EN: "🔗 Link"},
    "sa_news_send_attach": {
        Language.UZ: "Yuboring: {kind}",
        Language.RU: "Отправьте: {kind}",
        Language.EN: "Send: {kind}",
    },
    "sa_news_ask_link": {
        Language.UZ: "🔗 Havola URL manzilini yuboring:",
        Language.RU: "🔗 Отправьте URL ссылки:",
        Language.EN: "🔗 Send link URL:",
    },
    "sa_news_link_invalid": {
        Language.UZ: "❌ Noto'g'ri havola. http:// yoki https:// bilan boshlang.",
        Language.RU: "❌ Неверная ссылка. Должна начинаться с http:// или https://",
        Language.EN: "❌ Invalid link. Must start with http:// or https://",
    },
    "sa_news_attach_invalid": {
        Language.UZ: "❌ Rasm yoki hujjat yuboring.",
        Language.RU: "❌ Отправьте фото или документ.",
        Language.EN: "❌ Send a photo or document.",
    },
    "sa_news_confirm_opts": {
        Language.UZ: "✅ Yangilikni saqlash:\n\nTanlang:",
        Language.RU: "✅ Сохранить новость:\n\nВыберите:",
        Language.EN: "✅ Save news:\n\nChoose:",
    },
    "sa_news_opt_active": {
        Language.UZ: "✅ Faol (faqat saqlash)",
        Language.RU: "✅ Активна (только сохранить)",
        Language.EN: "✅ Active (save only)",
    },
    "sa_news_opt_hidden": {
        Language.UZ: "🚫 Yashirin",
        Language.RU: "🚫 Скрыта",
        Language.EN: "🚫 Hidden",
    },
    "sa_news_opt_pin": {
        Language.UZ: "📌 Muhim + qadash",
        Language.RU: "📌 Важная + закрепить",
        Language.EN: "📌 Important + pin",
    },
    "sa_news_opt_pin_bc": {
        Language.UZ: "📢 Muhim + foydalanuvchilarga yuborish",
        Language.RU: "📢 Важная + отправить пользователям",
        Language.EN: "📢 Important + send to users",
    },
    "sa_news_opt_schedule": {
        Language.UZ: "📅 Rejaga yangilik (broadcastsiz)",
        Language.RU: "📅 Запланировать (без рассылки)",
        Language.EN: "📅 Schedule (no broadcast)",
    },
    "sa_news_opt_schedule_bc": {
        Language.UZ: "📅 Rejaga + foydalanuvchilarga yuborish",
        Language.RU: "📅 Запланировать + рассылка",
        Language.EN: "📅 Schedule + broadcast",
    },
    "sa_news_created": {
        Language.UZ: "✅ Yangilik #{id} saqlandi.",
        Language.RU: "✅ Новость #{id} сохранена.",
        Language.EN: "✅ News #{id} saved.",
    },
    "sa_news_btn_broadcast": {
        Language.UZ: "📢 Yuborish",
        Language.RU: "📢 Отправить",
        Language.EN: "📢 Send",
    },
    "sa_news_btn_toggle": {
        Language.UZ: "🔄 Faol/Yashir",
        Language.RU: "🔄 Актив/Скрыть",
        Language.EN: "🔄 Active/Hide",
    },
    "sa_news_btn_pin": {
        Language.UZ: "📌 Qadash",
        Language.RU: "📌 Закрепить",
        Language.EN: "📌 Pin",
    },
    "sa_news_btn_delete": {
        Language.UZ: "🗑 O'chirish",
        Language.RU: "🗑 Удалить",
        Language.EN: "🗑 Delete",
    },
    "sa_news_status_active": {Language.UZ: "Holat: faol", Language.RU: "Статус: активна", Language.EN: "Status: active"},
    "sa_news_status_hidden": {Language.UZ: "Holat: yashirin", Language.RU: "Статус: скрыта", Language.EN: "Status: hidden"},
    "sa_news_pinned_yes": {Language.UZ: "📌 Qadashgan", Language.RU: "📌 Закреплена", Language.EN: "📌 Pinned"},
    "sa_news_pinned_no": {Language.UZ: "Qadashmagan", Language.RU: "Не закреплена", Language.EN: "Not pinned"},
    "sa_news_toggled": {Language.UZ: "✅ Holat o'zgartirildi", Language.RU: "✅ Статус изменён", Language.EN: "✅ Status changed"},
    "sa_news_pinned_toggle": {Language.UZ: "✅ Qadash o'zgartirildi", Language.RU: "✅ Закрепление изменено", Language.EN: "✅ Pin toggled"},
    "sa_bc_pick_type": {
        Language.UZ: "📢 <b>Qabul qiluvchilar</b>\n\nYuborish turini tanlang:",
        Language.RU: "📢 <b>Получатели</b>\n\nВыберите тип рассылки:",
        Language.EN: "📢 <b>Recipients</b>\n\nChoose broadcast type:",
    },
    "sa_bc_all": {Language.UZ: "👥 Hammaga", Language.RU: "👥 Всем пользователям", Language.EN: "👥 All users"},
    "sa_bc_group": {Language.UZ: "🎯 Guruh", Language.RU: "🎯 Группе", Language.EN: "🎯 Group"},
    "sa_bc_specific": {Language.UZ: "👤 Aniq foydalanuvchilar", Language.RU: "👤 Конкретным", Language.EN: "👤 Specific users"},
    "sa_bc_pick_group": {
        Language.UZ: "🎯 Guruh filtrini tanlang:",
        Language.RU: "🎯 Выберите фильтр группы:",
        Language.EN: "🎯 Choose group filter:",
    },
    "sa_bc_ask_ids": {
        Language.UZ: "👤 Telegram ID yoki @username (vergul bilan):\n\nMisol: <code>123456789 @user1</code>",
        Language.RU: "👤 Telegram ID или @username (через пробел/запятую):\n\nПример: <code>123456789 @user1</code>",
        Language.EN: "👤 Telegram ID or @username (comma/space separated):\n\nExample: <code>123456789 @user1</code>",
    },
    "sa_bc_no_users": {
        Language.UZ: "❌ Foydalanuvchi topilmadi.",
        Language.RU: "❌ Пользователи не найдены.",
        Language.EN: "❌ No users found.",
    },
    "sa_bc_done": {
        Language.UZ: "📢 Yuborildi!\n\n✅ {sent} | ❌ {failed} | 👥 {total}\n\nRaqam: #{bc_id}",
        Language.RU: "📢 Рассылка отправлена!\n\n✅ {sent} | ❌ {failed} | 👥 {total}\n\n№ #{bc_id}",
        Language.EN: "📢 Broadcast sent!\n\n✅ {sent} | ❌ {failed} | 👥 {total}\n\n#{bc_id}",
    },
    "sa_news_pick_category": {
        Language.UZ: "🏷 Yangilik kategoriyasini tanlang:",
        Language.RU: "🏷 Выберите категорию новости:",
        Language.EN: "🏷 Choose news category:",
    },
    "sa_news_btn_edit": {
        Language.UZ: "✏️ Tahrirlash",
        Language.RU: "✏️ Редактировать",
        Language.EN: "✏️ Edit",
    },
    "sa_news_important_yes": {Language.UZ: "⚠️ Muhim", Language.RU: "⚠️ Важная", Language.EN: "⚠️ Important"},
    "sa_news_important_no": {Language.UZ: "Oddiy", Language.RU: "Обычная", Language.EN: "Regular"},
    "sa_news_edit_menu": {
        Language.UZ: "✏️ <b>Yangilik #{id} — tahrirlash</b>\n\nMaydonni tanlang:",
        Language.RU: "✏️ <b>Новость #{id} — редактирование</b>\n\nВыберите поле:",
        Language.EN: "✏️ <b>News #{id} — edit</b>\n\nChoose a field:",
    },
    "sa_news_ed_title": {Language.UZ: "📌 Sarlavha", Language.RU: "📌 Заголовок", Language.EN: "📌 Title"},
    "sa_news_ed_short": {Language.UZ: "📝 Qisqa tavsif", Language.RU: "📝 Краткое описание", Language.EN: "📝 Short desc"},
    "sa_news_ed_body": {Language.UZ: "📄 Matn", Language.RU: "📄 Текст", Language.EN: "📄 Body"},
    "sa_news_ed_category": {Language.UZ: "🏷 Kategoriya", Language.RU: "🏷 Категория", Language.EN: "🏷 Category"},
    "sa_news_ed_attach": {Language.UZ: "📎 Ilova", Language.RU: "📎 Вложение", Language.EN: "📎 Attachment"},
    "sa_news_ed_important": {Language.UZ: "⚠️ Muhimlik", Language.RU: "⚠️ Важность", Language.EN: "⚠️ Important flag"},
    "sa_news_ed_published": {Language.UZ: "🕒 Sana", Language.RU: "🕒 Дата публикации", Language.EN: "🕒 Publish date"},
    "sa_news_ed_pick_lang": {
        Language.UZ: "Tilni tanlang:",
        Language.RU: "Выберите язык:",
        Language.EN: "Choose language:",
    },
    "sa_news_ed_current": {
        Language.UZ: "Joriy:",
        Language.RU: "Текущее:",
        Language.EN: "Current:",
    },
    "sa_news_ed_saved": {
        Language.UZ: "✅ O'zgarishlar saqlandi.",
        Language.RU: "✅ Изменения сохранены.",
        Language.EN: "✅ Changes saved.",
    },
    "sa_news_ed_ask_date": {
        Language.UZ: "🕒 Sana va vaqt (DD.MM.YYYY HH:MM):\n\nMisol: <code>15.07.2026 09:00</code>",
        Language.RU: "🕒 Дата и время (DD.MM.YYYY HH:MM):\n\nПример: <code>15.07.2026 09:00</code>",
        Language.EN: "🕒 Date and time (DD.MM.YYYY HH:MM):\n\nExample: <code>15.07.2026 09:00</code>",
    },
    "sa_news_ed_date_invalid": {
        Language.UZ: "❌ Noto'g'ri format. DD.MM.YYYY HH:MM",
        Language.RU: "❌ Неверный формат. DD.MM.YYYY HH:MM",
        Language.EN: "❌ Invalid format. DD.MM.YYYY HH:MM",
    },
    # Generic
    "sa_removed_ok": {Language.UZ: "✅ O'chirildi", Language.RU: "✅ Удалено", Language.EN: "✅ Deleted"},
    "sa_error": {Language.UZ: "❌ Xato", Language.RU: "❌ Ошибка", Language.EN: "❌ Error"},
    "sa_field_address": {Language.UZ: "Manzil", Language.RU: "Адрес", Language.EN: "Address"},
    "sa_field_hours": {Language.UZ: "Ish vaqti", Language.RU: "Часы работы", Language.EN: "Working hours"},
}
