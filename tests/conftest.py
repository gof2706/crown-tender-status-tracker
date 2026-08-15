import os

import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

os.environ.setdefault(
    "APP_DATABASE_URL",
    "postgresql+psycopg2://testuser:testpass@localhost:55432/tender_status_tracker",
)

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.redis_client import get_redis  # noqa: E402

TEST_DATABASE_URL = os.environ["APP_DATABASE_URL"]

engine = create_engine(TEST_DATABASE_URL, future=True)
TestSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

# fakeredis вместо реального Redis — тесты не должны зависеть от поднятого
# внешнего сервиса и не должны быть медленнее из-за сетевого I/O.
_fake_redis = fakeredis.FakeStrictRedis(decode_responses=True)


def _override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


def _override_get_redis():
    yield _fake_redis


app.dependency_overrides[get_db] = _override_get_db
app.dependency_overrides[get_redis] = _override_get_redis


@pytest.fixture(autouse=True)
def clean_state():
    """Чистим таблицы и кеш перед каждым тестом — тесты не должны зависеть друг от друга."""
    with engine.begin() as conn:
        conn.execute(Base.metadata.tables["tender_status_history"].delete())
        conn.execute(Base.metadata.tables["tenders"].delete())
    _fake_redis.flushall()
    yield


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def redis_client():
    return _fake_redis
