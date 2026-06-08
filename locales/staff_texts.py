"""Staff / admin / Super Admin UI strings (UZ, RU, EN)."""
from database.models import Language

STAFF_TEXTS = {
    # ── Access ────────────────────────────────────────────────────────────────
    "user_blocked": {
        Language.UZ: "🚫 Sizning kirish huquqingiz vaqtincha cheklangan.",
        Language.RU: "🚫 Ваш доступ к боту временно ограничен.",
        Language.EN: "🚫 Your access to the bot is temporarily restricted.",
    },
    "user_blocked_alert": {
        Language.UZ: "🚫 Kirish cheklangan.",
        Language.RU: "🚫 Доступ ограничен.",
        Language.EN: "🚫 Access restricted.",
    },

    # ── Admin panel ───────────────────────────────────────────────────────────
    "admin_panel_title": {
        Language.UZ: "⚙️ <b>Admin panel</b>",
        Language.RU: "⚙️ <b>Админ-панель</b>",
        Language.EN: "⚙️ <b>Admin panel</b>",
    },
    "adm_btn_all_apps": {
        Language.UZ: "📋 Barcha arizalar",
        Language.RU: "📋 Все заявки",
        Language.EN: "📋 All applications",
    },
    "adm_btn_new_apps": {
        Language.UZ: "🆕 Yangi arizalar",
        Language.RU: "🆕 Новые заявки",
        Language.EN: "🆕 New applications",
    },
    "adm_btn_operators": {
        Language.UZ: "👨‍💼 Operatorlar",
        Language.RU: "👨‍💼 Операторы",
        Language.EN: "👨‍💼 Operators",
    },
    "adm_btn_payments": {
        Language.UZ: "💳 To'lovlar",
        Language.RU: "💳 Платежи",
        Language.EN: "💳 Payments",
    },
    "adm_btn_stats": {
        Language.UZ: "📊 Statistika",
        Language.RU: "📊 Статистика",
        Language.EN: "📊 Statistics",
    },
    "adm_btn_leaderboard": {
        Language.UZ: "🏆 Reyting",
        Language.RU: "🏆 Рейтинг",
        Language.EN: "🏆 Leaderboard",
    },
    "adm_btn_broadcast": {
        Language.UZ: "📢 Broadcast / Xabar yuborish",
        Language.RU: "📢 Рассылка / Broadcast",
        Language.EN: "📢 Broadcast / Mailing",
    },
    "bc_menu_title": {
        Language.UZ: "📢 <b>Broadcast</b>\n\nMatn, rasm yoki hujjat yuborish; auditoriya va reja bo'yicha yuborish.",
        Language.RU: "📢 <b>Рассылка / Broadcast</b>\n\nОтправка текста, фото или документа без создания новости. Выбор аудитории и отложенная отправка.",
        Language.EN: "📢 <b>Broadcast</b>\n\nSend text, photo, or document without creating a news post. Audience targeting and scheduling.",
    },
    "bc_btn_create": {
        Language.UZ: "➕ Yangi broadcast",
        Language.RU: "➕ Создать рассылку",
        Language.EN: "➕ Create broadcast",
    },
    "bc_btn_scheduled": {
        Language.UZ: "📅 Rejalashtirilgan",
        Language.RU: "📅 Запланированные",
        Language.EN: "📅 Scheduled",
    },
    "bc_btn_history": {
        Language.UZ: "📋 Tarix",
        Language.RU: "📋 История рассылок",
        Language.EN: "📋 Broadcast history",
    },
    "bc_btn_reports": {
        Language.UZ: "📊 Hisobotlar",
        Language.RU: "📊 Отчёты по рассылкам",
        Language.EN: "📊 Delivery reports",
    },
    "bc_history_title": {
        Language.UZ: "📋 <b>Broadcast tarixi</b>\n\nSo'nggi {count} ta yuborish:",
        Language.RU: "📋 <b>История рассылок</b>\n\nПоследние {count} отправки:",
        Language.EN: "📋 <b>Broadcast history</b>\n\nLast {count} sends:",
    },
    "bc_history_empty": {
        Language.UZ: "📭 Hali broadcast yuborilmagan.",
        Language.RU: "📭 Рассылок пока не было.",
        Language.EN: "📭 No broadcasts yet.",
    },
    "bc_reports_title": {
        Language.UZ: "📊 <b>Yetkazib berish hisobotlari</b>\n\n{count} ta yakunlangan yuborish:",
        Language.RU: "📊 <b>Отчёты по рассылкам</b>\n\n{count} завершённых отправок:",
        Language.EN: "📊 <b>Delivery reports</b>\n\n{count} completed sends:",
    },
    "bc_reports_empty": {
        Language.UZ: "📭 Hisobotlar uchun yakunlangan broadcast yo'q.",
        Language.RU: "📭 Нет завершённых рассылок для отчётов.",
        Language.EN: "📭 No completed broadcasts to report.",
    },
    "bc_view_detail": {
        Language.UZ: (
            "📢 <b>Broadcast #{id}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "🕒 {datetime}\n"
            "👤 Yuboruvchi: <code>{sender_id}</code>\n"
            "🎯 {audience_label}\n"
            "📎 Tur: {content_type}\n"
            "📊 Jami: {total} | ✅ {sent} | ❌ {failed}\n"
            "{news_line}"
        ),
        Language.RU: (
            "📢 <b>Рассылка #{id}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "🕒 {datetime}\n"
            "👤 Отправил: <code>{sender_id}</code>\n"
            "🎯 {audience_label}\n"
            "📎 Тип: {content_type}\n"
            "📊 Итого: {total} | ✅ {sent} | ❌ {failed}\n"
            "{news_line}"
        ),
        Language.EN: (
            "📢 <b>Broadcast #{id}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "🕒 {datetime}\n"
            "👤 Sender: <code>{sender_id}</code>\n"
            "🎯 {audience_label}\n"
            "📎 Type: {content_type}\n"
            "📊 Total: {total} | ✅ {sent} | ❌ {failed}\n"
            "{news_line}"
        ),
    },
    "bc_news_linked": {
        Language.UZ: "📰 Yangilik bilan bog'langan: #{post_id}",
        Language.RU: "📰 Связана с новостью: #{post_id}",
        Language.EN: "📰 Linked to news: #{post_id}",
    },
    "bc_btn_export_csv": {
        Language.UZ: "📊 CSV yuklab olish",
        Language.RU: "📊 Скачать CSV",
        Language.EN: "📊 Download CSV",
    },
    "adm_btn_superadmin": {
        Language.UZ: "⚙️ Super Admin",
        Language.RU: "⚙️ Super Admin",
        Language.EN: "⚙️ Super Admin",
    },
    "adm_btn_back": {
        Language.UZ: "🔙 Orqaga",
        Language.RU: "🔙 Назад",
        Language.EN: "🔙 Back",
    },
    "adm_btn_docs": {
        Language.UZ: "📄 Hujjatlar",
        Language.RU: "📄 Документы",
        Language.EN: "📄 Documents",
    },
    "adm_btn_status": {
        Language.UZ: "✏️ Status",
        Language.RU: "✏️ Статус",
        Language.EN: "✏️ Status",
    },
    "adm_btn_comment": {
        Language.UZ: "💬 Izoh",
        Language.RU: "💬 Комментарий",
        Language.EN: "💬 Comment",
    },
    "adm_btn_result": {
        Language.UZ: "📨 Natija",
        Language.RU: "📨 Результат",
        Language.EN: "📨 Result",
    },
    "adm_btn_assign": {
        Language.UZ: "👤 Operator",
        Language.RU: "👤 Оператор",
        Language.EN: "👤 Operator",
    },
    "adm_btn_list": {
        Language.UZ: "🔙 Ro'yxat",
        Language.RU: "🔙 Список",
        Language.EN: "🔙 List",
    },
    "adm_btn_confirm_pay": {
        Language.UZ: "✅ Tasdiqlash",
        Language.RU: "✅ Подтвердить",
        Language.EN: "✅ Confirm",
    },
    "adm_btn_reject_pay": {
        Language.UZ: "❌ Rad etish",
        Language.RU: "❌ Отклонить",
        Language.EN: "❌ Reject",
    },

    "admin_no_apps": {
        Language.UZ: "📭 Arizalar yo'q.",
        Language.RU: "📭 Заявок нет.",
        Language.EN: "📭 No applications.",
    },
    "admin_apps_list": {
        Language.UZ: "📋 <b>Arizalar ro'yxati:</b>",
        Language.RU: "📋 <b>Список заявок:</b>",
        Language.EN: "📋 <b>Applications list:</b>",
    },
    "admin_no_new_apps": {
        Language.UZ: "✅ Yangi arizalar yo'q.",
        Language.RU: "✅ Новых заявок нет.",
        Language.EN: "✅ No new applications.",
    },
    "admin_new_apps_count": {
        Language.UZ: "🆕 <b>Yangi arizalar: {count} ta</b>",
        Language.RU: "🆕 <b>Новые заявки: {count}</b>",
        Language.EN: "🆕 <b>New applications: {count}</b>",
    },
    "admin_app_not_found": {
        Language.UZ: "Ariza topilmadi",
        Language.RU: "Заявка не найдена",
        Language.EN: "Application not found",
    },
    "admin_app_card": {
        Language.UZ: (
            "📋 <b>Ariza #{app_id}</b>\n"
            "👤 {full_name}\n📱 {phone}\n🎯 {direction}\n"
            "📅 Imtihon: {exam_date}\n📌 Holat: {status}\n👨‍💼 Operator: {operator}"
        ),
        Language.RU: (
            "📋 <b>Заявка #{app_id}</b>\n"
            "👤 {full_name}\n📱 {phone}\n🎯 {direction}\n"
            "📅 Экзамен: {exam_date}\n📌 Статус: {status}\n👨‍💼 Оператор: {operator}"
        ),
        Language.EN: (
            "📋 <b>Application #{app_id}</b>\n"
            "👤 {full_name}\n📱 {phone}\n🎯 {direction}\n"
            "📅 Exam: {exam_date}\n📌 Status: {status}\n👨‍💼 Operator: {operator}"
        ),
    },
    "admin_change_status_prompt": {
        Language.UZ: "📌 Ariza #{app_id} — yangi holat tanlang:",
        Language.RU: "📌 Заявка #{app_id} — выберите новый статус:",
        Language.EN: "📌 Application #{app_id} — select new status:",
    },
    "admin_invalid_status": {
        Language.UZ: "Noto'g'ri status",
        Language.RU: "Неверный статус",
        Language.EN: "Invalid status",
    },
    "admin_status_changed_staff": {
        Language.UZ: "✅ Status o'zgartirildi: {status}",
        Language.RU: "✅ Статус изменён: {status}",
        Language.EN: "✅ Status changed: {status}",
    },
    "admin_status_changed_user": {
        Language.UZ: "📌 Arizangiz holati o'zgardi:\n\n{status}",
        Language.RU: "📌 Статус вашей заявки изменился:\n\n{status}",
        Language.EN: "📌 Your application status has changed:\n\n{status}",
    },
    "admin_status_changed_user_app": {
        Language.UZ: "📌 <b>Arizangiz #{app_id} holati o'zgardi:</b>\n\n{status}",
        Language.RU: "📌 <b>Статус заявки #{app_id} изменился:</b>\n\n{status}",
        Language.EN: "📌 <b>Your application #{app_id} status changed:</b>\n\n{status}",
    },
    "admin_ask_comment": {
        Language.UZ: "💬 Izohni kiriting:",
        Language.RU: "💬 Введите комментарий:",
        Language.EN: "💬 Enter a comment:",
    },
    "admin_comment_saved": {
        Language.UZ: "✅ Izoh #{app_id} arizasiga saqlandi.",
        Language.RU: "✅ Комментарий сохранён для заявки #{app_id}.",
        Language.EN: "✅ Comment saved for application #{app_id}.",
    },
    "admin_ask_result": {
        Language.UZ: "📨 Imtihon natijasini kiriting:",
        Language.RU: "📨 Введите результат экзамена:",
        Language.EN: "📨 Enter the exam result:",
    },
    "admin_result_sent_user": {
        Language.UZ: "🎓 <b>Imtihon natijangiz:</b>\n\n{result}",
        Language.RU: "🎓 <b>Результат экзамена:</b>\n\n{result}",
        Language.EN: "🎓 <b>Your exam result:</b>\n\n{result}",
    },
    "admin_result_sent_staff": {
        Language.UZ: "✅ Natija #{app_id} arizachiga yuborildi.",
        Language.RU: "✅ Результат отправлен абитуриенту по заявке #{app_id}.",
        Language.EN: "✅ Result sent to applicant for application #{app_id}.",
    },
    "admin_no_operators": {
        Language.UZ: "Operator topilmadi",
        Language.RU: "Операторы не найдены",
        Language.EN: "No operators found",
    },
    "admin_assign_prompt": {
        Language.UZ: "👤 #{app_id} arizasi uchun operator tanlang:",
        Language.RU: "👤 Выберите оператора для заявки #{app_id}:",
        Language.EN: "👤 Select an operator for application #{app_id}:",
    },
    "admin_operator_assigned": {
        Language.UZ: "✅ Operator tayinlandi",
        Language.RU: "✅ Оператор назначен",
        Language.EN: "✅ Operator assigned",
    },
    "admin_stats_denied": {
        Language.UZ: "Statistika ko'rish huquqi yo'q",
        Language.RU: "Нет прав на просмотр статистики",
        Language.EN: "No permission to view statistics",
    },
    "admin_stats_body": {
        Language.UZ: (
            "📊 <b>Statistika</b>\n\n"
            "📋 Jami: <b>{total}</b>\n🆕 Yangi: <b>{new}</b>\n"
            "🔄 Jarayonda: <b>{in_prog}</b>\n✅ To'lov tasdiqlangan: <b>{paid}</b>\n"
            "🏆 Yakunlangan: <b>{completed}</b>\n❌ Rad etilgan: <b>{rejected}</b>"
        ),
        Language.RU: (
            "📊 <b>Статистика</b>\n\n"
            "📋 Всего: <b>{total}</b>\n🆕 Новые: <b>{new}</b>\n"
            "🔄 В работе: <b>{in_prog}</b>\n✅ Оплата подтверждена: <b>{paid}</b>\n"
            "🏆 Завершено: <b>{completed}</b>\n❌ Отклонено: <b>{rejected}</b>"
        ),
        Language.EN: (
            "📊 <b>Statistics</b>\n\n"
            "📋 Total: <b>{total}</b>\n🆕 New: <b>{new}</b>\n"
            "🔄 In progress: <b>{in_prog}</b>\n✅ Payment confirmed: <b>{paid}</b>\n"
            "🏆 Completed: <b>{completed}</b>\n❌ Rejected: <b>{rejected}</b>"
        ),
    },
    "admin_leaderboard_empty": {
        Language.UZ: "Statistika yo'q",
        Language.RU: "Нет данных",
        Language.EN: "No data",
    },
    "admin_leaderboard_title": {
        Language.UZ: "🏆 <b>Operator reytingi</b>",
        Language.RU: "🏆 <b>Рейтинг операторов</b>",
        Language.EN: "🏆 <b>Operator leaderboard</b>",
    },
    "admin_leaderboard_row": {
        Language.UZ: "{medal} {name}\n   ✅ Yakunlangan: {completed} | 📋 Jami: {assigned}",
        Language.RU: "{medal} {name}\n   ✅ Завершено: {completed} | 📋 Всего: {assigned}",
        Language.EN: "{medal} {name}\n   ✅ Completed: {completed} | 📋 Total: {assigned}",
    },
    "admin_team_empty": {
        Language.UZ: "👥 Xodimlar ro'yxati bo'sh.",
        Language.RU: "👥 Список сотрудников пуст.",
        Language.EN: "👥 Staff list is empty.",
    },
    "admin_team_title": {
        Language.UZ: "👥 <b>Jamoa</b>",
        Language.RU: "👥 <b>Команда</b>",
        Language.EN: "👥 <b>Team</b>",
    },
    "admin_no_payments": {
        Language.UZ: "💳 Tekshiriladigan to'lovlar yo'q.",
        Language.RU: "💳 Нет платежей для проверки.",
        Language.EN: "💳 No payments to review.",
    },
    "admin_payments_title": {
        Language.UZ: "💳 <b>To'lovlar ({count} ta)</b>",
        Language.RU: "💳 <b>Платежи ({count})</b>",
        Language.EN: "💳 <b>Payments ({count})</b>",
    },
    "admin_payment_caption": {
        Language.UZ: "💳 Chek — #{app_id}, {name}, {amount} so'm",
        Language.RU: "💳 Чек — #{app_id}, {name}, {amount} сум",
        Language.EN: "💳 Receipt — #{app_id}, {name}, {amount} UZS",
    },
    "admin_payment_details": {
        Language.UZ: "💳 Ariza #{app_id}\n👤 {name}\n📱 {phone}\n💰 {amount} so'm",
        Language.RU: "💳 Заявка #{app_id}\n👤 {name}\n📱 {phone}\n💰 {amount} сум",
        Language.EN: "💳 Application #{app_id}\n👤 {name}\n📱 {phone}\n💰 {amount} UZS",
    },
    "admin_payment_confirmed": {
        Language.UZ: "✅ To'lov tasdiqlandi",
        Language.RU: "✅ Оплата подтверждена",
        Language.EN: "✅ Payment confirmed",
    },
    "admin_payment_rejected": {
        Language.UZ: "❌ Rad etildi",
        Language.RU: "❌ Отклонено",
        Language.EN: "❌ Rejected",
    },
    "admin_payment_reject_user": {
        Language.UZ: "❌ Ariza #{app_id} to'lov cheki rad etildi. Iltimos, qayta yuboring.",
        Language.RU: "❌ Чек по заявке #{app_id} отклонён. Пожалуйста, загрузите снова.",
        Language.EN: "❌ Payment receipt for application #{app_id} was rejected. Please upload again.",
    },
    "admin_not_found": {
        Language.UZ: "Topilmadi",
        Language.RU: "Не найдено",
        Language.EN: "Not found",
    },
    "admin_ask_broadcast": {
        Language.UZ: "📢 Xabarni yuboring (matn, rasm yoki hujjat). Keyin qabul qiluvchilarni tanlaysiz.",
        Language.RU: "📢 Отправьте сообщение (текст, фото или документ). Затем выберите получателей.",
        Language.EN: "📢 Send a message (text, photo, or document). Then choose recipients.",
    },
    "admin_broadcast_empty": {
        Language.UZ: "❌ Bo'sh xabar yuborib bo'lmaydi.",
        Language.RU: "❌ Нельзя отправить пустое сообщение.",
        Language.EN: "❌ Cannot send an empty message.",
    },
    "admin_broadcast_done": {
        Language.UZ: "📢 Broadcast yakunlandi.\n👥 Jami: {total}\n✅ Yuborildi: {sent}\n❌ Xato: {failed}\n№ #{bc_id}",
        Language.RU: "📢 Рассылка завершена.\n👥 Всего: {total}\n✅ Отправлено: {sent}\n❌ Ошибок: {failed}\n№ #{bc_id}",
        Language.EN: "📢 Broadcast complete.\n👥 Total: {total}\n✅ Sent: {sent}\n❌ Failed: {failed}\n#{bc_id}",
    },
    "adm_bc_pick_type": {
        Language.UZ: "📢 <b>Qabul qiluvchilar</b>\n\nYuborish turini tanlang:",
        Language.RU: "📢 <b>Получатели</b>\n\nВыберите тип рассылки:",
        Language.EN: "📢 <b>Recipients</b>\n\nChoose broadcast type:",
    },
    "adm_bc_ask_recipients": {
        Language.UZ: "👤 Qabul qiluvchilar:\n• Telegram ID\n• @username\n• telefon (+998...)\n• ism\n• status:waiting_payment\n\nVergul yoki probel bilan ajrating.",
        Language.RU: "👤 Получатели:\n• Telegram ID\n• @username\n• телефон (+998...)\n• имя\n• status:waiting_payment\n\nЧерез пробел или запятую.",
        Language.EN: "👤 Recipients:\n• Telegram ID\n• @username\n• phone (+998...)\n• name\n• status:waiting_payment\n\nSeparate with space or comma.",
    },
    "adm_btn_scheduled": {
        Language.UZ: "📅 Reja bo'yicha yuborish",
        Language.RU: "📅 Запланированные рассылки",
        Language.EN: "📅 Scheduled broadcasts",
    },
    "bc_pick_timing": {
        Language.UZ: "⏱ Qachon yuborilsin?",
        Language.RU: "⏱ Когда отправить?",
        Language.EN: "⏱ When to send?",
    },
    "bc_btn_send_now": {
        Language.UZ: "📤 Hozir yuborish",
        Language.RU: "📤 Отправить сейчас",
        Language.EN: "📤 Send now",
    },
    "bc_btn_schedule": {
        Language.UZ: "📅 Rejaga qo'yish",
        Language.RU: "📅 Запланировать",
        Language.EN: "📅 Schedule",
    },
    "bc_btn_confirm_yes": {
        Language.UZ: "✅ Ha, yuborish",
        Language.RU: "✅ Да, отправить",
        Language.EN: "✅ Yes, send",
    },
    "bc_btn_confirm_no": {
        Language.UZ: "❌ Bekor qilish",
        Language.RU: "❌ Отмена",
        Language.EN: "❌ Cancel",
    },
    "bc_confirm_send": {
        Language.UZ: "⚠️ <b>{total}</b> foydalanuvchiga yuboriladi.\n\nTasdiqlaysizmi?",
        Language.RU: "⚠️ Сообщение будет отправлено <b>{total}</b> пользователям.\n\nПодтвердить отправку?",
        Language.EN: "⚠️ Message will be sent to <b>{total}</b> users.\n\nConfirm sending?",
    },
    "bc_cancelled": {
        Language.UZ: "❌ Yuborish bekor qilindi.",
        Language.RU: "❌ Отправка отменена.",
        Language.EN: "❌ Sending cancelled.",
    },
    "sched_list_title": {
        Language.UZ: "📅 <b>Rejalashtirilgan yuborishlar</b>\n\nJami: {count}",
        Language.RU: "📅 <b>Запланированные рассылки</b>\n\nВсего: {count}",
        Language.EN: "📅 <b>Scheduled broadcasts</b>\n\nTotal: {count}",
    },
    "sched_view": {
        Language.UZ: "📅 <b>#{id}</b>\n\nTur: {kind}\nHolat: {status}\nVaqt: {datetime}\nAuditoriya: {audience}\nBroadcast: {broadcast}",
        Language.RU: "📅 <b>#{id}</b>\n\nТип: {kind}\nСтатус: {status}\nВремя: {datetime}\nАудитория: {audience}\nРассылка: {broadcast}",
        Language.EN: "📅 <b>#{id}</b>\n\nType: {kind}\nStatus: {status}\nTime: {datetime}\nAudience: {audience}\nBroadcast: {broadcast}",
    },
    "sched_type_news": {Language.UZ: "Yangilik", Language.RU: "Новость", Language.EN: "News"},
    "sched_type_broadcast": {Language.UZ: "Broadcast", Language.RU: "Рассылка", Language.EN: "Broadcast"},
    "sched_status_scheduled": {Language.UZ: "rejalashtirilgan", Language.RU: "запланирована", Language.EN: "scheduled"},
    "sched_status_sent": {Language.UZ: "yuborilgan", Language.RU: "отправлена", Language.EN: "sent"},
    "sched_status_cancelled": {Language.UZ: "bekor qilingan", Language.RU: "отменена", Language.EN: "cancelled"},
    "sched_status_failed": {Language.UZ: "xato", Language.RU: "ошибка", Language.EN: "failed"},
    "sched_btn_send_now": {Language.UZ: "📤 Hozir yuborish", Language.RU: "📤 Отправить сейчас", Language.EN: "📤 Send now"},
    "sched_btn_edit_time": {Language.UZ: "🕒 Vaqtni o'zgartirish", Language.RU: "🕒 Изменить время", Language.EN: "🕒 Edit time"},
    "sched_btn_cancel": {Language.UZ: "🚫 Bekor qilish", Language.RU: "🚫 Отменить", Language.EN: "🚫 Cancel"},
    "sched_btn_delete": {Language.UZ: "🗑 O'chirish", Language.RU: "🗑 Удалить", Language.EN: "🗑 Delete"},
    "sched_btn_export": {Language.UZ: "📊 CSV eksport", Language.RU: "📊 Экспорт CSV", Language.EN: "📊 Export CSV"},
    "sched_ask_datetime": {
        Language.UZ: "🕒 Sana va vaqt (DD.MM.YYYY HH:MM):\n\nMisol: <code>05.06.2026 09:00</code>",
        Language.RU: "🕒 Дата и время (DD.MM.YYYY HH:MM):\n\nПример: <code>05.06.2026 09:00</code>",
        Language.EN: "🕒 Date and time (DD.MM.YYYY HH:MM):\n\nExample: <code>05.06.2026 09:00</code>",
    },
    "sched_datetime_invalid": {
        Language.UZ: "❌ Noto'g'ri yoki o'tgan vaqt. Format: DD.MM.YYYY HH:MM",
        Language.RU: "❌ Неверная или прошедшая дата. Формат: DD.MM.YYYY HH:MM",
        Language.EN: "❌ Invalid or past datetime. Format: DD.MM.YYYY HH:MM",
    },
    "sched_created": {
        Language.UZ: "✅ Reja #{id} yaratildi.\n🕒 {datetime}",
        Language.RU: "✅ Запланировано #{id}.\n🕒 {datetime}",
        Language.EN: "✅ Scheduled #{id}.\n🕒 {datetime}",
    },
    "sched_news_created": {
        Language.UZ: "✅ Yangilik #{post_id} rejaga qo'yildi (#{id}).\n🕒 {datetime}",
        Language.RU: "✅ Новость #{post_id} запланирована (#{id}).\n🕒 {datetime}",
        Language.EN: "✅ News #{post_id} scheduled (#{id}).\n🕒 {datetime}",
    },
    "sched_sent_ok": {Language.UZ: "✅ Yuborildi", Language.RU: "✅ Отправлено", Language.EN: "✅ Sent"},
    "sched_cancelled": {Language.UZ: "✅ Reja bekor qilindi", Language.RU: "✅ Отменено", Language.EN: "✅ Cancelled"},
    "sched_time_updated": {Language.UZ: "✅ Vaqt yangilandi", Language.RU: "✅ Время обновлено", Language.EN: "✅ Time updated"},
    "sched_export_caption": {
        Language.UZ: "📊 Broadcast #{id} hisoboti",
        Language.RU: "📊 Отчёт рассылки #{id}",
        Language.EN: "📊 Broadcast #{id} report",
    },
    "admin_docs_none": {
        Language.UZ: "📭 Hujjat rasmlari yuklanmagan.",
        Language.RU: "📭 Документы не загружены.",
        Language.EN: "📭 No document images uploaded.",
    },
    "admin_docs_passport_num": {
        Language.UZ: "🪪 Pasport raqami — #{app_id}: {number}",
        Language.RU: "🪪 Номер паспорта — #{app_id}: {number}",
        Language.EN: "🪪 Passport number — #{app_id}: {number}",
    },
    "admin_docs_passport_photo": {
        Language.UZ: "🪪 Pasport {n} — #{app_id}",
        Language.RU: "🪪 Паспорт {n} — #{app_id}",
        Language.EN: "🪪 Passport {n} — #{app_id}",
    },
    "admin_docs_cert": {
        Language.UZ: "📜 Sertifikat — #{app_id}",
        Language.RU: "📜 Сертификат — #{app_id}",
        Language.EN: "📜 Certificate — #{app_id}",
    },
    "admin_docs_receipt": {
        Language.UZ: "💳 To'lov cheki — #{app_id}",
        Language.RU: "💳 Чек оплаты — #{app_id}",
        Language.EN: "💳 Payment receipt — #{app_id}",
    },

    "adm_cancelled": {
        Language.UZ: "❌ Bekor qilindi",
        Language.RU: "❌ Отменено",
        Language.EN: "❌ Cancelled",
    },
    "adm_cancel_hint": {
        Language.UZ: "Bekor qilish uchun pastdagi tugmani bosing yoki «Bekor qilish» yuboring.",
        Language.RU: "Нажмите кнопку ниже или отправьте «Отмена».",
        Language.EN: "Press the button below or send «Cancel».",
    },

    # ── Notifications ─────────────────────────────────────────────────────────
    "notify_admin_view_hint": {
        Language.UZ: "\n\n🔗 Ko'rish: /admin → #{app_id}",
        Language.RU: "\n\n🔗 Просмотр: /admin → #{app_id}",
        Language.EN: "\n\n🔗 View: /admin → #{app_id}",
    },
    "notify_admin_view_btn": {
        Language.UZ: "📋 #{app_id} ni ko'rish",
        Language.RU: "📋 Открыть #{app_id}",
        Language.EN: "📋 View #{app_id}",
    },
    "notify_operator_assigned": {
        Language.UZ: (
            "📋 Sizga yangi ariza tayinlandi!\n\n"
            "👤 Abituriyent: {name}\n🔗 Ariza #{app_id}\n\n/admin orqali ko'ring"
        ),
        Language.RU: (
            "📋 Вам назначена новая заявка!\n\n"
            "👤 Абитуриент: {name}\n🔗 Заявка #{app_id}\n\nОткройте /admin"
        ),
        Language.EN: (
            "📋 A new application has been assigned to you!\n\n"
            "👤 Applicant: {name}\n🔗 Application #{app_id}\n\nOpen /admin"
        ),
    },
    "notify_user_status_with_comment": {
        Language.UZ: "📌 <b>Arizangiz #{app_id} holati o'zgardi:</b>\n\n{status}\n\n💬 Izoh: {comment}",
        Language.RU: "📌 <b>Статус заявки #{app_id} изменился:</b>\n\n{status}\n\n💬 Комментарий: {comment}",
        Language.EN: "📌 <b>Your application #{app_id} status changed:</b>\n\n{status}\n\n💬 Comment: {comment}",
    },

    # ── Super Admin ───────────────────────────────────────────────────────────
    "sa_panel_title": {
        Language.UZ: "⚙️ <b>Super Admin — Sozlamalar</b>\n\nNimani o'zgartirmoqchisiz?",
        Language.RU: "⚙️ <b>Super Admin — Настройки</b>\n\nЧто вы хотите изменить?",
        Language.EN: "⚙️ <b>Super Admin — Settings</b>\n\nWhat would you like to change?",
    },
    "sa_btn_institution": {Language.UZ: "🏛 Universitet", Language.RU: "🏛 Университет", Language.EN: "🏛 Institution"},
    "sa_btn_contacts": {Language.UZ: "📞 Kontaktlar", Language.RU: "📞 Контакты", Language.EN: "📞 Contacts"},
    "sa_btn_faq": {Language.UZ: "❓ FAQ", Language.RU: "❓ FAQ", Language.EN: "❓ FAQ"},
    "sa_btn_guide": {Language.UZ: "📋 Yo'riqnoma", Language.RU: "📋 Гайд", Language.EN: "📋 Guide"},
    "sa_btn_programs": {Language.UZ: "🎓 Yo'nalishlar", Language.RU: "🎓 Направления", Language.EN: "🎓 Programs"},
    "sa_btn_news": {Language.UZ: "📰 Yangiliklar", Language.RU: "📰 Новости", Language.EN: "📰 News"},
    "sa_btn_scheduled": {
        Language.UZ: "📅 Rejalashtirilgan",
        Language.RU: "📅 Запланированные",
        Language.EN: "📅 Scheduled",
    },
    "sa_btn_payment_amount": {Language.UZ: "💰 To'lov summasi", Language.RU: "💰 Сумма оплаты", Language.EN: "💰 Payment amount"},
    "sa_btn_exam_dates": {Language.UZ: "📅 Imtihon sanalari", Language.RU: "📅 Даты экзаменов", Language.EN: "📅 Exam dates"},
    "sa_btn_qr_payme": {Language.UZ: "📷 PayMe QR", Language.RU: "📷 PayMe QR", Language.EN: "📷 PayMe QR"},
    "sa_btn_qr_click": {Language.UZ: "📷 Click QR", Language.RU: "📷 Click QR", Language.EN: "📷 Click QR"},
    "sa_btn_payment_texts": {Language.UZ: "💳 To'lov yo'riqnomasi", Language.RU: "💳 Инструкции оплаты", Language.EN: "💳 Payment instructions"},
    "sa_btn_ai_provider": {Language.UZ: "🤖 AI provider", Language.RU: "🤖 AI-провайдер", Language.EN: "🤖 AI provider"},
    "sa_btn_ai_prompt": {Language.UZ: "🤖 AI prompt", Language.RU: "🤖 AI prompt", Language.EN: "🤖 AI prompt"},
    "sa_btn_team": {Language.UZ: "👥 Jamoa va rollar", Language.RU: "👥 Команда и роли", Language.EN: "👥 Team & roles"},
    "sa_btn_stats_vis": {Language.UZ: "📊 Statistika ko'rish", Language.RU: "📊 Видимость статистики", Language.EN: "📊 Stats visibility"},
    "sa_btn_admin_panel": {Language.UZ: "🔙 Admin panel", Language.RU: "🔙 Админ-панель", Language.EN: "🔙 Admin panel"},
    "sa_saved": {Language.UZ: "✅ Saqlandi", Language.RU: "✅ Сохранено", Language.EN: "✅ Saved"},
    "sa_user_not_found": {
        Language.UZ: "❌ Foydalanuvchi topilmadi.",
        Language.RU: "❌ Пользователь не найден.",
        Language.EN: "❌ User not found.",
    },
    "sa_user_not_found_start": {
        Language.UZ: "❌ Foydalanuvchi topilmadi. Avval botga /start yuborishi kerak.",
        Language.RU: "❌ Пользователь не найден. Сначала нужно отправить /start боту.",
        Language.EN: "❌ User not found. They must send /start to the bot first.",
    },

    # ── Role notifications ──────────────────────────────────────────────────────
    "role_notif_operator": {
        Language.UZ: "👨‍💼 Siz operator sifatida tayinlandingiz.",
        Language.RU: "👨‍💼 Вы назначены оператором.",
        Language.EN: "👨‍💼 You have been assigned as an operator.",
    },
    "role_notif_admin": {
        Language.UZ: "🛡 Siz administrator sifatida tayinlandingiz.",
        Language.RU: "🛡 Вы назначены администратором.",
        Language.EN: "🛡 You have been assigned as an administrator.",
    },
    "role_notif_finance": {
        Language.UZ: "💰 Siz moliya bo'limi a'zosi sifatida tayinlandingiz.",
        Language.RU: "💰 Вы назначены сотрудником финансового отдела.",
        Language.EN: "💰 You have been assigned as a finance team member.",
    },
    "role_notif_viewer": {
        Language.UZ: "👁 Siz kuzatuvchi sifatida tayinlandingiz.",
        Language.RU: "👁 Вы назначены наблюдателем.",
        Language.EN: "👁 You have been assigned as a viewer.",
    },
    "role_notif_super_admin": {
        Language.UZ: "⚙️ Siz super administrator sifatida tayinlandingiz.",
        Language.RU: "⚙️ Вы назначены супер-администратором.",
        Language.EN: "⚙️ You have been assigned as a super administrator.",
    },
    "role_notif_applicant": {
        Language.UZ: "ℹ️ Sizning xodim rolingiz olib tashlandi. Endi siz abituriyent sifatidasiz.",
        Language.RU: "ℹ️ Ваша роль сотрудника снята. Теперь вы абитуриент.",
        Language.EN: "ℹ️ Your staff role was removed. You are now an applicant.",
    },
    "role_blocked_user": {
        Language.UZ: "🚫 Sizning botga kirishingiz vaqtincha cheklangan.",
        Language.RU: "🚫 Ваш доступ к боту временно ограничен.",
        Language.EN: "🚫 Your access to the bot is temporarily restricted.",
    },
    "role_unblocked_user": {
        Language.UZ: "✅ Botga kirish qayta tiklandi.",
        Language.RU: "✅ Доступ к боту восстановлен.",
        Language.EN: "✅ Bot access has been restored.",
    },

    # ── Team management (Super Admin) ─────────────────────────────────────────
    "sa_btn_back_settings": {
        Language.UZ: "⬅️ Sozlamalar",
        Language.RU: "⬅️ Настройки",
        Language.EN: "⬅️ Settings",
    },
    "team_title": {
        Language.UZ: "👥 <b>Jamoa ({count} ta)</b>",
        Language.RU: "👥 <b>Команда ({count})</b>",
        Language.EN: "👥 <b>Team ({count})</b>",
    },
    "team_empty": {Language.UZ: "Hali xodim yo'q", Language.RU: "Сотрудников пока нет", Language.EN: "No staff yet"},
    "team_tap_hint": {
        Language.UZ: "Xodimni boshqarish uchun ustiga bosing:",
        Language.RU: "Нажмите на сотрудника для управления:",
        Language.EN: "Tap a staff member to manage:",
    },
    "team_btn_assign": {Language.UZ: "➕ Rol tayinlash", Language.RU: "➕ Назначить роль", Language.EN: "➕ Assign role"},
    "team_btn_search": {Language.UZ: "🔍 Qidirish", Language.RU: "🔍 Поиск", Language.EN: "🔍 Search"},
    "team_assign_prompt": {
        Language.UZ: "👥 <b>Rol tayinlash</b>\n\nTelegram ID yoki @username kiriting:",
        Language.RU: "👥 <b>Назначение роли</b>\n\nВведите Telegram ID или @username:",
        Language.EN: "👥 <b>Assign role</b>\n\nEnter Telegram ID or @username:",
    },
    "team_search_prompt": {
        Language.UZ: "🔍 Telegram ID yoki @username kiriting:",
        Language.RU: "🔍 Введите Telegram ID или @username:",
        Language.EN: "🔍 Enter Telegram ID or @username:",
    },
    "team_user_manage_hint": {
        Language.UZ: "Rolni o'zgartiring, jamoadan olib tashlang yoki kirishni bloklang:",
        Language.RU: "Измените роль, удалите из команды или заблокируйте доступ:",
        Language.EN: "Change role, remove from team, or block access:",
    },
    "team_btn_remove": {
        Language.UZ: "🗑 Jamoadan olib tashlash",
        Language.RU: "🗑 Удалить из команды",
        Language.EN: "🗑 Remove from team",
    },
    "team_btn_block": {
        Language.UZ: "🚫 Kirishni bloklash",
        Language.RU: "🚫 Заблокировать доступ",
        Language.EN: "🚫 Block access",
    },
    "team_btn_unblock": {
        Language.UZ: "🔓 Blokdan chiqarish",
        Language.RU: "🔓 Разблокировать",
        Language.EN: "🔓 Unblock",
    },
    "team_btn_back_list": {
        Language.UZ: "⬅️ Jamoa ro'yxati",
        Language.RU: "⬅️ Список команды",
        Language.EN: "⬅️ Team list",
    },
    "team_status_active": {Language.UZ: "✅ Faol", Language.RU: "✅ Активен", Language.EN: "✅ Active"},
    "team_status_blocked": {Language.UZ: "🚫 Bloklangan", Language.RU: "🚫 Заблокирован", Language.EN: "🚫 Blocked"},
    "team_cannot_demote_self": {
        Language.UZ: "❌ O'z rolingizni pasaytira olmaysiz",
        Language.RU: "❌ Нельзя понизить собственную роль",
        Language.EN: "❌ You cannot demote your own role",
    },
    "team_invalid_role": {Language.UZ: "❌ Noto'g'ri rol", Language.RU: "❌ Неверная роль", Language.EN: "❌ Invalid role"},
    "team_cannot_remove_self": {
        Language.UZ: "❌ O'zingizni jamoadan olib tashlay olmaysiz",
        Language.RU: "❌ Нельзя удалить себя из команды",
        Language.EN: "❌ You cannot remove yourself from the team",
    },
    "team_already_applicant": {
        Language.UZ: "ℹ️ Foydalanuvchi allaqachon abituriyent",
        Language.RU: "ℹ️ Пользователь уже абитуриент",
        Language.EN: "ℹ️ User is already an applicant",
    },
    "team_removed_ok": {
        Language.UZ: "✅ Jamoadan olib tashlandi",
        Language.RU: "✅ Удалён из команды",
        Language.EN: "✅ Removed from team",
    },
    "team_cannot_block_self": {
        Language.UZ: "❌ O'zingizni bloklay olmaysiz",
        Language.RU: "❌ Нельзя заблокировать себя",
        Language.EN: "❌ You cannot block yourself",
    },
    "team_blocked_ok": {Language.UZ: "🚫 Bloklandi", Language.RU: "🚫 Заблокирован", Language.EN: "🚫 Blocked"},
    "team_unblocked_ok": {Language.UZ: "✅ Blokdan chiqarildi", Language.RU: "✅ Разблокирован", Language.EN: "✅ Unblocked"},
    "team_role_label_operator": {Language.UZ: "👨‍💼 Operator", Language.RU: "👨‍💼 Оператор", Language.EN: "👨‍💼 Operator"},
    "team_role_label_admin": {Language.UZ: "🛡 Admin", Language.RU: "🛡 Админ", Language.EN: "🛡 Admin"},
    "team_role_label_finance": {Language.UZ: "💰 Finance", Language.RU: "💰 Финансы", Language.EN: "💰 Finance"},
    "team_role_label_viewer": {Language.UZ: "👁 Viewer", Language.RU: "👁 Наблюдатель", Language.EN: "👁 Viewer"},
    "team_role_label_super_admin": {Language.UZ: "⚙️ Super Admin", Language.RU: "⚙️ Super Admin", Language.EN: "⚙️ Super Admin"},
    "team_user_card": {
        Language.UZ: "👤 <b>{name}</b>\nID: <code>{uid}</code>\nRol: <b>{role}</b>\nHolat: {status}\n\n{hint}",
        Language.RU: "👤 <b>{name}</b>\nID: <code>{uid}</code>\nРоль: <b>{role}</b>\nСтатус: {status}\n\n{hint}",
        Language.EN: "👤 <b>{name}</b>\nID: <code>{uid}</code>\nRole: <b>{role}</b>\nStatus: {status}\n\n{hint}",
    },
    "team_role_changed": {
        Language.UZ: "✅ Rol: {role}",
        Language.RU: "✅ Роль: {role}",
        Language.EN: "✅ Role: {role}",
    },
    "team_more_staff": {
        Language.UZ: "\n\n... va yana {count} ta",
        Language.RU: "\n\n... и ещё {count}",
        Language.EN: "\n\n... and {count} more",
    },
    "team_blocked_summary": {
        Language.UZ: "\n\n🚫 Bloklangan: {count} ta",
        Language.RU: "\n\n🚫 Заблокировано: {count}",
        Language.EN: "\n\n🚫 Blocked: {count}",
    },
    "team_assign_hint": {
        Language.UZ: "<i>(Foydalanuvchi avval botga /start yuborgan bo'lishi kerak)</i>",
        Language.RU: "<i>(Пользователь должен сначала отправить /start боту)</i>",
        Language.EN: "<i>(User must send /start to the bot first)</i>",
    },
    "sa_stats_title": {
        Language.UZ: "📊 <b>Statistika ko'rinishi</b>\n\nKimga ko'rinsin?",
        Language.RU: "📊 <b>Видимость статистики</b>\n\nКому показывать?",
        Language.EN: "📊 <b>Stats visibility</b>\n\nWho can see stats?",
    },
    "sa_stats_opt_super": {
        Language.UZ: "👁 Faqat Super Admin",
        Language.RU: "👁 Только Super Admin",
        Language.EN: "👁 Super Admin only",
    },
    "sa_stats_opt_admin": {
        Language.UZ: "🛡 Admin va yuqori",
        Language.RU: "🛡 Админ и выше",
        Language.EN: "🛡 Admin and above",
    },
    "sa_stats_opt_operator": {
        Language.UZ: "👨‍💼 Operator va yuqori",
        Language.RU: "👨‍💼 Оператор и выше",
        Language.EN: "👨‍💼 Operator and above",
    },
    "sa_stats_opt_all": {
        Language.UZ: "🌐 Hammaga ko'rinsin",
        Language.RU: "🌐 Всем",
        Language.EN: "🌐 Everyone",
    },
    "team_first_step": {
        Language.UZ: "Bu birinchi qadam",
        Language.RU: "Это первый шаг",
        Language.EN: "This is the first step",
    },
}

TEAM_ROLE_LABEL_KEYS = {
    "operator": "team_role_label_operator",
    "admin": "team_role_label_admin",
    "finance": "team_role_label_finance",
    "viewer": "team_role_label_viewer",
    "super_admin": "team_role_label_super_admin",
}

ROLE_NOTIF_KEYS = {
    "operator": "role_notif_operator",
    "admin": "role_notif_admin",
    "finance": "role_notif_finance",
    "viewer": "role_notif_viewer",
    "super_admin": "role_notif_super_admin",
    "applicant": "role_notif_applicant",
}
