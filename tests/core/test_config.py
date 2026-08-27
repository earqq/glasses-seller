import os

import pytest
from pydantic import ValidationError

from app.core.config import Settings

REQUIRED_ENV_VARS = {
    "ANTHROPIC_API_KEY": "test-anthropic-key",
    "MONGODB_URI": "mongodb://localhost:27017",
    "MONGODB_DB_NAME": "test-db",
    "WHATSAPP_ACCESS_TOKEN": "test-whatsapp-token",
    "WHATSAPP_PHONE_NUMBER_ID": "test-whatsapp-phone-number-id",
    "WHATSAPP_APP_SECRET": "test-whatsapp-app-secret",
    "WHATSAPP_VERIFY_TOKEN": "test-whatsapp-verify-token",
}


def test_settings_constructs_when_all_required_env_vars_present():
    settings = Settings()

    assert settings.anthropic_api_key == os.environ["ANTHROPIC_API_KEY"]
    assert settings.mongodb_uri == os.environ["MONGODB_URI"]
    assert settings.mongodb_db_name == os.environ["MONGODB_DB_NAME"]
    assert settings.whatsapp_access_token == os.environ["WHATSAPP_ACCESS_TOKEN"]
    assert (
        settings.whatsapp_phone_number_id
        == os.environ["WHATSAPP_PHONE_NUMBER_ID"]
    )
    assert settings.whatsapp_app_secret == os.environ["WHATSAPP_APP_SECRET"]
    assert settings.whatsapp_verify_token == os.environ["WHATSAPP_VERIFY_TOKEN"]


def test_settings_raises_when_required_env_var_missing(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
