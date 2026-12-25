from collections.abc import Callable
from typing import Any

import pytest

from tests.api.conftest import ApiClient

CreateBooking = Callable[..., int]


def _auth(token: str) -> dict[str, str]:
    """restful-booker reads the token from a Cookie header."""
    return {"Cookie": f"token={token}"}


@pytest.mark.api
@pytest.mark.regression
def test_create_booking_returns_what_was_sent(
    api: ApiClient, create_booking: CreateBooking, booking_payload: dict[str, Any]
) -> None:
    """POST /booking answers 200 and echoes the booking back with a new id."""
    booking_id = create_booking()

    response = api.get(f"/booking/{booking_id}")

    assert response.status_code == 200
    assert response.json() == booking_payload


@pytest.mark.api
@pytest.mark.regression
def test_booking_has_expected_fields_and_types(
    api: ApiClient, create_booking: CreateBooking
) -> None:
    """Contract check: every field is present with the right type."""
    body = api.get(f"/booking/{create_booking()}").json()

    assert isinstance(body["firstname"], str)
    assert isinstance(body["lastname"], str)
    assert isinstance(body["totalprice"], int)
    assert isinstance(body["depositpaid"], bool)
    assert set(body["bookingdates"]) == {"checkin", "checkout"}


@pytest.mark.api
@pytest.mark.regression
def test_new_booking_appears_in_list(api: ApiClient, create_booking: CreateBooking) -> None:
    """A created booking can be found by filtering the list on its name."""
    booking_id = create_booking(firstname="Uniquefirst", lastname="Uniquelast")

    response = api.get("/booking", params={"firstname": "Uniquefirst", "lastname": "Uniquelast"})

    assert response.status_code == 200
    assert {"bookingid": booking_id} in response.json()


@pytest.mark.api
@pytest.mark.regression
def test_update_booking_with_put(
    api: ApiClient,
    auth_token: str,
    create_booking: CreateBooking,
    booking_payload: dict[str, Any],
) -> None:
    """PUT replaces the whole booking (needs the token)."""
    booking_id = create_booking()
    updated = {**booking_payload, "firstname": "Changed", "totalprice": 999}

    response = api.put(f"/booking/{booking_id}", json=updated, headers=_auth(auth_token))

    assert response.status_code == 200
    assert api.get(f"/booking/{booking_id}").json() == updated


@pytest.mark.api
@pytest.mark.regression
def test_partial_update_with_patch(
    api: ApiClient, auth_token: str, create_booking: CreateBooking
) -> None:
    """PATCH changes only the fields you send."""
    booking_id = create_booking(firstname="Before", lastname="Same")

    response = api.patch(
        f"/booking/{booking_id}", json={"firstname": "After"}, headers=_auth(auth_token)
    )

    assert response.status_code == 200
    body = api.get(f"/booking/{booking_id}").json()
    assert body["firstname"] == "After"
    assert body["lastname"] == "Same"


@pytest.mark.api
@pytest.mark.regression
def test_delete_booking_then_get_returns_404(
    api: ApiClient, auth_token: str, create_booking: CreateBooking
) -> None:
    """After DELETE the booking is gone (201 Created is what this API returns for a delete)."""
    booking_id = create_booking()

    delete_response = api.delete(f"/booking/{booking_id}", headers=_auth(auth_token))

    assert delete_response.status_code == 201
    assert api.get(f"/booking/{booking_id}").status_code == 404


@pytest.mark.api
@pytest.mark.regression
def test_delete_without_token_is_forbidden(api: ApiClient, create_booking: CreateBooking) -> None:
    """Negative test: no token means 403 and the booking survives."""
    booking_id = create_booking()

    response = api.delete(f"/booking/{booking_id}")

    assert response.status_code == 403
    assert api.get(f"/booking/{booking_id}").status_code == 200


@pytest.mark.api
@pytest.mark.regression
def test_get_unknown_booking_returns_404(api: ApiClient) -> None:
    """Negative test: asking for an id that does not exist gives 404."""
    assert api.get("/booking/999999999").status_code == 404


@pytest.mark.api
@pytest.mark.regression
def test_create_booking_with_missing_fields_is_rejected(api: ApiClient) -> None:
    """Negative test: an incomplete body must not create a booking.

    The server answers 500 here (a real API would say 400). The test accepts any 4xx/5xx so it
    keeps passing if that bug is fixed, but fails if the bad booking is accepted.
    """
    response = api.post("/booking", json={"firstname": "OnlyThis"})

    assert response.status_code >= 400
