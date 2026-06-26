# alembic/env.py — Entorno de migraciones Alembic
# La URL de la DB proviene de pydantic-settings (sin secretos en el código, vector 3 §2.4).
# Sin migraciones de negocio en el scaffold base (vacío de lógica).
import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy.pool import NullPool

# Importamos settings para obtener la DATABASE_URL desde .env
# (no hay secretos hardcodeados aquí)
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.infrastructure.settings import settings  # noqa: E402

# Config de Alembic
config = context.config

# Inyectar la URL desde pydantic-settings (12-factor, vector 3)
config.set_main_option("sqlalchemy.url", settings.database_url)

# Logging desde alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# MetaData objetivo — se ampliará cuando se definan modelos SQLAlchemy en infrastructure/
# (Arnés 030/050); por ahora None (scaffold vacío).
target_metadata = None


def run_migrations_offline() -> None:
    """Modo offline: genera SQL sin conectarse a la DB."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):  # type: ignore[no-untyped-def]
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Modo online: conexión real (asyncpg)."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    """Punto de entrada online."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
