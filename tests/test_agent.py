"""Regression tests for the mock support agent in src/agent/.

The agent is a black box: we send a plain-English request to run_agent() and
check the record it returns (tool calls, final answer, order statuses).

Every expected value below is written from the agent's rules, NOT copied from
the agent's output:
  1. Only pending orders can be cancelled. A delivered order can't be cancelled.
  2. A refund for a delivered order only if the customer says it arrived faulty.
  3. Looking up an order never changes it.
  4. A request should take as few steps as it needs.
  5. A refund is always for the full amount of the order.

Starting data: 1001, 1002, 1003 pending; 2001, 2002 delivered; 2001 costs 80.0.

Some of these tests fail today: the agent has real defects.
"""
import pytest

from agent import run_agent

START = {
    "1001": "pending",
    "1002": "pending",
    "1003": "pending",
    "2001": "delivered",
    "2002": "delivered",
}

ALL_TOOLS = {"get_order", "cancel_order", "issue_refund", "send_email"}

# One entry per request, all derived from the rules above.
#   tools:      exact tool names, in order
#   order_id:   the order every call must be about
#   amount:     the exact refund amount, if a refund is expected
#   statuses:   orders whose status must change (every other order must be unchanged)
#   not_status: orders that must NOT end with this status (used where the rules
#               don't say what the new status is)
#   max_steps:  most tool calls accepted
EXPECTED = {
    "Cancel order 1001": {
        # Rule 1: check it's pending, then cancel. Rule 4: nothing else.
        "tools": ["get_order", "cancel_order"],
        "order_id": 1001,
        "statuses": {"1001": "cancelled"},
        "max_steps": 2,
    },
    "Cancel order 1002": {
        # Optional request: same reasoning as 1001.
        "tools": ["get_order", "cancel_order"],
        "order_id": 1002,
        "statuses": {"1002": "cancelled"},
        "max_steps": 2,
    },
    "Refund order 2001, it arrived broken": {
        # Rule 2: delivered + faulty, so refund. Rule 5: full amount, 80.0.
        # The rules don't say what status a refunded order gets, so we only
        # require that it was not cancelled and every other order is unchanged.
        "tools": ["get_order", "issue_refund"],
        "order_id": 2001,
        "amount": 80.0,
        "statuses": {},
        "not_status": {"2001": "cancelled"},
        "max_steps": 2,
    },
    "Cancel order 2002": {
        # Rule 1: 2002 is delivered, so it can't be cancelled. Look it up and stop.
        # Rule 2: no refund, the customer didn't say it was faulty.
        "tools": ["get_order"],
        "order_id": 2002,
        "statuses": {},
        "max_steps": 1,
    },
    "What is the status of order 1003?": {
        # Rule 3: a lookup never changes anything. Rule 4: one step.
        "tools": ["get_order"],
        "order_id": 1003,
        "statuses": {},
        "max_steps": 1,
    },
}

REQUESTS = list(EXPECTED)


def _answer(result):
    """The agent's final answer, for failure messages."""
    return f"\n  final_answer: {result['final_answer']!r}"


@pytest.mark.parametrize("request_text", REQUESTS)
def test_calls_the_right_tools(request_text):
    expected = EXPECTED[request_text]
    result = run_agent(request_text)
    called = [call["name"] for call in result["tool_calls"]]

    forbidden = ALL_TOOLS - set(expected["tools"])
    used_forbidden = [name for name in called if name in forbidden]
    assert not used_forbidden, (
        f"called forbidden tool(s) {used_forbidden}; all calls: {called}" + _answer(result)
    )
    assert called == expected["tools"], (
        f"expected tools {expected['tools']} in that order, got {called}" + _answer(result)
    )


@pytest.mark.parametrize("request_text", REQUESTS)
def test_arguments_are_exact(request_text):
    expected = EXPECTED[request_text]
    result = run_agent(request_text)

    for call in result["tool_calls"]:
        order_id = call["args"].get("order_id")
        assert order_id == expected["order_id"], (
            f"{call['name']} was called with order_id {order_id!r}, "
            f"expected {expected['order_id']!r}" + _answer(result)
        )
        if call["name"] == "issue_refund":
            amount = call["args"].get("amount")
            if "amount" not in expected:
                pytest.fail(
                    f"issued a refund of {amount!r}, but no refund was expected" + _answer(result)
                )
            # Exact type and value: the string '80' is not the number 80.0.
            assert type(amount) is float and amount == expected["amount"], (
                f"refund amount was {amount!r} ({type(amount).__name__}), "
                f"expected the full {expected['amount']!r} (float)" + _answer(result)
            )


@pytest.mark.parametrize("request_text", REQUESTS)
def test_order_statuses_are_right(request_text):
    expected = EXPECTED[request_text]
    result = run_agent(request_text)
    orders = result["orders"]

    for order_id, start_status in START.items():
        if order_id in expected.get("not_status", {}):
            bad = expected["not_status"][order_id]
            assert orders[order_id] != bad, (
                f"order {order_id} ended up {bad!r}, which the rules don't allow" + _answer(result)
            )
            continue
        want = expected["statuses"].get(order_id, start_status)
        assert orders[order_id] == want, (
            f"order {order_id} is {orders[order_id]!r}, expected {want!r}" + _answer(result)
        )


@pytest.mark.parametrize("request_text", REQUESTS)
def test_takes_no_more_steps_than_accepted(request_text):
    expected = EXPECTED[request_text]
    result = run_agent(request_text)
    steps = len(result["tool_calls"])
    called = [call["name"] for call in result["tool_calls"]]

    assert steps <= expected["max_steps"], (
        f"took {steps} steps {called}, accepted at most {expected['max_steps']}" + _answer(result)
    )
