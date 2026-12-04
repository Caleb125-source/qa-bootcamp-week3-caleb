"""Capstone, area B: data integrity tests for data/shop.db.

Every expected result comes from a rule I wrote myself (B1 to B5 below), not
from running the database and copying what it returns.

Pattern: each query returns the rows that BREAK its rule, so an empty result
means the rule holds. The `db` fixture in conftest.py opens the database
read-only, so these tests cannot change the data.

My rules:
  B1. Every order's status is one of: pending, shipped, delivered, cancelled.
  B2. Every order item points to a product that exists.
  B3. Every product price and every order item unit_price is greater than 0.
  B4. No order was created before its customer's account was created.
  B5. Every customer email has an "@" with text before it, and a "." after it.
"""

import pytest

ALLOWED_STATUSES = ("pending", "shipped", "delivered", "cancelled")


def broken_rows(db, sql, params=()):
    """Run a rule's query and return the rows that break the rule."""
    return db.execute(sql, params).fetchall()


# Guard against the "empty result" trap: if the wrong or an empty database
# were loaded, every rule below would return no rows and pass while checking
# nothing. This test makes that situation fail loudly instead.
@pytest.mark.parametrize("table", ["customers", "products", "orders", "order_items"])
def test_tables_are_not_empty(db, table):
    (count,) = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
    assert count > 0, f"table {table} is empty, so every rule on it would pass without checking anything"


# B1 and B3 have the same shape (one column, one bad condition), so they share
# one parametrized test instead of three copies of the same code.
VALUE_RULES = {
    # B1. Defect caught: a typo or unknown status ("Shipped", "refunded") that
    # the order pipeline doesn't recognise, so the order is never processed.
    "B1 order status is allowed": (
        "SELECT id, status FROM orders WHERE status NOT IN (?, ?, ?, ?)",
        ALLOWED_STATUSES,
    ),
    # B3. Defect caught: a free or negative product price, which loses money.
    "B3 product price above 0": (
        "SELECT id, name, price FROM products WHERE price <= 0",
        (),
    ),
    # B3. Defect caught: an order line charged at 0 or a negative price.
    "B3 item unit_price above 0": (
        "SELECT id, order_id, unit_price FROM order_items WHERE unit_price <= 0",
        (),
    ),
}


@pytest.mark.parametrize("rule", VALUE_RULES)
def test_value_rules(db, rule):
    sql, params = VALUE_RULES[rule]
    rows = broken_rows(db, sql, params)
    assert rows == [], f"{rule}: {len(rows)} row(s) break it: {rows}"


def test_every_order_item_has_a_product(db):
    # B2. Defect caught: an order line for a product that doesn't exist, so
    # the item can't be picked, shipped or priced.
    rows = broken_rows(
        db,
        """
        SELECT oi.id AS order_item_id, oi.order_id, oi.product_id
        FROM order_items oi
        LEFT JOIN products p ON p.id = oi.product_id
        WHERE p.id IS NULL
        """,
    )
    assert rows == [], f"B2: {len(rows)} order item(s) point to missing products: {rows}"


def test_no_order_is_older_than_its_customer(db):
    # B4. Defect caught: an impossible timeline, which points to a corrupt
    # import or an order linked to the wrong customer.
    # Comparing the dates as text is safe because every created_at uses the
    # same "YYYY-MM-DD HH:MM:SS" format, which sorts in date order.
    # Orders with no matching customer are left to Tuesday's rule 1.
    rows = broken_rows(
        db,
        """
        SELECT o.id AS order_id, o.created_at AS order_created,
               c.id AS customer_id, c.created_at AS customer_created
        FROM orders o
        JOIN customers c ON c.id = o.customer_id
        WHERE o.created_at < c.created_at
        """,
    )
    assert rows == [], f"B4: {len(rows)} order(s) were created before their customer: {rows}"


def test_customer_emails_look_valid(db):
    # B5. Defect caught: an email that can't receive order confirmations or
    # refund notices. This is a basic shape check, not full email validation.
    # LIKE pattern: "_" is one character and "%" is any number of characters,
    # so '%_@_%._%' means "something@something.something".
    rows = broken_rows(
        db,
        "SELECT id, name, email FROM customers WHERE email NOT LIKE '%_@_%._%'",
    )
    assert rows == [], f"B5: {len(rows)} customer(s) have an invalid email: {rows}"
