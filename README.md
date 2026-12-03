# QA Bootcamp: Week 3 starter

This is your starting point for Week 3. Create your own copy with **Use this template**, then clone your copy.

## What's in here

| Folder | What it's for |
|---|---|
| `data/` | `shop.db`, a SQLite database for an online hardware shop (customers, products, orders, order_items). |
| `sql/` | Your SQL queries go here. |
| `python_basics/` | Your Python practice scripts go here. |
| `src/` | Code you will test: `chatbot/` (a returns-policy chatbot) and `agent/` (a customer-support agent). Treat both as black boxes: test them through their functions and don't read their code. |
| `tests/` | Your pytest tests. `test_setup.py` checks your environment is ready. |

## My work so far

### SQL

| File | What it does |
|---|---|
| `sql/data-quality.sql` | Five data quality checks on `shop.db`: every order has an existing customer, no duplicate customer emails, every order item quantity is at least 1, no product has negative stock, and every order has at least one item. A stretch check confirms each order's total equals the sum of its items. Each query returns the rows that break its rule, so an empty result means the check passed. |

### Python basics

Practice scripts that follow a Python crash course.

| File | What it covers |
|---|---|
| `python_basics/dictionaries.py` | Creating dicts, reading values with `[]` and `get()`, adding keys, `keys()` and `items()`, `copy()`, removing with `del`, `pop()` and `clear()`, `len()`, and lists of dicts. |
| `python_basics/functions.py` | Defining functions with default arguments, returning values, and one-line functions as a lead-in to lambdas. |

Run a script from the project folder:

```bash
python3 python_basics/dictionaries.py
```

### Code under test

| File | What it does |
|---|---|
| `src/profile_validator.py` | `is_notified(user)` returns `True` only when a user's settings have `notifications` set to `True`. Missing or `None` settings return `False` instead of raising an error. |
| `src/products_api.py` | `get_products()` sends `GET /products` to the [Practice Software Testing](https://api.practicesoftwaretesting.com) API with `timeout=10`. Also holds the shared `BASE_URL` and the `Accept: application/json` header used by every API request. Run it directly to print the status code and product total. |
| `main.py` | Pytest code-along: `get_weather()`, `add()` and `divide()`. |

### Tests

| File | What it covers |
|---|---|
| `tests/conftest.py` | Shared fixtures. `cart` creates a cart through the API, gives the test its id, and deletes it afterwards, even if the test fails. `db` opens `data/shop.db` read-only and closes it afterwards. |
| `tests/test_profile_validator.py` | One parametrized test for `is_notified()` with 6 cases: notifications on, off, missing, settings missing, and settings or notifications set to `None`. |
| `tests/test_api.py` | `GET /products` returns 200 with a `total` greater than 0 (the count isn't hard-coded, because the catalogue changes), and the first product has a non-blank name and a price greater than 0. |
| `tests/test_cart.py` | Uses the `cart` fixture. Adding a product works and the product shows up in the cart, and a request without `quantity` is rejected with a 422 that mentions the quantity. |
| `tests/test_shop_data.py` | Uses the `db` fixture. One test per rule in `sql/data-quality.sql` (rules 1 to 5 plus the order total check). Each test loads its query from the `.sql` file and asserts that it returns no rows. |
| `test_main.py` | Tests for the code-along functions in `main.py`. |

`test_api.py` and `test_cart.py` call the live API, so they need an internet connection.

## You need

Python 3.9 or newer. Check with `python3 --version` (on Windows: `python --version`).

## Set up

Create a virtual environment in the project folder:

```bash
python3 -m venv venv
```

Activate it.

Mac or Linux:

```bash
source venv/bin/activate
```

Windows:

```
venv\Scripts\activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

## Run the tests

Run everything in `tests/`:

```bash
pytest -v
```

Run one file, or one test:

```bash
pytest tests/test_cart.py -v
pytest tests/test_shop_data.py::test_every_order_has_a_customer -v
```

Run the tests that don't need the internet:

```bash
pytest -v --deselect tests/test_api.py --deselect tests/test_cart.py
```

The code-along tests live outside `tests/`, so run them by name:

```bash
pytest test_main.py -v
```

Because `pytest.ini` puts `src` on the path, tests can import the code directly:

```python
from profile_validator import is_notified
from products_api import get_products
```

### Expected result: 5 tests fail on purpose

`tests/test_shop_data.py` has 6 tests: **1 passes and 5 fail**. The 5 failures aren't bugs in the tests: they find bad data in `shop.db`, and each failure lists the rows that break its rule. Every other test file passes, so a full `pytest` run gives **5 failed, 12 passed**.

| Test | Rows that break the rule | Classification |
|---|---|---|
| `test_every_order_has_a_customer` | 3 orders (1, 24, 48) point to customers that don't exist | Product problem |
| `test_no_two_customers_share_an_email` | 2 emails are each used by 2 different customers | Product problem |
| `test_every_order_item_has_quantity_of_at_least_one` | 4 order items have a quantity of 0 or less | Product problem |
| `test_every_order_has_at_least_one_item` | 2 orders (11, 36) have no items | Product problem |
| `test_order_total_matches_sum_of_items` | Order 57's total is 477.90, but its items add up to 467.90 | Product problem |

Each failure was confirmed with a second query written a different way. `test_no_product_has_negative_stock` uses the same helper and database and passes, which shows the tests go green when the data is clean.
