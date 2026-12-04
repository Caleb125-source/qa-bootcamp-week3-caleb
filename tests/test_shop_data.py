"""Data-quality tests for data/shop.db.

Each test runs one query from sql/data-quality.sql. Every query is written to
return the rows that BREAK its rule, so a clean database returns no rows and
the test asserts exactly that. If rows come back, the failure message lists
them, which is the evidence for the bug report.

Five rules find real bad data in shop.db (each confirmed with a second query
written a different way). They are marked xfail(strict=True) with a reason
naming the rows, so the suite stays green while the defects are recorded.
strict=True means that if the data is ever fixed, the test XPASSes and goes
red, telling us to remove the marker.

The queries are read from the .sql file instead of being copied here, so the
file stays the single source of truth: fix a query there and the test picks
it up. The `db` fixture (tests/conftest.py) gives a read-only connection.
"""

import re
from pathlib import Path

import pytest

# tests/ -> repo root -> sql/data-quality.sql
SQL_FILE = Path(__file__).resolve().parent.parent / "sql" / "data-quality.sql"


def load_query(heading):
    """Return the SQL query that follows a heading comment in data-quality.sql.

    `heading` is the start of the comment line, e.g. "Rule 1" or "Stretch".
    The query is everything after that heading up to the next "-- Rule" or
    "-- Stretch" heading, with comment lines and the trailing ";" removed.
    """
    text = SQL_FILE.read_text()

    # Split the file into one block per rule. (?=...) splits *before* each
    # heading without removing it, so every block still starts with its heading.
    blocks = re.split(r"\n(?=-- (?:Rule \d+|Stretch):)", text)

    for block in blocks:
        if block.strip().startswith(f"-- {heading}:"):
            # Keep only the SQL lines, not the "--" comments.
            sql_lines = [line for line in block.splitlines() if not line.strip().startswith("--")]
            return "\n".join(sql_lines).strip().rstrip(";")

    # Fail loudly if the heading isn't found, e.g. if the file was renamed.
    raise ValueError(f"no query under '-- {heading}:' in {SQL_FILE}")


def assert_no_rows(db, heading):
    """Run the query for `heading` and assert it finds no rule-breaking rows."""
    rows = db.execute(load_query(heading)).fetchall()
    # On failure, show how many rows broke the rule and what they are.
    assert rows == [], f"{heading} broken by {len(rows)} row(s): {rows}"


# Rule 1: every order's customer_id must match a row in customers.
# The query returns orders whose customer doesn't exist (an orphan order).
@pytest.mark.xfail(strict=True, reason="Known data defect: orders 1, 24, 48 reference customers 9003, 9002, 9001, which don't exist")
def test_every_order_has_a_customer(db):
    assert_no_rows(db, "Rule 1")


# Rule 2: no email address is used by more than one customer.
# The query returns each duplicated email and how many customers use it.
@pytest.mark.xfail(strict=True, reason="Known data defect: faraji.bello@example.com and neema.achola@example.com are each used by 2 customers")
def test_no_two_customers_share_an_email(db):
    assert_no_rows(db, "Rule 2")


# Rule 3: you can't order zero or a negative number of something.
# The query returns order items with quantity < 1.
@pytest.mark.xfail(strict=True, reason="Known data defect: order items 77, 110, 130, 135 have quantity 0, -2, -1, 0")
def test_every_order_item_has_quantity_of_at_least_one(db):
    assert_no_rows(db, "Rule 3")


# Rule 4: stock can run out (0) but can never go below zero.
# The query returns products with stock < 0.
def test_no_product_has_negative_stock(db):
    assert_no_rows(db, "Rule 4")


# Rule 5: an order with nothing in it shouldn't exist.
# The query returns orders that have no rows in order_items.
@pytest.mark.xfail(strict=True, reason="Known data defect: orders 11 and 36 have no order items")
def test_every_order_has_at_least_one_item(db):
    assert_no_rows(db, "Rule 5")


# Stretch: the stored order total must equal sum(quantity * unit_price) of its
# items. The query allows a 0.005 difference for floating-point rounding.
@pytest.mark.xfail(strict=True, reason="Known data defect: order 57 total is 477.90 but its items sum to 467.90")
def test_order_total_matches_sum_of_items(db):
    assert_no_rows(db, "Stretch")
