import os

os.environ["DATABASE_URL"] = "postgresql+psycopg2://postgres:postgres@db:5432/contacts"
os.environ["JWT_SECRET_KEY"] = "testsecret"
os.environ["VERIFY_SECRET"] = "verifysecret"
os.environ["REDIS_URL"] = "redis://redis:6379/0"

import pytest
from fastapi.testclient import TestClient
from alembic import command
from alembic.config import Config
from app.main import app

def _alembic_upgrade_head():
    """Apply migrations to test database."""
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
    command.upgrade(cfg, "head")

@pytest.fixture(scope="session", autouse=True)
def migrate_db_once():
    """Ensure DB schema is migrated before tests."""
    _alembic_upgrade_head()
    yield

@pytest.fixture(scope="session")
def client():
    """Provide a FastAPI TestClient."""
    with TestClient(app) as c:
        yield c
