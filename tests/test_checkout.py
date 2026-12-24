import pytest
from playwright.sync_api import Page, expect


@pytest.mark.regression
def test_user_can_complete_checkout(logged_in_page: Page) -> None:
    """A user buys one item and sees the order confirmation."""
    page = logged_in_page
    page.get_by_role("button", name="Add to cart").first.click()
    page.locator('[data-test="shopping-cart-link"]').click()
    page.get_by_role("button", name="Checkout").click()

    page.get_by_placeholder("First Name").fill("Test")
    page.get_by_placeholder("Last Name").fill("User")
    page.get_by_placeholder("Zip/Postal Code").fill("12345")
    page.get_by_role("button", name="Continue").click()
    page.get_by_role("button", name="Finish").click()

    expect(page.get_by_text("Thank you for your order!")).to_be_visible()
