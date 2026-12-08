import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from webtest import TestApp

from katalog_api import main
from katalog_api.models import Base


@pytest.fixture
def test_app():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    app = main({}, dbengine=engine)
    try:
        yield TestApp(app)
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
