import re

import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_homepage_title(page: Page) -> None:
    """The Saucedemo login page loads and shows the 'Swag Labs' title."""
    page.goto("/")

    expect(page).to_have_title(re.compile("Swag Labs"))
