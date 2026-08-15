import os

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

TEST_DATABASE_URL = os.environ["APP_DATABASE_URL"]

engine = create_engine(TEST_DATABASE_URL, future=True)
TestSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def _override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture(autouse=True)
def clean_tables():
    """Чистим таблицы перед каждым тестом — быстрее, чем пересоздавать схему заново."""
    with engine.begin() as conn:
        conn.execute(Base.metadata.tables["tender_status_history"].delete())
        conn.execute(Base.metadata.tables["tenders"].delete())
    yield


@pytest.fixture()
def client():
    return TestClient(app)
