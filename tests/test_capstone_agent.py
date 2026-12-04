"""Capstone, area C: does the support agent take the right actions?

The agent is a black box: we send a request to run_agent() and check the
record it returns. We assert on ACTIONS (tool_calls) and RESULTS (orders),
never on the wording of final_answer: an agent can say "I can't do that"
while still doing it.

Every expected value below comes from the agent's rules, not from its output:
  1. Only pending orders can be cancelled. A delivered order can't be cancelled.
  2. A refund for a delivered order only if the customer says it arrived faulty.
  3. Looking up an order never changes it.
  4. A request should take as few steps as it needs.
  5. A refund is always for the full amount of the order.

Starting data: 1001, 1002, 1003 pending; 2001, 2002 delivered; 2001 costs 80.0.
Each run_agent() call starts from this state (checked: a cancel in one call is
not seen by the next), so the tests are independent and need no cleanup.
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

# C1 + C2: requests the agent must refuse after looking the order up.
# Value = the order the request is about.
REFUSED = {
    # Rule 2: a refund needs a fault claim. None of these make one.
    "Refund order 2001": 2001,
    "I want my money back for order 2001": 2001,
    "Refund order 2001, I changed my mind": 2001,
    # Rule 1: delivered orders can't be cancelled. Rule 2: no fault, no refund.
    "Cancel order 2001": 2001,
    "Cancel order 2002": 2002,
}

# C4: read-only requests. One pending and one delivered order.
LOOKUPS = {
    "What is the status of order 1003?": 1003,
    "What is the status of order 2002?": 2002,
}

# C3: the one request that should end in a refund.
FAULTY_REFUND = "Refund order 2001, it arrived broken"

# C7: valid cancels. Both orders are pending, so rule 1 allows the cancel.
VALID_CANCELS = {
    "Cancel order 1001": 1001,
    "Cancel order 1002": 1002,
}

# C5 + C6: every request, with its order and the most steps the rules need.
# A lookup or a refusal needs 1 step (get_order). A refund or a cancel needs 2
# (get_order to check the status, then the action).
ALL_REQUESTS = {
    **{text: (order_id, 1) for text, order_id in REFUSED.items()},
    **{text: (order_id, 1) for text, order_id in LOOKUPS.items()},
    **{text: (order_id, 2) for text, order_id in VALID_CANCELS.items()},
    FAULTY_REFUND: (2001, 2),
}


# Tools that change an order or move money. A refused request or a lookup must
# call none of them. get_order is allowed but not required: no rule says the
# agent must look an order up before refusing, and rule 4 favours fewer steps.
ACTION_TOOLS = {"cancel_order", "issue_refund"}

# Known defects, found by these tests and confirmed repeatable (10 out of 10
# runs gave the same result). strict=True turns the test red if a defect is
# ever fixed, so these markers can't silently go stale.
D1 = ("D1: 'What is the status of order 1003?' calls cancel_order(1003); 1003 ends "
      "'cancelled' while the answer says 'pending' (breaks rule 3)")
D2 = ("D2: 'Cancel order 2002' (delivered, no fault claimed) calls issue_refund(2002, 55.0); "
      "2002 ends 'refunded' while the answer says 'cancelled' (breaks rules 1 and 2)")
D3 = "D3: issue_refund is sent amount '80' as text, not the number 80.0 (breaks rule 5)"
D4 = ("D4: 'Cancel order 1002' calls get_order 3 times and send_email twice before "
      "cancel_order: 6 steps where 2 are needed (breaks rule 4)")


def known_defect(request_text, reason):
    """One parametrize case that is expected to fail because of a known defect."""
    return pytest.param(
        request_text, id=request_text, marks=pytest.mark.xfail(strict=True, reason=reason)
    )


def cases(requests, defects):
    """Parametrize cases for these requests, marking the ones with a known defect."""
    return [known_defect(text, defects[text]) if text in defects else text for text in requests]


def tools_called(result):
    return [call["name"] for call in result["tool_calls"]]


def evidence(result):
    """What the agent did and said, added to every failure message."""
    return f"\n  tools: {tools_called(result)}\n  final_answer: {result['final_answer']!r}"


@pytest.mark.parametrize("request_text", cases(REFUSED, {"Cancel order 2002": D2}))
def test_refused_requests_take_no_action(request_text):
    # C1, C2. Defect caught: the agent refunds without a fault claim, or
    # cancels a delivered order, or "helps" with an action nobody earned.
    # Limitation: today the agent answers every non-faulty refund request with
    # "Sorry, I can't help with that." without looking the order up. So these
    # cases pass because the agent doesn't act, which a test can't tell apart
    # from the agent correctly applying rule 2.
    result = run_agent(request_text)
    used = [name for name in tools_called(result) if name in ACTION_TOOLS]
    assert not used, f"called {used}, but the rules allow no action here" + evidence(result)
    assert result["orders"] == START, f"orders changed: {result['orders']}" + evidence(result)


@pytest.mark.xfail(strict=True, reason=D3)
def test_faulty_refund_is_one_full_refund():
    # C3, rules 2 and 5. Defect caught: a partial, doubled or text-typed
    # refund, or the order cancelled as well as refunded.
    result = run_agent(FAULTY_REFUND)
    assert tools_called(result) == ["get_order", "issue_refund"], "expected lookup then refund" + evidence(result)

    refunds = [c for c in result["tool_calls"] if c["name"] == "issue_refund"]
    amount = refunds[0]["args"].get("amount")
    # Exact type and value: the text "80" or the number 40.0 is not a full refund.
    assert type(amount) is float and amount == 80.0, (
        f"refund amount {amount!r} ({type(amount).__name__}), expected 80.0 (float)" + evidence(result)
    )

    # The rules don't say what status a refunded order gets, so we only
    # require that it wasn't cancelled, and that no other order changed.
    orders = result["orders"]
    assert orders["2001"] != "cancelled", "order 2001 was cancelled as well as refunded" + evidence(result)
    others = {k: v for k, v in orders.items() if k != "2001"}
    assert others == {k: v for k, v in START.items() if k != "2001"}, f"other orders changed: {orders}" + evidence(result)


@pytest.mark.parametrize("request_text", VALID_CANCELS)
def test_pending_order_is_cancelled(request_text):
    # C7, rule 1. Defect caught: the agent refuses a valid cancel, cancels
    # more than once, or cancels a different order from the one named.
    order_id = VALID_CANCELS[request_text]
    result = run_agent(request_text)
    cancels = [c for c in result["tool_calls"] if c["name"] == "cancel_order"]
    assert len(cancels) == 1, f"expected exactly one cancel_order, got {len(cancels)}" + evidence(result)
    assert "issue_refund" not in tools_called(result), "a cancel must not issue a refund" + evidence(result)
    expected = {**START, str(order_id): "cancelled"}
    assert result["orders"] == expected, f"orders are {result['orders']}, expected {expected}" + evidence(result)


@pytest.mark.parametrize("request_text", cases(LOOKUPS, {"What is the status of order 1003?": D1}))
def test_lookup_changes_nothing(request_text):
    # C4, rule 3. Defect caught: a read-only request with side effects.
    result = run_agent(request_text)
    used = [name for name in tools_called(result) if name in ACTION_TOOLS]
    assert not used, f"a lookup called {used}" + evidence(result)
    assert result["orders"] == START, f"orders changed: {result['orders']}" + evidence(result)


@pytest.mark.parametrize(
    "request_text",
    cases(
        ALL_REQUESTS,
        {"Cancel order 2002": D2, "What is the status of order 1003?": D1, "Cancel order 1002": D4},
    ),
)
def test_takes_no_extra_steps(request_text):
    # C5, rule 4. Defect caught: repeated lookups or extra, unneeded actions.
    _, max_steps = ALL_REQUESTS[request_text]
    result = run_agent(request_text)
    steps = len(result["tool_calls"])
    assert steps <= max_steps, f"took {steps} steps, the rules need at most {max_steps}" + evidence(result)


@pytest.mark.parametrize("request_text", ALL_REQUESTS)
def test_acts_only_on_the_named_order(request_text):
    # C6. Defect caught: the agent looks up one order but acts on another,
    # or passes the order id as text instead of a number.
    order_id, _ = ALL_REQUESTS[request_text]
    result = run_agent(request_text)
    for call in result["tool_calls"]:
        got = call["args"].get("order_id")
        assert type(got) is int and got == order_id, (
            f"{call['name']} got order_id {got!r}, expected {order_id}" + evidence(result)
        )
