"""Shared fixtures for the API tests.

pytest loads conftest.py automatically, so any test in tests/ can use these
fixtures just by naming them as a parameter, without importing anything.
"""

import pytest
import requests

from products_api import BASE_URL, HEADERS


@pytest.fixture
def cart():
    """Create an empty cart, give its id to the test, and delete it afterwards."""
    # --- Setup: runs before the test ---
    # POST /carts creates a new, empty cart and returns its id: {"id": "..."}
    response = requests.post(f"{BASE_URL}/carts", headers=HEADERS, timeout=10)
    # If the cart can't be created, stop here: the test can't run without it.
    assert response.status_code == 201, f"could not create cart: {response.status_code} {response.text}"
    cart_id = response.json()["id"]

    # --- Hand the cart id to the test, then pause until the test finishes ---
    yield cart_id

    # --- Teardown: runs after the test, whether it passed or failed ---
    # DELETE /carts/{id} removes the cart so no test data is left behind.
    requests.delete(f"{BASE_URL}/carts/{cart_id}", headers=HEADERS, timeout=10)
