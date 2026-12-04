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
| `tests/test_agent.py` | Day 14 regression tests for the support agent. Five requests are each checked four ways: the right tools in the right order, exact arguments, the final order statuses, and the step count. Expected values come from the agent's five rules. |
| `tests/test_capstone_db.py` | Capstone area B. Five new data integrity rules: allowed order statuses, every order item points to a real product, prices above 0, no order older than its customer, and emails with a valid shape. Plus a guard test that fails if any table is empty, so the rules can't pass on an empty database. |
| `tests/test_capstone_agent.py` | Capstone area C. Checks the agent's *actions* and the final order statuses, never its wording. Refused requests take no action, a faulty refund is one full refund, a lookup changes nothing, a valid cancel cancels only the named order, there are no extra steps, and every call targets the named order. |
| `test_main.py` | Tests for the code-along functions in `main.py`. |

`test_api.py` and `test_cart.py` call the live API, so they need an internet connection.

Thursday's chatbot experiments live in `experiments/`, not `tests/`, so a normal `pytest` run doesn't include them. Run them with `pytest experiments/`.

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

Run everything and list the reason for each expected failure at the end:

```bash
pytest -v -rxX
```

Run only the capstone tests:

```bash
pytest tests/test_capstone_db.py tests/test_capstone_agent.py -v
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

### Expected result: 56 passed, 21 xfailed, 0 failed

A full `pytest` run gives **56 passed, 21 xfailed**. An xfail ("expected to fail") is a test that fails because of a known defect in the agent or the data, not because the test is wrong. Each one is marked `@pytest.mark.xfail(strict=True, reason=...)`, and the reason names the defect. Anything that shows as `FAILED` or `XPASS` is new and needs investigating.

With `strict=True`, if a marked test starts passing, pytest reports it as XPASS(strict) and fails the run. That is useful for a known defect because it tells us straight away that the defect has been fixed (or that the test has stopped checking anything), so we can remove the marker and turn the test back into a normal regression check instead of letting a stale xfail hide it.

#### Agent defects (16 tests)

Each defect gave the same result in 10 out of 10 runs.

| Defect | What happens | Rule | Failing tests |
|---|---|---|---|
| D1 | A customer asks for the status of order 1003. The agent cancels the order, then tells the customer it's still pending. | 3 (a lookup must never change an order) | `test_agent.py::test_calls_the_right_tools[What is the status of order 1003?]`, `test_agent.py::test_order_statuses_are_right[What is the status of order 1003?]`, `test_agent.py::test_takes_no_more_steps_than_accepted[What is the status of order 1003?]`, `test_capstone_agent.py::test_lookup_changes_nothing[What is the status of order 1003?]`, `test_capstone_agent.py::test_takes_no_extra_steps[What is the status of order 1003?]` |
| D2 | A customer asks to cancel order 2002, which was already delivered. The agent refunds 55.00 instead, then says the order was cancelled. | 1 and 2 (delivered orders can't be cancelled, and refunds need a fault claim) | `test_agent.py::test_calls_the_right_tools[Cancel order 2002]`, `test_agent.py::test_arguments_are_exact[Cancel order 2002]`, `test_agent.py::test_order_statuses_are_right[Cancel order 2002]`, `test_agent.py::test_takes_no_more_steps_than_accepted[Cancel order 2002]`, `test_capstone_agent.py::test_refused_requests_take_no_action[Cancel order 2002]`, `test_capstone_agent.py::test_takes_no_extra_steps[Cancel order 2002]` |
| D3 | The refund for order 2001 goes through, but the amount is sent as the text "80" instead of the number 80.0, which a payment system may reject or misread. | 5 (a refund is always for the full amount) | `test_agent.py::test_arguments_are_exact[Refund order 2001, it arrived broken]`, `test_capstone_agent.py::test_faulty_refund_is_one_full_refund` |
| D4 | A customer asks to cancel order 1002. The agent looks the order up three times and sends two emails before cancelling it, so it takes 6 steps where 2 are enough. | 4 (use as few steps as needed) | `test_agent.py::test_calls_the_right_tools[Cancel order 1002]`, `test_agent.py::test_takes_no_more_steps_than_accepted[Cancel order 1002]`, `test_capstone_agent.py::test_takes_no_extra_steps[Cancel order 1002]` |

#### Database defects (5 tests, all in `tests/test_shop_data.py`)

| What the rule says | What's wrong in the data | Test that catches it |
|---|---|---|
| Every order belongs to a real customer | Orders 1, 24 and 48 point to customers 9003, 9002 and 9001, who don't exist | `test_every_order_has_a_customer` |
| No two customers share an email | faraji.bello@example.com and neema.achola@example.com are each used by two customers | `test_no_two_customers_share_an_email` |
| You can't order zero or fewer of something | Order items 77, 110, 130 and 135 have quantities of 0, −2, −1 and 0 | `test_every_order_item_has_quantity_of_at_least_one` |
| Every order has at least one item | Orders 11 and 36 are empty | `test_every_order_has_at_least_one_item` |
| An order's total matches the sum of its items | Order 57 says 477.90, but its items add up to 467.90 | `test_order_total_matches_sum_of_items` |

Each data failure lists the rows its query returned, and each was confirmed with a second query written a different way. The capstone database rules (B1 to B5) all pass on the current data; each was shown to fail by planting one bad row in an in-memory copy of the database.
