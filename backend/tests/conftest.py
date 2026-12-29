import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

TEST_UPLOADS = Path(__file__).resolve().parent / "_uploads"
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["DEMO_MODE"] = "true"
os.environ["OPENAI_API_KEY"] = ""
os.environ["UPLOAD_DIR"] = str(TEST_UPLOADS)
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["EMBEDDING_PROVIDER"] = "local-hash"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from app.core.config import get_settings

get_settings.cache_clear()

from app.database import session as session_module
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models import entities  # noqa: F401

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
session_module.engine = engine
session_module.SessionLocal = TestingSession


@pytest.fixture()
def db_session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    TEST_UPLOADS.mkdir(parents=True, exist_ok=True)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def auth_headers(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "student@example.com", "password": "Password123", "full_name": "Test Student"},
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def sample_pdf_bytes():
    import pymupdf

    document = pymupdf.open()
    page = document.new_page()
    page.insert_text(
        (72, 72),
        "National Merit Scholarship Announcement\n"
        "Organization: Yangon University Scholarship Office\n"
        "Application deadline: 15 March 2027\n"
        "Eligibility: undergraduate students in Myanmar with GPA 3.0 or above.\n"
        "Required documents: academic transcript, recommendation letter, identification card.\n"
        "Application fee: MMK 5000\n"
        "Contact: scholarships@example.edu\n"
        "Apply at https://example.edu/apply\n",
    )
    data = document.tobytes()
    document.close()
    return data
