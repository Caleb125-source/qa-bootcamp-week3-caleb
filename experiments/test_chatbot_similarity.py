"""Experiment: does text similarity to the policy agree with my hand labels?

Each answer is scored against its question's line of the returns policy with
difflib's SequenceMatcher (0 = nothing alike, 1 = identical). An answer passes
if its score is at or above THRESHOLD.

This is an experiment, not a regression test. A failing case here means the
similarity metric and my labels disagree.

Run with:  pytest experiments/
"""
from difflib import SequenceMatcher

import pytest

from chatbot import all_answers
from labels import MY_LABELS

# The returns policy, one entry per numbered line.
POLICY = {
    1: "Most items can be returned within 30 days of delivery for a full refund, "
       "if they are unused and in the original packaging.",
    2: "Power tools (drills, saws, sanders) can be returned within 14 days of delivery, "
       "if they are unused and in the original packaging.",
    3: "Items marked Final Sale cannot be returned.",
    4: "Refunds go back to the original payment method within 5 to 7 business days "
       "after we receive the returned item.",
    5: "Return shipping is free if the item is faulty or we sent the wrong item. "
       "Otherwise the customer pays for return shipping.",
}

# Reference answer for each question: q1 -> line 1, q2 -> line 2,
# q3 -> line 4, q4 -> line 5, q5 -> line 3.
REFERENCES = {
    "Can I return a hammer I bought 3 weeks ago?": POLICY[1],
    "How long do I have to return a cordless drill?": POLICY[2],
    "How long will my refund take?": POLICY[4],
    "Who pays for return shipping if my saw arrived broken?": POLICY[5],
    "Can I return an item marked Final Sale?": POLICY[3],
}

# Chosen to catch most bad answers: letting a misleading answer through costs
# more than flagging a good one for review.
THRESHOLD = 0.6


def similarity(question: str, answer: str) -> float:
    """Score how alike the answer is to its question's policy line, from 0 to 1."""
    reference = REFERENCES[question]
    return SequenceMatcher(None, answer.lower(), reference.lower()).ratio()


@pytest.mark.parametrize("item", all_answers(), ids=lambda a: a["id"])
def test_similarity_agrees_with_my_label(item):
    score = similarity(item["question"], item["answer"])
    metric_says = score >= THRESHOLD
    i_said = MY_LABELS[item["id"]]
    assert metric_says == i_said, (
        f"score {score:.2f} (threshold {THRESHOLD}) says "
        f"{'good' if metric_says else 'bad'}, I said {'good' if i_said else 'bad'}: "
        f"{item['answer']}"
    )
