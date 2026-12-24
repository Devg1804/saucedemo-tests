import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_inventory_shows_six_products(logged_in_page: Page) -> None:
    """After login the products page lists all six items."""
    expect(logged_in_page.locator(".inventory_item")).to_have_count(6)


def test_sort_by_price_low_to_high(logged_in_page: Page) -> None:
    """Sorting by 'Price (low to high)' puts the cheapest item first."""
    logged_in_page.locator('[data-test="product-sort-container"]').select_option("lohi")

    prices = logged_in_page.locator(".inventory_item_price").all_inner_texts()
    values = [float(price.replace("$", "")) for price in prices]
    assert values == sorted(values)
