from playwright.sync_api import Page, expect


def test_add_item_updates_cart_badge(logged_in_page: Page) -> None:
    """Adding one product shows '1' on the cart icon."""
    logged_in_page.get_by_role("button", name="Add to cart").first.click()

    expect(logged_in_page.locator(".shopping_cart_badge")).to_have_text("1")
