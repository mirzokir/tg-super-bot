# Совместная работа через Git

## Первый запуск у нового разработчика

```bash
git clone <URL-репозитория>
cd amity_bot
cp .env.example .env
# Заполнить .env (токены и пароли не хранятся в Git)
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python main.py
```

Секреты (`credentials.json`, API-ключи) передаются отдельно — через менеджер паролей или защищённый канал, не через репозиторий.

## Ветки

| Ветка | Назначение |
|-------|------------|
| `main` | Стабильная версия, готовая к деплою |
| `feature/<задача>` | Новая функция или доработка |
| `fix/<задача>` | Исправление бага |

## Типичный цикл задачи

```bash
git checkout main
git pull origin main
git checkout -b feature/название-задачи

# ... правки, коммиты ...

git push -u origin feature/название-задачи
```

Создайте Pull Request / Merge Request в GitHub или GitLab. После ревью — merge в `main`.

## Правила

- Не коммитить `.env`, `credentials.json`, логи, `.venv`, `uploads/`.
- Перед push: `python -m unittest discover -s tests -v` (по возможности).
- Один PR — одна логическая задача.
- Конфликты решать в своей ветке до merge.

## Доступ второму разработчику

Владелец репозитория на GitHub/GitLab:

1. **Settings → Collaborators / Members** → пригласить по email или username.
2. Второй разработчик принимает приглашение и клонирует репозиторий.

Для приватного репозитория обоим нужен SSH-ключ или Personal Access Token для `git push`.
