"""Shared fixtures for the API tests.

pytest loads conftest.py automatically, so any test in tests/ can use these
fixtures just by naming them as a parameter, without importing anything.
"""

import sqlite3
from pathlib import Path

import pytest
import requests

from products_api import BASE_URL, HEADERS

# Build the path from this file's location (tests/ -> repo root -> data/shop.db),
# so the fixture finds the database no matter which folder pytest is run from.
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "shop.db"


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


@pytest.fixture
def db():
    """Open data/shop.db read-only, give the connection to the test, and close it afterwards."""
    # --- Setup: runs before the test ---
    # Check the file exists first. Otherwise sqlite3 fails with a vague
    # "unable to open database file" error.
    assert DB_PATH.exists(), f"database not found: {DB_PATH}"

    # "mode=ro" opens the database read-only: any INSERT, UPDATE or DELETE
    # raises sqlite3.OperationalError, so a test can't change the data by
    # accident. uri=True tells sqlite3 to read the "file:...?mode=ro" form.
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)

    # --- Hand the connection to the test, then pause until the test finishes ---
    yield conn

    # --- Teardown: runs after the test, whether it passed or failed ---
    # Close the connection so the database file isn't left open.
    conn.close()
