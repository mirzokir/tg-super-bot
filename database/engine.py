from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import text
from loguru import logger

from config import settings
from database.models import Base
from database.migrate import run_schema_migrations

engine = create_async_engine(
    settings.db_url,
    echo=False,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await run_schema_migrations(conn)
    async with AsyncSessionLocal() as session:
        from services.content_settings import seed_default_content
        await seed_default_content(session)
    logger.info("✅ Database initialized")


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
