import os

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page

# Local runs: copy the values from the .env file into the environment.
# CI runs: there is no .env file, so this line quietly does nothing and the
# values come from the workflow instead. It never overwrites a value that is
# already set, so CI settings always win.
load_dotenv()


def _require_env(name: str) -> str:
    """Return an environment variable, or fail the test with a clear message."""
    value = os.environ.get(name, "")
    if not value:
        pytest.fail(
            f"{name} is not set. Locally: add it to .env. "
            "In CI: add it under Settings > Secrets and variables > Actions.",
            pytrace=False,
        )
    return value


@pytest.fixture
def logged_in_page(page: Page) -> Page:
    """Return a page already logged in as the standard user."""
    user = _require_env("SAUCE_USER")
    password = _require_env("SAUCE_PASSWORD")
    page.goto("/")
    page.get_by_placeholder("Username").fill(user)
    page.get_by_placeholder("Password").fill(password)
    page.get_by_role("button", name="Login").click()
    return page

