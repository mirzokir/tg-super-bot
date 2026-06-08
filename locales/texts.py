from database.models import Language

TEXTS = {
    # ── Language select ──────────────────────────────────────────────────────
    "choose_language": {
        Language.UZ: "🌐 Tilni tanlang:",
        Language.RU: "🌐 Выберите язык:",
        Language.EN: "🌐 Choose your language:",
    },

    # ── Welcome ───────────────────────────────────────────────────────────────
    "welcome": {
        Language.UZ: (
            "👋 Assalomu alaykum!\n\n"
            "Siz <b>Toshkent shahridagi Amity Universiteti</b>ning rasmiy "
            "Telegram botiga xush kelibsiz.\n\n"
            "Quyidagi bo'limlardan birini tanlang:"
        ),
        Language.RU: (
            "👋 Добро пожаловать!\n\n"
            "Вы находитесь в официальном Telegram-боте "
            "<b>Amity University Tashkent</b>.\n\n"
            "Выберите один из разделов:"
        ),
        Language.EN: (
            "👋 Welcome!\n\n"
            "You are in the official Telegram bot of "
            "<b>Amity University Tashkent</b>.\n\n"
            "Please choose a section:"
        ),
    },

    # ── Main menu ─────────────────────────────────────────────────────────────
    "btn_register":       {Language.UZ: "📝 Ro'yxatdan o'tish",      Language.RU: "📝 Подать заявку",         Language.EN: "📝 Apply Now"},
    "btn_faq":            {Language.UZ: "❓ FAQ",                      Language.RU: "❓ FAQ",                   Language.EN: "❓ FAQ"},
    "btn_guide":          {Language.UZ: "📋 Hujjat topshirish yo'riqnomasi", Language.RU: "📋 Гайд по документам", Language.EN: "📋 Document Guide"},
    "btn_news":           {Language.UZ: "📰 Yangiliklar",                   Language.RU: "📰 Новости",              Language.EN: "📰 News"},
    "btn_status":         {Language.UZ: "📊 Arizam holati",           Language.RU: "📊 Статус заявки",         Language.EN: "📊 Application Status"},
    "btn_consultation":   {Language.UZ: "💬 Konsultatsiya",           Language.RU: "💬 Консультация",           Language.EN: "💬 Consultation"},
    "btn_ai_help":        {Language.UZ: "🤖 AI yordam",               Language.RU: "🤖 AI-помощник",           Language.EN: "🤖 AI Assistant"},
    "btn_back":           {Language.UZ: "⬅️ Orqaga",                  Language.RU: "⬅️ Назад",                  Language.EN: "⬅️ Back"},
    "btn_step_back":      {Language.UZ: "⬅️ Orqaga qadam",            Language.RU: "⬅️ Шаг назад",              Language.EN: "⬅️ Step back"},
    "btn_back_to_summary": {
        Language.UZ: "↩️ Tasdiqlashga qaytish",
        Language.RU: "↩️ Вернуться к сводке",
        Language.EN: "↩️ Back to summary",
    },
    "btn_cancel":         {Language.UZ: "❌ Bekor qilish",            Language.RU: "❌ Отмена",                 Language.EN: "❌ Cancel"},
    "btn_skip":           {Language.UZ: "⏩ O'tkazib yuborish",       Language.RU: "⏩ Пропустить",             Language.EN: "⏩ Skip"},
    "btn_main_menu":      {Language.UZ: "🏠 Asosiy menyu",            Language.RU: "🏠 Главное меню",           Language.EN: "🏠 Main Menu"},

    # ── News ──────────────────────────────────────────────────────────────────
    "news_list_title": {
        Language.UZ: "📰 <b>So'nggi yangiliklar</b>\n\nRo'yxatdan tanlang:",
        Language.RU: "📰 <b>Актуальные новости</b>\n\nВыберите из списка:",
        Language.EN: "📰 <b>Latest news</b>\n\nSelect from the list:",
    },
    "news_list_empty": {
        Language.UZ: "📰 Hozircha yangiliklar yo'q.",
        Language.RU: "📰 Пока нет новостей.",
        Language.EN: "📰 No news yet.",
    },
    "news_list_category": {
        Language.UZ: "📰 <b>{category}</b>\n\nRo'yxatdan tanlang:",
        Language.RU: "📰 <b>{category}</b>\n\nВыберите из списка:",
        Language.EN: "📰 <b>{category}</b>\n\nSelect from the list:",
    },
    "news_all_categories": {
        Language.UZ: "📂 Barcha kategoriyalar",
        Language.RU: "📂 Все категории",
        Language.EN: "📂 All categories",
    },

    # ── Registration steps ────────────────────────────────────────────────────
    "ask_full_name": {
        Language.UZ: "👤 Ism va familiyangizni kiriting\n\n📌 Format: <code>Ism Familiya</code>\n✅ Misol: <code>Ali Valiyev</code>",
        Language.RU: "👤 Введите ваше имя и фамилию\n\n📌 Формат: <code>Имя Фамилия</code>\n✅ Пример: <code>Ali Valiyev</code>",
        Language.EN: "👤 Enter your full name\n\n📌 Format: <code>First Last</code>\n✅ Example: <code>Ali Valiyev</code>",
    },
    "invalid_full_name": {
        Language.UZ: "❌ Noto'g'ri format. Faqat harflar va kamida 2 ta so'z kiriting.",
        Language.RU: "❌ Неверный формат. Введите только буквы, минимум 2 слова.",
        Language.EN: "❌ Invalid format. Use letters only, at least 2 words.",
    },
    "ask_phone": {
        Language.UZ: "📱 Telefon raqamingizni yuboring\n\n📌 Format: <code>+998901234567</code>",
        Language.RU: "📱 Отправьте ваш номер телефона\n\n📌 Формат: <code>+998901234567</code>",
        Language.EN: "📱 Send your phone number\n\n📌 Format: <code>+998901234567</code>",
    },
    "btn_share_phone": {
        Language.UZ: "📲 Raqamni yuborish",
        Language.RU: "📲 Отправить номер",
        Language.EN: "📲 Share Phone Number",
    },
    "invalid_phone": {
        Language.UZ: "❌ Noto'g'ri raqam. Format: +998XXXXXXXXX",
        Language.RU: "❌ Неверный номер. Формат: +998XXXXXXXXX",
        Language.EN: "❌ Invalid number. Format: +998XXXXXXXXX",
    },
    "duplicate_phone": {
        Language.UZ: "⚠️ Bu telefon raqami bilan allaqachon ariza topshirilgan. Davom etasizmi?",
        Language.RU: "⚠️ С этим номером уже есть заявка. Продолжить всё равно?",
        Language.EN: "⚠️ An application with this phone number already exists. Continue anyway?",
    },
    "ask_age": {
        Language.UZ: "🎂 Yoshingizni kiriting\n\n📌 Format: <code>20</code>\n✅ 16 dan 35 gacha",
        Language.RU: "🎂 Введите ваш возраст\n\n📌 Формат: <code>20</code>\n✅ От 16 до 35",
        Language.EN: "🎂 Enter your age\n\n📌 Format: <code>20</code>\n✅ Between 16 and 35",
    },
    "invalid_age": {
        Language.UZ: "❌ Yosh 16 va 35 orasida bo'lishi kerak.",
        Language.RU: "❌ Возраст должен быть от 16 до 35 лет.",
        Language.EN: "❌ Age must be between 16 and 35.",
    },
    "ask_education": {
        Language.UZ: "🎓 Ta'lim holatingizni tanlang:",
        Language.RU: "🎓 Выберите ваш уровень образования:",
        Language.EN: "🎓 Select your education level:",
    },
    "edu_school":     {Language.UZ: "🏫 Maktab o'quvchisi",  Language.RU: "🏫 Школьник",         Language.EN: "🏫 School Student"},
    "edu_lyceum":     {Language.UZ: "🏛 Litsey / kollej",    Language.RU: "🏛 Лицей / колледж",   Language.EN: "🏛 Lyceum / College"},
    "edu_university": {Language.UZ: "🎓 Universitet",         Language.RU: "🎓 Университет",       Language.EN: "🎓 University"},
    "edu_working":    {Language.UZ: "💼 Ishlayman",           Language.RU: "💼 Работаю",           Language.EN: "💼 Working"},
    "edu_other":      {Language.UZ: "📌 Boshqa",              Language.RU: "📌 Другое",             Language.EN: "📌 Other"},

    "ask_direction": {
        Language.UZ: "🎯 Qaysi yo'nalishga qiziqasiz?",
        Language.RU: "🎯 Какое направление вас интересует?",
        Language.EN: "🎯 Which direction are you interested in?",
    },

    # ── Passport ──────────────────────────────────────────────────────────────
    "ask_passport_type": {
        Language.UZ: "🪪 Pasport ma'lumotini qanday yubormoqchisiz?",
        Language.RU: "🪪 Как вы хотите отправить данные паспорта?",
        Language.EN: "🪪 How would you like to send your passport data?",
    },
    "btn_passport_image":  {Language.UZ: "📷 Rasm yuklash",   Language.RU: "📷 Загрузить фото",   Language.EN: "📷 Upload Photo"},
    "btn_passport_number": {Language.UZ: "🔢 Raqam kiritish", Language.RU: "🔢 Ввести номер",     Language.EN: "🔢 Enter Number"},
    "ask_passport_image": {
        Language.UZ: "📷 Pasport rasmini yuklang\n\n📌 Format: jpg / png\n📌 Hajmi: 5MB gacha",
        Language.RU: "📷 Загрузите фото паспорта\n\n📌 Формат: jpg / png\n📌 Размер: до 5МБ",
        Language.EN: "📷 Upload a photo of your passport\n\n📌 Format: jpg / png\n📌 Max size: 5MB",
    },
    "invalid_file_type": {
        Language.UZ: "❌ Faqat jpg yoki png formatdagi fayl yuboring.",
        Language.RU: "❌ Загрузите файл в формате jpg или png.",
        Language.EN: "❌ Please upload a jpg or png file.",
    },
    "invalid_file_size": {
        Language.UZ: "❌ Fayl hajmi 5MB dan oshmasligi kerak.",
        Language.RU: "❌ Размер файла не должен превышать 5МБ.",
        Language.EN: "❌ File size must not exceed 5MB.",
    },
    "ask_passport_number": {
        Language.UZ: "🔢 Pasport seriya va raqamini kiriting\n\n📌 Format: <code>AA1234567</code>",
        Language.RU: "🔢 Введите серию и номер паспорта\n\n📌 Формат: <code>AA1234567</code>",
        Language.EN: "🔢 Enter your passport series and number\n\n📌 Format: <code>AA1234567</code>",
    },
    "invalid_passport_number": {
        Language.UZ: "❌ Noto'g'ri format. Masalan: AA1234567",
        Language.RU: "❌ Неверный формат. Например: AA1234567",
        Language.EN: "❌ Invalid format. Example: AA1234567",
    },

    # ── Certificate ───────────────────────────────────────────────────────────
    "ask_cert_type": {
        Language.UZ: "📜 Ingliz tili sertifikatingiz bormi?",
        Language.RU: "📜 Есть ли у вас сертификат по английскому языку?",
        Language.EN: "📜 Do you have an English language certificate?",
    },
    "btn_cert_none": {Language.UZ: "❌ Yo'q", Language.RU: "❌ Нет", Language.EN: "❌ No"},
    "ask_ielts_score": {
        Language.UZ: "📊 IELTS balingizni kiriting\n\n📌 Masalan: <code>6.5</code>",
        Language.RU: "📊 Введите ваш балл IELTS\n\n📌 Например: <code>6.5</code>",
        Language.EN: "📊 Enter your IELTS score\n\n📌 Example: <code>6.5</code>",
    },
    "invalid_ielts": {
        Language.UZ: "❌ Noto'g'ri ball. 0.0 dan 9.0 gacha, qadam 0.5",
        Language.RU: "❌ Неверный балл. От 0.0 до 9.0, шаг 0.5",
        Language.EN: "❌ Invalid score. From 0.0 to 9.0, step 0.5",
    },
    "ask_cefr_level": {
        Language.UZ: "📊 CEFR darajangizni tanlang:",
        Language.RU: "📊 Выберите ваш уровень CEFR:",
        Language.EN: "📊 Select your CEFR level:",
    },
    "ask_other_cert_name": {
        Language.UZ: "📜 Qaysi sertifikat ekanini yozing\n\n✅ Masalan: TOEFL, Duolingo, Cambridge",
        Language.RU: "📜 Напишите название сертификата\n\n✅ Например: TOEFL, Duolingo, Cambridge",
        Language.EN: "📜 Write the certificate name\n\n✅ E.g.: TOEFL, Duolingo, Cambridge",
    },
    "ask_other_cert_result": {
        Language.UZ: "📊 Natijangizni kiriting\n\n✅ Masalan: 95 (TOEFL) yoki 120 (Duolingo)",
        Language.RU: "📊 Введите ваш результат\n\n✅ Например: 95 (TOEFL) или 120 (Duolingo)",
        Language.EN: "📊 Enter your result\n\n✅ E.g.: 95 (TOEFL) or 120 (Duolingo)",
    },
    "ask_cert_input_type": {
        Language.UZ: "📎 Sertifikatni qanday yubormoqchisiz?",
        Language.RU: "📎 Как вы хотите отправить сертификат?",
        Language.EN: "📎 How would you like to send your certificate?",
    },
    "btn_cert_image": {Language.UZ: "📷 Rasm",    Language.RU: "📷 Фото",    Language.EN: "📷 Photo"},
    "btn_cert_id":    {Language.UZ: "🔢 ID raqam", Language.RU: "🔢 ID номер", Language.EN: "🔢 ID Number"},
    "ask_cert_image": {
        Language.UZ: "📷 Sertifikat rasmini yuklang\n\n📌 Format: jpg / png | Max: 5MB",
        Language.RU: "📷 Загрузите фото сертификата\n\n📌 Формат: jpg / png | Макс: 5МБ",
        Language.EN: "📷 Upload your certificate photo\n\n📌 Format: jpg / png | Max: 5MB",
    },
    "ask_cert_id": {
        Language.UZ: "🔢 Sertifikat ID raqamini kiriting",
        Language.RU: "🔢 Введите ID номер сертификата",
        Language.EN: "🔢 Enter the certificate ID number",
    },
    "invalid_cert_id": {
        Language.UZ: "❌ Noto'g'ri format. Faqat harflar va raqamlar (5-25 belgi).",
        Language.RU: "❌ Неверный формат. Только буквы и цифры (5-25 символов).",
        Language.EN: "❌ Invalid format. Letters and digits only (5-25 characters).",
    },

    # ── Exam date ─────────────────────────────────────────────────────────────
    "ask_exam_date": {
        Language.UZ: "📅 Imtihon kunini tanlang:",
        Language.RU: "📅 Выберите дату вступительного экзамена:",
        Language.EN: "📅 Select the exam date:",
    },

    # ── Contact time ──────────────────────────────────────────────────────────
    "ask_contact_time": {
        Language.UZ: "🕐 Siz bilan bog'lanish uchun qulay vaqtni yozing\n\n✅ Masalan: 09:00 - 10:00",
        Language.RU: "🕐 Укажите удобное время для связи\n\n✅ Например: 09:00 - 10:00",
        Language.EN: "🕐 Enter a convenient time to contact you\n\n✅ Example: 09:00 - 10:00",
    },

    # ── Email ─────────────────────────────────────────────────────────────────
    "ask_email": {
        Language.UZ: "📧 Elektron pochtangizni kiriting\n\n📌 Masalan: <code>ali@mail.com</code>",
        Language.RU: "📧 Введите ваш email\n\n📌 Например: <code>ali@mail.com</code>",
        Language.EN: "📧 Enter your email address\n\n📌 Example: <code>ali@mail.com</code>",
    },
    "invalid_email": {
        Language.UZ: "❌ Noto'g'ri email formati. Qayta kiriting.",
        Language.RU: "❌ Неверный формат email. Введите заново.",
        Language.EN: "❌ Invalid email format. Please try again.",
    },

    # ── Edit fields picker ────────────────────────────────────────────────────
    "choose_field_to_edit": {
        Language.UZ: "✏️ Qaysi ma'lumotni o'zgartirmoqchisiz?",
        Language.RU: "✏️ Что вы хотите изменить?",
        Language.EN: "✏️ Which field would you like to change?",
    },
    "edit_field_full_name":   {Language.UZ: "👤 Ism va familiya",              Language.RU: "👤 Имя и фамилия",              Language.EN: "👤 Full name"},
    "edit_field_phone":       {Language.UZ: "📱 Telefon",                       Language.RU: "📱 Телефон",                     Language.EN: "📱 Phone"},
    "edit_field_age":         {Language.UZ: "🎂 Yosh",                          Language.RU: "🎂 Возраст",                     Language.EN: "🎂 Age"},
    "edit_field_education":   {Language.UZ: "🎓 Ta'lim",                        Language.RU: "🎓 Образование",                 Language.EN: "🎓 Education"},
    "edit_field_direction":   {Language.UZ: "🎯 Yo'nalish",                     Language.RU: "🎯 Направление",                 Language.EN: "🎯 Direction"},
    "edit_field_passport":    {Language.UZ: "🪪 Pasport",                       Language.RU: "🪪 Паспорт",                     Language.EN: "🪪 Passport"},
    "edit_field_cert":        {Language.UZ: "📜 Sertifikat turi",              Language.RU: "📜 Сертификат (тип)",           Language.EN: "📜 Certificate type"},
    "edit_field_ielts":       {Language.UZ: "📊 IELTS ball",                    Language.RU: "📊 IELTS score",                 Language.EN: "📊 IELTS score"},
    "edit_field_cefr":        {Language.UZ: "📊 CEFR daraja",                   Language.RU: "📊 CEFR level",                  Language.EN: "📊 CEFR level"},
    "edit_field_other_cert":  {Language.UZ: "📜 Boshqa sertifikat",            Language.RU: "📜 Другой сертификат",           Language.EN: "📜 Other certificate"},
    "edit_field_cert_id":     {Language.UZ: "🔢 Certificate ID",              Language.RU: "🔢 Certificate ID",              Language.EN: "🔢 Certificate ID"},
    "edit_field_cert_image":  {Language.UZ: "📷 Sertifikat rasmi",            Language.RU: "📷 Фото сертификата",           Language.EN: "📷 Certificate photo"},
    "edit_field_exam_date":   {Language.UZ: "📅 Imtihon sanasi",                Language.RU: "📅 Дата экзамена",               Language.EN: "📅 Exam date"},
    "edit_field_contact_time": {Language.UZ: "🕐 Bog'lanish vaqti",           Language.RU: "🕐 Время связи",                 Language.EN: "🕐 Contact time"},
    "edit_field_email":       {Language.UZ: "📧 Email",                         Language.RU: "📧 Email",                       Language.EN: "📧 Email"},
    "edit_field_payment":     {Language.UZ: "💳 To'lov usuli",                  Language.RU: "💳 Способ оплаты",               Language.EN: "💳 Payment method"},
    "edit_field_receipt":     {Language.UZ: "📸 To'lov cheki",                 Language.RU: "📸 Чек оплаты",                  Language.EN: "📸 Payment receipt"},

    # ── Payment ───────────────────────────────────────────────────────────────
    "ask_payment_method": {
        Language.UZ: "💳 To'lov usulini tanlang:",
        Language.RU: "💳 Выберите способ оплаты:",
        Language.EN: "💳 Choose a payment method:",
    },
    "btn_payme": {Language.UZ: "💳 PayMe",  Language.RU: "💳 PayMe",  Language.EN: "💳 PayMe"},
    "btn_click": {Language.UZ: "💳 Click",  Language.RU: "💳 Click",  Language.EN: "💳 Click"},
    "payment_instructions_payme": {
        Language.UZ: "💳 <b>PayMe orqali to'lash:</b>\n\n1. PayMe ilovasini oching\n2. 'To'lov' bo'limiga o'ting\n3. Merchant ID: <code>{merchant_id}</code>\n4. Summa: <code>{amount} so'm</code>\n5. To'lovni amalga oshiring va chekni yuklang",
        Language.RU: "💳 <b>Оплата через PayMe:</b>\n\n1. Откройте приложение PayMe\n2. Перейдите в раздел 'Платежи'\n3. Merchant ID: <code>{merchant_id}</code>\n4. Сумма: <code>{amount} сум</code>\n5. Произведите оплату и загрузите чек",
        Language.EN: "💳 <b>Pay via PayMe:</b>\n\n1. Open the PayMe app\n2. Go to 'Payments'\n3. Merchant ID: <code>{merchant_id}</code>\n4. Amount: <code>{amount} UZS</code>\n5. Complete payment and upload receipt",
    },
    "ask_payment_receipt": {
        Language.UZ: "📸 To'lov chekini yuklang (rasm yoki PDF):",
        Language.RU: "📸 Загрузите чек об оплате (фото или PDF):",
        Language.EN: "📸 Upload your payment receipt (photo or PDF):",
    },

    # ── Summary & finish ──────────────────────────────────────────────────────
    "application_summary": {
        Language.UZ: (
            "✅ <b>Arizangiz ma'lumotlari:</b>\n\n"
            "👤 Ism: {full_name}\n"
            "📱 Telefon: {phone}\n"
            "🎂 Yosh: {age}\n"
            "🎓 Ta'lim: {education}\n"
            "🎯 Yo'nalish: {direction}\n"
            "🪪 Pasport: {passport}\n"
            "📜 Sertifikat: {cert}\n"
            "📅 Imtihon: {exam_date}\n"
            "🕐 Bog'lanish vaqti: {contact_time}\n"
            "📧 Email: {email}\n"
            "💳 To'lov: {payment}\n\n"
            "Tasdiqlaysizmi?"
        ),
        Language.RU: (
            "✅ <b>Данные вашей заявки:</b>\n\n"
            "👤 Имя: {full_name}\n"
            "📱 Телефон: {phone}\n"
            "🎂 Возраст: {age}\n"
            "🎓 Образование: {education}\n"
            "🎯 Направление: {direction}\n"
            "🪪 Паспорт: {passport}\n"
            "📜 Сертификат: {cert}\n"
            "📅 Экзамен: {exam_date}\n"
            "🕐 Время связи: {contact_time}\n"
            "📧 Email: {email}\n"
            "💳 Оплата: {payment}\n\n"
            "Подтвердить?"
        ),
        Language.EN: (
            "✅ <b>Your Application Summary:</b>\n\n"
            "👤 Name: {full_name}\n"
            "📱 Phone: {phone}\n"
            "🎂 Age: {age}\n"
            "🎓 Education: {education}\n"
            "🎯 Direction: {direction}\n"
            "🪪 Passport: {passport}\n"
            "📜 Certificate: {cert}\n"
            "📅 Exam: {exam_date}\n"
            "🕐 Contact time: {contact_time}\n"
            "📧 Email: {email}\n"
            "💳 Payment: {payment}\n\n"
            "Confirm?"
        ),
    },
    "btn_confirm": {Language.UZ: "✅ Tasdiqlash", Language.RU: "✅ Подтвердить", Language.EN: "✅ Confirm"},
    "btn_edit":    {Language.UZ: "✏️ Tahrirlash", Language.RU: "✏️ Изменить",    Language.EN: "✏️ Edit"},
    "application_success": {
        Language.UZ: "🎉 <b>Rahmat! Arizangiz muvaffaqiyatli qabul qilindi.</b>\n\nAriza raqamingiz: <code>#{app_id}</code>\n\nTez orada operatorimiz siz bilan bog'lanadi.",
        Language.RU: "🎉 <b>Спасибо! Ваша заявка успешно принята.</b>\n\nНомер заявки: <code>#{app_id}</code>\n\nОператор свяжется с вами в ближайшее время.",
        Language.EN: "🎉 <b>Thank you! Your application has been submitted successfully.</b>\n\nApplication ID: <code>#{app_id}</code>\n\nAn operator will contact you shortly.",
    },

    # ── Status ────────────────────────────────────────────────────────────────
    "status_no_application": {
        Language.UZ: "📭 Siz hali ariza topshirmagansiz.",
        Language.RU: "📭 У вас ещё нет заявки.",
        Language.EN: "📭 You haven't submitted an application yet.",
    },
    "status_header": {
        Language.UZ: "📊 <b>Arizangiz holati:</b>\n\nAriza №{app_id}\n📌 Holat: {status}\n📅 Sana: {date}",
        Language.RU: "📊 <b>Статус вашей заявки:</b>\n\nЗаявка №{app_id}\n📌 Статус: {status}\n📅 Дата: {date}",
        Language.EN: "📊 <b>Your Application Status:</b>\n\nApplication #{app_id}\n📌 Status: {status}\n📅 Date: {date}",
    },

    # ── Statuses (user-facing) ─────────────────────────────────────────────────
    "status_new":               {Language.UZ: "🆕 Ariza qabul qilindi",       Language.RU: "🆕 Заявка получена",           Language.EN: "🆕 Application received"},
    "status_assigned":          {Language.UZ: "👨‍💼 Operator tayinlandi",        Language.RU: "👨‍💼 Назначен оператор",          Language.EN: "👨‍💼 Operator assigned"},
    "status_in_progress":       {Language.UZ: "🔄 Ko'rib chiqilmoqda",         Language.RU: "🔄 На рассмотрении",           Language.EN: "🔄 In progress"},
    "status_waiting_payment":   {Language.UZ: "💳 To'lov kutilmoqda",          Language.RU: "💳 Ожидается оплата",          Language.EN: "💳 Awaiting payment"},
    "status_payment_review":    {Language.UZ: "🔍 To'lov tekshirilmoqda",      Language.RU: "🔍 Оплата проверяется",        Language.EN: "🔍 Payment under review"},
    "status_payment_confirmed": {Language.UZ: "✅ To'lov tasdiqlandi",          Language.RU: "✅ Оплата подтверждена",        Language.EN: "✅ Payment confirmed"},
    "status_docs_review":       {Language.UZ: "📋 Hujjatlar tekshirilmoqda",   Language.RU: "📋 Документы проверяются",     Language.EN: "📋 Documents under review"},
    "status_correction_needed": {Language.UZ: "✏️ Tuzatish talab etiladi",     Language.RU: "✏️ Требуется исправление",     Language.EN: "✏️ Correction needed"},
    "status_docs_confirmed":    {Language.UZ: "✅ Hujjatlar tasdiqlandi",        Language.RU: "✅ Документы подтверждены",    Language.EN: "✅ Documents confirmed"},
    "status_exam_scheduled":    {Language.UZ: "📅 Imtihon tayinlandi",          Language.RU: "📅 Экзамен назначен",          Language.EN: "📅 Exam scheduled"},
    "status_exam_passed":       {Language.UZ: "🎓 Imtihon topshirildi",         Language.RU: "🎓 Экзамен сдан",             Language.EN: "🎓 Exam passed"},
    "status_result_sent":       {Language.UZ: "📨 Natija yuborildi",            Language.RU: "📨 Результат отправлен",       Language.EN: "📨 Result sent"},
    "status_completed":         {Language.UZ: "🏆 Ariza yakunlandi",            Language.RU: "🏆 Заявка завершена",          Language.EN: "🏆 Application completed"},
    "status_rejected":          {Language.UZ: "❌ Ariza rad etildi",            Language.RU: "❌ Заявка отклонена",          Language.EN: "❌ Application rejected"},

    # ── AI assistant ──────────────────────────────────────────────────────────
    "ai_intro": {
        Language.UZ: "🤖 AI yordamchiga savolingizni yozing.\n\nFaqat qabul jarayoni va universitet haqida javob beradi.",
        Language.RU: "🤖 Напишите ваш вопрос AI-помощнику.\n\nОтвечает только по теме поступления и университета.",
        Language.EN: "🤖 Ask the AI assistant your question.\n\nAnswers only about admission and the university.",
    },
    "ai_thinking": {
        Language.UZ: "🤔 Javob tayyorlanmoqda...",
        Language.RU: "🤔 Подготавливаю ответ...",
        Language.EN: "🤔 Thinking...",
    },
    "ai_fallback": {
        Language.UZ: "🙏 Kechirasiz, bu savol bo'yicha aniq javob bera olmadim. Qabul komissiyasiga murojaat qiling.",
        Language.RU: "🙏 Извините, не могу дать точный ответ на этот вопрос. Обратитесь в приёмную комиссию.",
        Language.EN: "🙏 Sorry, I couldn't give a precise answer to that question. Please contact the admissions office.",
    },

    # ── Reminders ─────────────────────────────────────────────────────────────
    "reminder_exam_tomorrow": {
        Language.UZ: "⏰ Eslatma! Ertaga imtihon: {date}. Hujjatlaringizni tayyorlab qo'ying.",
        Language.RU: "⏰ Напоминание! Завтра экзамен: {date}. Подготовьте документы.",
        Language.EN: "⏰ Reminder! Your exam is tomorrow: {date}. Please prepare your documents.",
    },
    "reminder_exam_today": {
        Language.UZ: "🎓 Bugun imtihon kuni! Universitetga vaqtida keling.",
        Language.RU: "🎓 Сегодня день экзамена! Приходите в университет вовремя.",
        Language.EN: "🎓 Today is your exam day! Please arrive at the university on time.",
    },

    # ── Admin notifications ───────────────────────────────────────────────────
    "admin_new_application": {
        Language.UZ: (
            "🆕 Yangi ariza!\n\n👤 {full_name}\n📱 {phone}\n"
            "🆔 Telegram ID: <code>{tg_id}</code>\n👤 TG: {tg_profile}\n"
            "📛 TG ism: {tg_first}\n🎯 {direction}\n📅 Imtihon: {exam_date}"
        ),
        Language.RU: (
            "🆕 Новая заявка!\n\n👤 {full_name}\n📱 {phone}\n"
            "🆔 Telegram ID: <code>{tg_id}</code>\n👤 TG: {tg_profile}\n"
            "📛 TG имя: {tg_first}\n🎯 {direction}\n📅 Экзамен: {exam_date}"
        ),
        Language.EN: (
            "🆕 New Application!\n\n👤 {full_name}\n📱 {phone}\n"
            "🆔 Telegram ID: <code>{tg_id}</code>\n👤 TG: {tg_profile}\n"
            "📛 TG name: {tg_first}\n🎯 {direction}\n📅 Exam: {exam_date}"
        ),
    },
}


def t(key: str, lang: Language, **kwargs) -> str:
    """Get localized text by key and language."""
    entry = TEXTS.get(key, {})
    text = entry.get(lang) or entry.get(Language.RU) or f"[{key}]"
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    return text


STATUS_KEYS = {
    "new":               "status_new",
    "assigned":          "status_assigned",
    "in_progress":       "status_in_progress",
    "waiting_payment":   "status_waiting_payment",
    "payment_review":    "status_payment_review",
    "payment_confirmed": "status_payment_confirmed",
    "docs_review":       "status_docs_review",
    "correction_needed": "status_correction_needed",
    "docs_confirmed":    "status_docs_confirmed",
    "exam_scheduled":    "status_exam_scheduled",
    "exam_passed":       "status_exam_passed",
    "result_sent":       "status_result_sent",
    "completed":         "status_completed",
    "rejected":          "status_rejected",
}


def get_status_text(status_value: str, lang: Language) -> str:
    key = STATUS_KEYS.get(status_value, "status_new")
    return t(key, lang)

# ── New keys added in v2 ───────────────────────────────────────────────────────
TEXTS.update({
    "passport_photo_received": {
        Language.UZ: "✅ Rasm qabul qilindi ({count} ta). Orqa tomonni ham yubormoqchimisiz?",
        Language.RU: "✅ Фото принято ({count} шт.). Хотите добавить обратную сторону?",
        Language.EN: "✅ Photo received ({count}). Would you like to add the back side?",
    },
    "ask_passport_image_more": {
        Language.UZ: "📷 Pasportning orqa tomonini yuklang:",
        Language.RU: "📷 Загрузите обратную сторону паспорта:",
        Language.EN: "📷 Please upload the back side of your passport:",
    },
    "payment_selected": {
        Language.UZ: "💳 To'lov usuli tanlandi: <b>{method}</b>",
        Language.RU: "💳 Выбран способ оплаты: <b>{method}</b>",
        Language.EN: "💳 Payment method selected: <b>{method}</b>",
    },
    "ask_payment_receipt": {
        Language.UZ: "📸 To'lov chekini yuboring (rasm yoki PDF):",
        Language.RU: "📸 Загрузите чек об оплате (фото или PDF):",
        Language.EN: "📸 Please upload your payment receipt (photo or PDF):",
    },
    "btn_share_phone": {
        Language.UZ: "📲 Raqamni yuborish",
        Language.RU: "📲 Отправить номер",
        Language.EN: "📲 Share Phone Number",
    },
})

from locales.staff_texts import STAFF_TEXTS
TEXTS.update(STAFF_TEXTS)

from locales.sa_screen_texts import SA_SCREEN_TEXTS
TEXTS.update(SA_SCREEN_TEXTS)
