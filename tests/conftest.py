import os
import re

import pytest
from dotenv import load_dotenv
from playwright.sync_api import Page, expect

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
def logged_in_page(page: Page, base_url: str) -> Page:
    """Return a page that is already logged in, without using the login form."""
    user = _require_env("SAUCE_USER")
    page.context.add_cookies([{"name": "session-username", "value": user, "url": base_url}])
    page.goto("/inventory.html")
    expect(page).to_have_url(re.compile("inventory.html"))
    return page
