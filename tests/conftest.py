"""Test env: dummy settings + a throwaway SQLite database. Must run before any `app` import."""
import os
import tempfile

_DB = os.path.join(tempfile.mkdtemp(), "bot_test.db")
os.environ.update({
    "BOT_TOKEN": "123456:TEST", "DATABASE_URL": f"sqlite:///{_DB}", "TECH_API": "http://tech.test/api/v1/bot",
    "CELERY_BROKER_URL": "memory://", "CELERY_RESULT_BACKEND": "cache+memory://",
    "INTERNAL_SECRET": "test-secret", "BOT_USERNAME": "gennis_parent_bot",
})

import pytest  # noqa: E402

from app.db import Base, engine, SessionLocal  # noqa: E402
import app.models  # noqa: E402,F401


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db():
    with SessionLocal() as s:
        yield s
