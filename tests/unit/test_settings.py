from app.core.settings import Settings


def test_settings_defaults() -> None:
    settings = Settings()
    assert settings.project_name == "Northwind API"
    assert settings.access_token_expire_minutes == 30
