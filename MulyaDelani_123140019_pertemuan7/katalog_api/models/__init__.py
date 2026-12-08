import os

from dotenv import load_dotenv
from sqlalchemy import engine_from_config
from sqlalchemy.engine import URL
from sqlalchemy.orm import configure_mappers, sessionmaker
import zope.sqlalchemy

from .category import Category
from .meta import Base
from .product import Product

configure_mappers()


def get_database_url():
    """Read the connection URL from the environment or local .env file."""
    load_dotenv()
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "katalog_buku_db"),
    )
    return url.render_as_string(hide_password=False)


def get_engine(settings, prefix="sqlalchemy."):
    return engine_from_config(settings, prefix)


def get_session_factory(engine):
    return sessionmaker(bind=engine)


def get_tm_session(session_factory, transaction_manager):
    dbsession = session_factory()
    zope.sqlalchemy.register(dbsession, transaction_manager=transaction_manager)
    return dbsession


def includeme(config):
    settings = config.get_settings()
    config.include("pyramid_tm")
    engine = settings.get("dbengine")
    if engine is None:
        current_url = str(settings.get("sqlalchemy.url", ""))
        if not current_url.startswith("sqlite:"):
            settings["sqlalchemy.url"] = get_database_url()
        engine = get_engine(settings)

    session_factory = get_session_factory(engine)
    config.registry["dbsession_factory"] = session_factory
    config.add_request_method(
        lambda request: get_tm_session(session_factory, request.tm),
        "dbsession",
        reify=True,
    )
