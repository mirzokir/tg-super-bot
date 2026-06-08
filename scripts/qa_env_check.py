#!/usr/bin/env python3
"""Pre-flight checks for manual QA. Run from project root: python scripts/qa_env_check.py"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.chdir(ROOT)

FAIL = 0
WARN = 0


def ok(msg: str) -> None:
    print(f"  [OK] {msg}")


def warn(msg: str) -> None:
    global WARN
    WARN += 1
    print(f"  [WARN] {msg}")


def fail(msg: str) -> None:
    global FAIL
    FAIL += 1
    print(f"  [FAIL] {msg}")


def check_files() -> None:
    print("\n--- Files ---")
    if not (ROOT / ".env").exists():
        fail(".env missing — copy from .env.example")
    else:
        ok(".env exists")
    for name in (".env.example", "TESTING_CHECKLIST.md", "docs/QA_SETUP.md"):
        if (ROOT / name).exists():
            ok(name)
        else:
            fail(f"{name} missing")
    creds = ROOT / "credentials.json"
    if creds.exists():
        ok("credentials.json present")
    else:
        warn("credentials.json missing — Google Sheets tests will be skipped")


def check_config() -> None:
    print("\n--- Config ---")
    try:
        from config import settings
    except Exception as e:
        fail(f"Cannot load settings: {e}")
        return

    if not settings.BOT_TOKEN or settings.BOT_TOKEN.startswith("your_"):
        fail("BOT_TOKEN not set")
    else:
        ok("BOT_TOKEN set")

    if not settings.super_admin_list:
        warn("SUPER_ADMIN_IDS empty — super-admin UI tests need IDs")
    else:
        ok(f"SUPER_ADMIN_IDS: {len(settings.super_admin_list)} id(s)")

    if settings.GROUP_CHAT_ID:
        ok(f"GROUP_CHAT_ID={settings.GROUP_CHAT_ID}")
        if settings.NEW_APPS_TOPIC_ID:
            ok(f"NEW_APPS_TOPIC_ID={settings.NEW_APPS_TOPIC_ID}")
    else:
        warn("GROUP_CHAT_ID=0 — group notifications disabled")

    if settings.GOOGLE_SHEET_ID:
        ok("GOOGLE_SHEET_ID set")
    else:
        warn("GOOGLE_SHEET_ID empty")

    print(f"\n--- AI (provider={settings.AI_PROVIDER}) ---")
    if settings.GEMINI_API_KEY:
        ok("GEMINI_API_KEY set")
    else:
        warn("GEMINI_API_KEY empty")
    if settings.ANTHROPIC_API_KEY:
        ok("ANTHROPIC_API_KEY set")
    else:
        warn("ANTHROPIC_API_KEY empty (optional)")
    if settings.OPENROUTER_API_KEY:
        ok("OPENROUTER_API_KEY set")
    else:
        warn("OPENROUTER_API_KEY empty (optional)")
    from services.ai.service import provider_has_api_key
    if provider_has_api_key(settings.AI_PROVIDER):
        ok(f"Active provider '{settings.AI_PROVIDER}' has API key")
    else:
        warn(f"Active provider '{settings.AI_PROVIDER}' has no API key — AI will use fallback")


async def check_postgres() -> None:
    print("\n--- PostgreSQL ---")
    try:
        from sqlalchemy import text
        from database.engine import AsyncSessionLocal

        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        ok("Database connection")
    except Exception as e:
        fail(f"Database: {e}")


async def check_redis() -> None:
    print("\n--- Redis ---")
    from config import settings

    if not settings.REDIS_ENABLED:
        warn("REDIS_ENABLED=false — FSM uses MemoryStorage")
        return
    try:
        import redis.asyncio as redis

        client = redis.from_url(settings.redis_url)
        await client.ping()
        await client.aclose()
        ok("Redis ping")
    except Exception as e:
        warn(f"Redis unavailable ({e}) — bot will use MemoryStorage")


def check_imports() -> None:
    print("\n--- Python modules ---")
    modules = [
        "main",
        "handlers.registration",
        "handlers.menu",
        "handlers.admin",
        "handlers.superadmin",
        "handlers.ai_assistant",
        "services.scheduler",
    ]
    for mod in modules:
        try:
            __import__(mod)
            ok(mod)
        except Exception as e:
            fail(f"{mod}: {e}")


def check_dirs() -> None:
    print("\n--- Directories ---")
    from config import settings

    for d in (settings.UPLOAD_DIR, "logs"):
        p = ROOT / d
        p.mkdir(parents=True, exist_ok=True)
        ok(str(p))


async def main() -> int:
    print("Amity Bot — QA environment check")
    check_files()
    check_config()
    check_imports()
    check_dirs()
    await check_postgres()
    await check_redis()

    print("\n--- Summary ---")
    if FAIL:
        print(f"  {FAIL} failure(s), {WARN} warning(s) — fix FAIL items before QA")
        return 1
    if WARN:
        print(f"  All critical checks passed; {WARN} warning(s)")
    else:
        print("  All checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
