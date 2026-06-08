# Amity University Tashkent — Telegram Bot

## Стек
- Python 3.12 + aiogram 3.7
- PostgreSQL 16
- Redis 7
- APScheduler
- Google Sheets API
- Anthropic Claude API

---

## Структура проекта

```
amity_bot/
├── main.py                   # Точка входа
├── config.py                 # Настройки (.env)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
│
├── database/
│   ├── models.py             # SQLAlchemy модели
│   ├── engine.py             # Подключение к БД
│   └── repository.py         # Все операции с БД
│
├── handlers/
│   ├── registration.py       # FSM регистрации (полный поток)
│   ├── menu.py               # FAQ, гайд, статус, консультация
│   ├── admin.py              # Админ-панель
│   └── ai_assistant.py       # AI-ответы через Anthropic
│
├── keyboards/
│   └── keyboards.py          # Все клавиатуры
│
├── locales/
│   └── texts.py              # Все тексты: UZ / RU / EN
│
├── middlewares/
│   └── user_middleware.py    # Авто-создание юзера, инъекция lang
│
├── filters/
│   └── roles.py              # RoleFilter (Admin/Operator/Finance...)
│
├── services/
│   ├── sheets_service.py     # Google Sheets интеграция
│   ├── notification_service.py # Уведомления
│   └── scheduler.py          # Напоминания, cron-задачи
│
└── utils/
    └── states.py             # FSM состояния
```

---

## Тестирование

- [TESTING_CHECKLIST.md](TESTING_CHECKLIST.md) — полный ручной чеклист QA
- [docs/QA_SETUP.md](docs/QA_SETUP.md) — подготовка окружения и тест-аккаунтов
- `python scripts/qa_env_check.py` — проверка `.env`, БД, Redis
- `python -m unittest discover -s tests -v` — автотесты локализации и валидации

---

## Быстрый старт

### 1. Клонировать и настроить

```bash
git clone <repo>
cd amity_bot
cp .env.example .env
# Заполнить .env
```

### 2. Запустить через Docker

```bash
docker-compose up -d
```

### 3. Или запустить локально

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## Настройка .env

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен от @BotFather |
| `DB_HOST / DB_NAME / DB_USER / DB_PASSWORD` | PostgreSQL |
| `REDIS_HOST / REDIS_PORT` | Redis для FSM |
| `SUPER_ADMIN_IDS` | Telegram ID супер-админов через запятую |
| `GOOGLE_SHEET_ID` | ID Google таблицы |
| `GOOGLE_CREDENTIALS_FILE` | Путь к JSON ключу сервис-аккаунта |
| `ANTHROPIC_API_KEY` | API ключ для AI-ответов |
| `PAYME_MERCHANT_ID / PAYME_KEY` | PayMe интеграция |
| `CLICK_MERCHANT_ID / CLICK_KEY` | Click интеграция |

---

## Функциональность

### Абитуриент
- 🌐 Выбор языка (UZ / RU / EN)
- 📝 Полная регистрация с FSM и валидацией
- 🪪 Паспорт: фото или номер
- 📜 Сертификат: IELTS / CEFR / другой / нет
- 📅 Выбор даты экзамена
- 💳 Оплата через PayMe / Click + загрузка чека
- 📊 Статус заявки (14 статусов)
- ❓ FAQ (7 вопросов на 3 языках)
- 📋 Пошаговый гайд по документам
- 🤖 AI-ответы на нестандартные вопросы
- 💬 Контакты приёмной комиссии

### Оператор / Админ
- 📋 Список всех / новых заявок
- 📄 Просмотр документов (паспорт, сертификат, чек)
- ✏️ Изменение статуса (14 статусов)
- 👤 Назначение оператора
- 💬 Добавление комментария
- 📨 Отправка результатов экзамена
- 📊 Статистика по статусам
- 🏆 Лидерборд операторов
- 📢 Broadcast на всех пользователей

### Автоматически
- ⚙️ Авто-назначение оператора (наименее загруженный)
- 📈 Сохранение в Google Sheets
- ⏰ Напоминания о экзамене (за 1 день и в день экзамена)
- ⚠️ Алерты для админов о зависших заявках (>24ч)

---

## Роли

| Роль | Возможности |
|---|---|
| `super_admin` | Всё + broadcast + настройки |
| `admin` | Всё кроме broadcast |
| `operator` | Просмотр/статус/комментарий/результат |
| `finance` | Подтверждение оплат |
| `viewer` | Только просмотр |
| `applicant` | Подача заявки |

Назначить роль: `/admin` → Операторы → выбрать пользователя

---

## Google Sheets настройка

1. Создать сервис-аккаунт в Google Cloud Console
2. Скачать JSON ключ → сохранить как `credentials.json`
3. Дать доступ к таблице: поделиться с email сервис-аккаунта
4. Скопировать ID таблицы из URL в `GOOGLE_SHEET_ID`

---

## Добавление операторов

Через Telegram (только супер-админ):
```
/admin → Операторlar → Добавить → ввести Telegram ID
```

Или напрямую в БД:
```sql
UPDATE users SET role = 'operator' WHERE id = <telegram_id>;
```
