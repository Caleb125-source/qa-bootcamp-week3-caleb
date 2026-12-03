"""Cart API tests. Each test gets a fresh cart from the `cart` fixture in
conftest.py, and the fixture deletes that cart afterwards, even if the test fails.
"""

import requests

from products_api import BASE_URL, HEADERS, get_products


def first_product_id():
    """Return the id of the first product in the catalogue.

    The ids are in the "data" list of GET /products. We look one up at run
    time instead of hard-coding it, because the demo database is reset and
    the ids change.
    """
    return get_products().json()["data"][0]["id"]


def test_adding_a_product_works(cart):
    # Print the cart id: pytest shows this output if the test fails, which
    # lets us check afterwards that the fixture deleted this cart.
    print(f"cart id: {cart}")
    product_id = first_product_id()

    # Add 2 of the product to the cart.
    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id, "quantity": 2},
        headers=HEADERS,
        timeout=10,
    )

    # Check the add request itself succeeded.
    assert response.status_code == 200
    assert response.json()["result"] == "item added or updated"

    # Then read the cart back and check the product really is in it.
    cart_response = requests.get(f"{BASE_URL}/carts/{cart}", headers=HEADERS, timeout=10)
    assert cart_response.status_code == 200

    # Each entry in "cart_items" has the product_id and quantity that was added.
    items = cart_response.json()["cart_items"]
    matching = [item for item in items if item["product_id"] == product_id]
    assert len(matching) == 1, f"product {product_id} not found in cart items: {items}"
    assert matching[0]["quantity"] == 2


def test_missing_quantity_is_rejected(cart):
    print(f"cart id: {cart}")
    product_id = first_product_id()

    # Send a product_id but leave out quantity on purpose.
    response = requests.post(
        f"{BASE_URL}/carts/{cart}",
        json={"product_id": product_id},
        headers=HEADERS,
        timeout=10,
    )

    # 422 Unprocessable Content: the request was understood but the data is invalid.
    assert response.status_code == 422

    # The error message should say which field is the problem.
    body = response.json()
    assert "quantity" in body["message"].lower(), f"message doesn't mention quantity: {body['message']!r}"
    # The API also lists errors per field; quantity should be one of them.
    assert "quantity" in body["errors"]
