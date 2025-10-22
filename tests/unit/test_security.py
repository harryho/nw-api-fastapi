import pytest

from app.core import security


def test_password_hashing_roundtrip() -> None:
    password = "S3cureP@ss"
    hashed = security.get_password_hash(password)
    assert security.verify_password(password, hashed)
    assert not security.verify_password("wrong", hashed)


def test_access_token_contains_scopes(monkeypatch: pytest.MonkeyPatch) -> None:
    token = security.create_access_token("user-id", ["viewer"], expires_delta=None)
    payload = security.decode_token(token)
    assert payload["sub"] == "user-id"
    assert payload["scopes"] == ["viewer"]
