"""Where each secret comes from, and that neither the app nor the migrations work as superuser."""

import os

import pytest
import sqlalchemy as sa

from src.database import connection as cx


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("DB_PASSWORD_FILE", "DB_PASSWORD", "AI_API_KEY_FILE", "DATABASE_URL"):
        monkeypatch.delenv(name, raising=False)


@pytest.mark.parametrize(
    ("env", "override", "expected"),
    [
        ("dev", None, str(cx.PROJECT_ROOT / "secrets/x.txt")),
        ("prod", None, "/run/secrets/x"),
        ("prod", "/other/place", "/other/place"),
    ],
)
def test_each_environment_has_its_secret(monkeypatch, env, override, expected):
    monkeypatch.setattr(cx, "APP_ENV", env)
    if override:
        monkeypatch.setenv("X_FILE", override)
    assert cx.secret_path("X_FILE", dev_filename="x.txt", prod_name="x") == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [("production", "prod"), ("PROD", "prod"), ("development", "dev"), ("", "dev"), (None, "dev")],
)
def test_app_env_has_only_two_values(value, expected):
    assert cx._canon_env(value) == expected


def test_a_missing_required_secret_says_where_it_looked(monkeypatch, tmp_path):
    monkeypatch.setenv("DB_PASSWORD_FILE", str(tmp_path / "nothing"))
    with pytest.raises(RuntimeError, match="nothing"):
        cx.db_password()


def test_an_optional_secret_is_none_only_if_nobody_named_it(monkeypatch, tmp_path):
    monkeypatch.setattr(cx, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(cx, "APP_ENV", "dev")
    assert cx.ai_api_key() is None
    monkeypatch.setenv("AI_API_KEY_FILE", str(tmp_path / "typo"))
    with pytest.raises(RuntimeError, match="typo"):
        cx.ai_api_key()


@pytest.mark.parametrize("role", ["app_user", "app_owner"])
def test_a_superuser_account_continues_as_the_role(engine, role):
    """`engine` is the superuser of the tests; the role must survive a rollback of the pool."""
    limited = sa.create_engine(os.environ["TEST_DATABASE_URL"], pool_size=1)
    cx.avoid_superuser(limited, role)
    for _ in range(2):
        with limited.connect() as conn:
            assert conn.exec_driver_sql("SELECT current_user").scalar() == role
            conn.rollback()
            assert conn.exec_driver_sql("SELECT current_user").scalar() == role
    limited.dispose()


def test_the_app_session_uses_it(engine, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", os.environ["TEST_DATABASE_URL"])
    from src.database.session import engine as app_engine  # reads the connection when imported

    with app_engine.connect() as conn:
        assert conn.exec_driver_sql("SELECT current_user").scalar() == "app_user"
