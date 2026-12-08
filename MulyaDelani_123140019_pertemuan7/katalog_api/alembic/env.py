import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from katalog_api.models import Base, Category, Product, get_database_url

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _database_url():
    settings = config.get_section(config.config_ini_section) or {}
    current_url = str(settings.get("sqlalchemy.url", ""))
    ini_name = os.path.basename(config.config_file_name or "")
    if ini_name == "testing.ini" or current_url.startswith("sqlite:"):
        return current_url
    return get_database_url()


def run_migrations_offline():
    context.configure(
        url=_database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    section = dict(config.get_section(config.config_ini_section))
    section["sqlalchemy.url"] = _database_url()
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()
    connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
