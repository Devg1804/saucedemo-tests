"""Fixtures for the API tests (restful-booker practice API)."""

import os
from collections.abc import Callable, Iterator
from typing import Any

import pytest
import requests

# restful-booker is a public practice API, so these defaults are not secrets.
API_BASE_URL = os.environ.get("API_BASE_URL", "https://restful-booker.herokuapp.com")
API_USER = os.environ.get("API_USER", "admin")
API_PASSWORD = os.environ.get("API_PASSWORD", "password123")
TIMEOUT_SECONDS = 20


class ApiClient:
    """Thin wrapper around requests.Session: one base URL, JSON headers, a timeout."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(
            {"Content-Type": "application/json", "Accept": "application/json"}
        )

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", TIMEOUT_SECONDS)
        return self.session.request(method, f"{self.base_url}{path}", **kwargs)

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def patch(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)


@pytest.fixture(scope="session")
def api() -> Iterator[ApiClient]:
    """An unauthenticated API client shared by the whole run."""
    client = ApiClient(API_BASE_URL)
    yield client
    client.session.close()


@pytest.fixture(scope="session")
def auth_token(api: ApiClient) -> str:
    """Log in once per run and return the token that admin-only calls need."""
    response = api.post("/auth", json={"username": API_USER, "password": API_PASSWORD})
    assert response.status_code == 200
    token = response.json().get("token")
    assert token, f"No token in auth response: {response.text}"
    return str(token)


@pytest.fixture
def booking_payload() -> dict[str, Any]:
    """A valid booking body. Tests copy and change it instead of retyping it."""
    return {
        "firstname": "Dev",
        "lastname": "Tester",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {"checkin": "2026-03-01", "checkout": "2026-03-05"},
        "additionalneeds": "Breakfast",
    }


@pytest.fixture
def create_booking(
    api: ApiClient, auth_token: str, booking_payload: dict[str, Any]
) -> Iterator[Callable[..., int]]:
    """Factory that creates a booking and deletes every booking it made afterwards.

    Cleaning up after yourself keeps tests independent and stops them filling a shared server.
    """
    created_ids: list[int] = []

    def _create(**overrides: Any) -> int:
        body = {**booking_payload, **overrides}
        response = api.post("/booking", json=body)
        assert response.status_code == 200, response.text
        booking_id = int(response.json()["bookingid"])
        created_ids.append(booking_id)
        return booking_id

    yield _create

    for booking_id in created_ids:
        api.delete(f"/booking/{booking_id}", headers={"Cookie": f"token={auth_token}"})
