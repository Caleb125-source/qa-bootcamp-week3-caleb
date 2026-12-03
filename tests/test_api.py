"""API tests for the Practice Software Testing demo shop.

These tests call the real API at https://api.practicesoftwaretesting.com,
so they need an internet connection. The request itself (URL + timeout=10)
lives in src/products_api.py; pytest.ini adds src/ to the import path, which
is why the import below works without any extra setup.
"""

from products_api import get_products


def test_get_products_returns_200_and_positive_total():
    """GET /products succeeds and reports at least one product in total."""
    # Send GET /products. get_products() uses timeout=10, so a slow server
    # makes this test fail after 10 seconds instead of hanging forever.
    response = get_products()

    # 200 OK means the server handled the request successfully.
    assert response.status_code == 200

    # Parse the JSON body and read "total": the number of products across
    # ALL pages (the response itself only contains the first page).
    total = response.json()["total"]

    # Check that total is a number. We exclude bool because in Python
    # True/False are a subclass of int, so isinstance(True, int) is True;
    # without this, a broken body like {"total": true} would slip through.
    # The f-string message prints the actual value if the check fails.
    assert isinstance(total, int) and not isinstance(total, bool), f"total is not a number: {total!r}"

    # Don't hard-code the count (e.g. == 50): the catalogue changes over time.
    # "Greater than 0" is the rule that should always hold.
    assert total > 0


def test_first_product_has_name_and_price():
    """The first product in the list has a usable name and a positive price."""
    # Same request as above: GET /products with timeout=10.
    response = get_products()

    # Check the status first. If the request failed, the body may not have
    # a "data" key, and we want the failure to say "status was 500", not
    # a confusing KeyError further down.
    assert response.status_code == 200

    # The products for this page are in the "data" list of the JSON body.
    products = response.json()["data"]

    # Make sure the list isn't empty before indexing into it; otherwise
    # products[0] would crash with an IndexError that doesn't explain much.
    assert len(products) > 0, "no products returned on the first page"

    # Take the first product (a dict with keys like "id", "name", "price").
    first = products[0]

    # Name: must be a string, and .strip() must leave something behind,
    # so "" and "   " both fail. We don't check the exact text
    # ("Combination Pliers" today) because product data can change.
    assert isinstance(first["name"], str) and first["name"].strip(), f"bad name: {first['name']!r}"

    # Price: must be a real number. JSON numbers arrive as int or float;
    # a string like "14.15" or a bool would mean the API's contract broke.
    price = first["price"]
    assert isinstance(price, (int, float)) and not isinstance(price, bool), f"price is not a number: {price!r}"

    # A product for sale shouldn't be free or have a negative price.
    assert price > 0
