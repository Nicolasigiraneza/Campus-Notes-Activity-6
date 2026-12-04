import os
import pytest

os.environ.setdefault("DB_HOST", "localhost")
os.environ.setdefault("DB_PORT", "5433")
os.environ.setdefault("POSTGRES_DB", "campus_notes_test")
os.environ.setdefault("POSTGRES_USER", "test_user")
os.environ.setdefault("POSTGRES_PASSWORD", "test_password")

import app as app_module


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True

    with app_module.app.test_client() as test_client:
        yield test_client


@pytest.fixture
def clean_db():
    app_module.init_db()

    with app_module.get_db_connection() as conn:
        conn.execute("TRUNCATE TABLE notes RESTART IDENTITY")

    yield
