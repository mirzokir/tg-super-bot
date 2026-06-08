# Подготовка окружения для тестирования Amity Bot

Используйте этот документ вместе с [TESTING_CHECKLIST.md](../TESTING_CHECKLIST.md).

## 1. Копирование конфигурации

```bash
cp .env.example .env
# Заполните BOT_TOKEN, DB_*, SUPER_ADMIN_IDS и при необходимости интеграции
```

Проверка окружения без запуска бота:

```bash
python scripts/qa_env_check.py
```

## 2. Запуск инфраструктуры

**Docker (рекомендуется):**

```bash
docker-compose up -d
docker-compose ps
```

**Локально:** PostgreSQL 16, Redis 7, затем `python main.py`.

После старта смотрите `logs/bot.log`: подключение Redis, проверка `GROUP_CHAT_ID` / темы форума.

## 3. Тестовые Telegram-аккаунты

Заведите таблицу (можно копировать в Excel/Notion):

| Роль | Telegram ID | Username | Назначение |
|------|-------------|----------|------------|
| applicant | | | Регистрация, меню, статус |
| viewer | | | Только просмотр в `/admin` |
| operator | | | Заявки, статусы, комментарии |
| finance | | | Раздел «Платежи» |
| admin | | | Полная админка без broadcast |
| super_admin | в `SUPER_ADMIN_IDS` | | Broadcast, `sa:*`, настройки |

### Назначение ролей в БД

После первого `/start` пользователь появится в `users`. Назначить роль:

```sql
UPDATE users SET role = 'operator' WHERE id = <TELEGRAM_ID>;
-- viewer | finance | admin | super_admin
```

Или через бот: `/admin` → Супер-админ → Команда → Назначить роль.

### Блокировка (негативный тест)

```sql
UPDATE users SET is_blocked = true WHERE id = <TELEGRAM_ID>;
```

Ожидание: сообщение «Kirish cheklangan», обработчики не вызываются.

## 4. Группа приёмной комиссии

1. Создайте супергруппу, включите **Topics** (форум).
2. Добавьте бота администратором (право писать в темы).
3. Создайте тему «Новые заявки».
4. Узнайте `GROUP_CHAT_ID` и `message_thread_id` темы (@RawDataBot — переслать сообщение из темы).
5. В `.env`: `GROUP_CHAT_ID=-100...`, `NEW_APPS_TOPIC_ID=<thread_id>`.

Если `GROUP_CHAT_ID=0`, карточки заявок в группу не отправляются (допустимо для части тестов).

## 5. Google Sheets

1. Сервис-аккаунт Google Cloud → JSON ключ → `credentials.json` в корне проекта.
2. Таблица расшарена на email сервис-аккаунта.
3. `GOOGLE_SHEET_ID` из URL таблицы.

Без credentials бот не должен падать при подтверждении заявки — строка в Sheets просто не появится.

## 6. Даты экзамена и контент

Под супер-админом:

- `sa:exam_dates` — хотя бы 2 даты в формате `DD.MM.YYYY`
- `sa:payment_amount`, QR PayMe/Click — для шага оплаты
- Программы (`sa:programs`) — если список направлений пуст

## 7. Чеклист готовности (prep-env)

- [ ] `.env` заполнен, `qa_env_check.py` без критических ошибок
- [ ] PostgreSQL и Redis доступны (или `REDIS_ENABLED=false` осознанно)
- [ ] 5+ тест-аккаунтов с назначенными ролями
- [ ] `SUPER_ADMIN_IDS` содержит ID супер-админа
- [ ] Группа/тема настроены (или отключены осознанно)
- [ ] `credentials.json` + Sheet (или пропуск интеграции Sheets)
- [ ] Даты экзамена в БД

Далее: [TESTING_CHECKLIST.md](../TESTING_CHECKLIST.md).
