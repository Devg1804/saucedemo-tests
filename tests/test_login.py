import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_standard_user_can_log_in(logged_in_page: Page) -> None:
    """A valid user logs in and lands on the products page."""

    expect(logged_in_page).to_have_url(re.compile("inventory.html"))
    expect(logged_in_page.get_by_text("Products")).to_be_visible()


LOGIN_ERROR_CASES = [
    pytest.param("locked_out_user", "secret_sauce", "locked out", id="locked-out-user"),
    pytest.param("standard_user", "wrong", "do not match", id="wrong-password"),
    pytest.param("", "secret_sauce", "Username is required", id="empty-username"),
    pytest.param("standard_user", "", "Password is required", id="empty-password"),
]


@pytest.mark.regression
@pytest.mark.parametrize(("username", "password", "expected_error"), LOGIN_ERROR_CASES)
def test_login_shows_error(page: Page, username: str, password: str, expected_error: str) -> None:
    """Invalid logins stay on the login page and show the right error."""
    page.goto("/")
    page.get_by_placeholder("Username").fill(username)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()

    expect(page.locator('[data-test="error"]')).to_contain_text(expected_error)
    expect(page).not_to_have_url(re.compile("inventory.html"))
