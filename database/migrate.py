"""
Lightweight schema migrations for existing PostgreSQL databases.

SQLAlchemy create_all() does not alter existing tables; this module applies
safe, idempotent changes when the code model has moved ahead of the DB.
"""
from sqlalchemy import text, inspect as sa_inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.asyncio import AsyncConnection
from loguru import logger

from database.models import Base


async def run_schema_migrations(conn: AsyncConnection) -> None:
    await _migrate_passport_file_ids(conn)
    await _migrate_direction_column(conn)
    await _sync_missing_columns(conn)


async def _column_exists(conn: AsyncConnection, table: str, column: str) -> bool:
    val = await conn.scalar(
        text("""
            SELECT 1 FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = :table
              AND column_name = :column
            LIMIT 1
        """),
        {"table": table, "column": column},
    )
    return bool(val)


async def _sync_missing_columns(conn: AsyncConnection) -> None:
    """Add any model column missing from an existing table (idempotent)."""
    dialect = postgresql.dialect()
    for table in Base.metadata.sorted_tables:
        if table.name not in (
            "applications", "users", "application_logs", "operator_stats",
            "bot_settings", "reminders", "broadcasts", "news_posts",
            "broadcast_recipients", "scheduled_broadcasts",
        ):
            continue
        if not await _table_exists(conn, table.name):
            continue
        for column in table.columns:
            if await _column_exists(conn, table.name, column.name):
                continue
            pg_type = column.type.compile(dialect=dialect)
            nullable = "NULL" if column.nullable else "NOT NULL"
            default_sql = ""
            if column.server_default is not None:
                default_sql = f" DEFAULT {column.server_default.arg}"
            elif column.default is not None and hasattr(column.default, "arg"):
                arg = column.default.arg
                if isinstance(arg, bool):
                    default_sql = f" DEFAULT {'true' if arg else 'false'}"
                elif isinstance(arg, (int, float)):
                    default_sql = f" DEFAULT {arg}"
            stmt = (
                f"ALTER TABLE {table.name} "
                f"ADD COLUMN {column.name} {pg_type}{default_sql} {nullable}"
            )
            await conn.execute(text(stmt))
            logger.info(f"🔄 Added column {table.name}.{column.name} ({pg_type})")


async def _table_exists(conn: AsyncConnection, table: str) -> bool:
    val = await conn.scalar(
        text("""
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = 'public' AND table_name = :table
            LIMIT 1
        """),
        {"table": table},
    )
    return bool(val)


async def _migrate_passport_file_ids(conn: AsyncConnection) -> None:
    """passport_file_id (single) → passport_file_ids (JSON list)."""
    if not await _table_exists(conn, "applications"):
        return

    has_old = await _column_exists(conn, "applications", "passport_file_id")
    has_new = await _column_exists(conn, "applications", "passport_file_ids")

    if has_old and not has_new:
        await conn.execute(text(
            "ALTER TABLE applications RENAME COLUMN passport_file_id TO passport_file_ids"
        ))
        logger.info("🔄 Migrated: passport_file_id → passport_file_ids")
        has_new = True

    if has_new:
        await conn.execute(text("""
            UPDATE applications
            SET passport_file_ids = json_build_array(passport_file_ids)::text
            WHERE passport_file_ids IS NOT NULL
              AND trim(passport_file_ids) <> ''
              AND left(trim(passport_file_ids), 1) <> '['
        """))


async def _migrate_direction_column(conn: AsyncConnection) -> None:
    """Direction enum → VARCHAR(200) for dynamic programs."""
    if not await _column_exists(conn, "applications", "direction"):
        return
    col_type = await conn.scalar(
        text("""
            SELECT data_type FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = 'applications'
              AND column_name = 'direction'
        """)
    )
    if col_type and col_type != "character varying":
        await conn.execute(text("""
            ALTER TABLE applications
            ALTER COLUMN direction TYPE VARCHAR(200) USING direction::text
        """))
        logger.info("🔄 Migrated: applications.direction → VARCHAR(200)")
