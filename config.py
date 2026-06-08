from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    BOT_TOKEN: str

    # PostgreSQL
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "amity_bot"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = ""

    # Redis (FSM). Set REDIS_ENABLED=false in .env to skip Redis entirely.
    REDIS_ENABLED: bool = True
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""

    # AI — default provider: gemini (cheapest for testing)
    AI_PROVIDER: str = "gemini"
    AI_MAX_TOKENS: int = 250
    AI_TEMPERATURE: float = 0.2
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-3-5-haiku-latest"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-flash"
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "google/gemini-2.0-flash-exp:free"

    # Admins
    SUPER_ADMIN_IDS: str = ""

    # Google
    GOOGLE_SHEET_ID: str = ""
    GOOGLE_CREDENTIALS_FILE: str = "credentials.json"

    # Payment
    PAYME_MERCHANT_ID: str = ""
    PAYME_KEY: str = ""
    CLICK_MERCHANT_ID: str = ""
    CLICK_SERVICE_ID: str = ""
    CLICK_KEY: str = ""

    # Files
    MAX_FILE_SIZE_MB: int = 5
    UPLOAD_DIR: str = "uploads/"

    # Telegram group for admission team (Topics must be enabled)
    GROUP_CHAT_ID: int = 0          # e.g. -1001234567890
    # Forum topic thread id (message_thread_id), NOT topic number 1/2/3. Use 0 = main chat.
    NEW_APPS_TOPIC_ID: int = 0
    # Forum topic for broadcast archive ("Отправленные рассылки")
    BROADCASTS_TOPIC_ID: int = 0

    # Default payment amount in UZS (overridden via Super Admin panel)
    DEFAULT_PAYMENT_AMOUNT: int = 200000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def db_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def redis_url(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/0"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    @property
    def super_admin_list(self) -> List[int]:
        if not self.SUPER_ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.SUPER_ADMIN_IDS.split(",") if x.strip()]


settings = Settings()
