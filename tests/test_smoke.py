import re

from playwright.sync_api import Page, expect

BASE_URL = "https://www.saucedemo.com"


def test_homepage_title(page: Page) -> None:
    """The Saucedemo login page loads and shows the 'Swag Labs' title."""
    page.goto(BASE_URL)

    # Expect a title "Swag Labs" a substring
    expect(page).to_have_title(re.compile("Swag Labs"))


