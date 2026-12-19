import re
from playwright.sync_api import Page, expect

# Read the saucedemo website title
def test_homepage_title(page: Page):
    page.goto("https://saucedemo.com")

    # Expect a title "Swag Labs" a substring
    expect(page).to_have_title(re.compile("Swag Labs"))


