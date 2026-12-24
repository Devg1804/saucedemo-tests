import pytest
import re
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_standard_user_can_log_in(logged_in_page: Page) -> None:
    """A valid user logs in and lands on the products page."""

    # expect(logged_in_page).to_have_url(re.compile("inventory.html"))
    re.compile("inventory-broken.html")
    expect(logged_in_page.get_by_text("Products")).to_be_visible()


# def test_wrong_user_login(page: Page) -> None:
#     """Login with incorrect username and password and verify error."""

#     page.goto("/")

#     page.get_by_placeholder("Username").fill("wrong_user")
#     page.get_by_placeholder("Password").fill("wrong_password")

#     page.get_by_role("button", name="Login").click()

#     error_message = page.get_by_role("heading", name="Epic sadface: Username and password do not match any user in this service")

#     expect(error_message).to_be_visible()