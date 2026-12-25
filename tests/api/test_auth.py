import pytest

from tests.api.conftest import API_PASSWORD, API_USER, ApiClient


@pytest.mark.api
@pytest.mark.smoke
def test_health_check(api: ApiClient) -> None:
    """The API is up: /ping answers 201 Created."""
    response = api.get("/ping")

    assert response.status_code == 201


@pytest.mark.api
def test_valid_credentials_return_token(api: ApiClient) -> None:
    """Logging in with the right credentials returns a token."""
    response = api.post("/auth", json={"username": API_USER, "password": API_PASSWORD})

    assert response.status_code == 200
    assert response.json()["token"]


@pytest.mark.api
def test_wrong_password_returns_no_token(api: ApiClient) -> None:
    """Bad credentials give no token.

    This API answers 200 with a 'reason' message instead of 401. That is a design quirk worth
    knowing about, so the test documents the real behaviour.
    """
    response = api.post("/auth", json={"username": API_USER, "password": "wrong"})

    assert "token" not in response.json()
    assert response.json()["reason"] == "Bad credentials"
