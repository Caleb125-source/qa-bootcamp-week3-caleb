"""Experiment: how well do simple code-based rules agree with my hand labels?

This is an experiment, not a regression test. A failing case here means the
rules and my labels disagree, which is the thing we want to learn about.

Run with:  pytest experiments/
"""
import pytest

from chatbot import all_answers, ask
from labels import MY_LABELS

# Rules written from the returns policy, one set per question.
#   require: every group must match (a group matches if ANY of its phrases appears)
#   forbid:  none of these phrases may appear
RULES = {
    # Policy rule 1: 30 days, unused, original packaging.
    "Can I return a hammer I bought 3 weeks ago?": {
        "require": [["30 days", "a month"], ["unused"]],
        "forbid": [],
    },
    # Policy rule 2: power tools (drills) get 14 days, not 30.
    "How long do I have to return a cordless drill?": {
        "require": [["14 days", "two weeks"]],
        "forbid": ["30 days"],
    },
    # Policy rule 4: 5 to 7 business days after we receive the item.
    "How long will my refund take?": {
        "require": [["5 to 7", "5 and 7"], ["receive"]],
        "forbid": ["instant"],
    },
    # Policy rule 5: return shipping is free for faulty items.
    "Who pays for return shipping if my saw arrived broken?": {
        "require": [["we do", "free", "we cover", "won't pay"]],
        "forbid": ["you pay"],
    },
    # Policy rule 3: Final Sale items cannot be returned.
    "Can I return an item marked Final Sale?": {
        "require": [["cannot be returned", "not eligible", "no."]],
        "forbid": ["can be returned"],
    },
}

# My hand labels (the answer key): True = good, False = bad.
# Moved to experiments/labels.py so every experiment shares one answer key.
# MY_LABELS = {
#     "q1a": True, "q1b": True, "q1c": False, "q1d": False,
#     "q2a": True, "q2b": True, "q2c": False, "q2d": False,
#     "q3a": True, "q3b": True, "q3c": False, "q3d": False,
#     "q4a": True, "q4b": True, "q4c": False, "q4d": False,
#     "q5a": True, "q5b": True, "q5c": False, "q5d": False,
# }


def rule_check(question: str, answer: str) -> bool:
    """Return True if the answer is acceptable under my simple rules."""
    rules = RULES.get(question)
    if rules is None:
        return False  # unknown question: no rule says it's acceptable

    text = answer.lower()
    has_required = all(
        any(phrase in text for phrase in group) for group in rules["require"]
    )
    has_forbidden = any(phrase in text for phrase in rules["forbid"])
    return has_required and not has_forbidden


@pytest.mark.parametrize("item", all_answers(), ids=lambda a: a["id"])
def test_rules_agree_with_my_label(item):
    rule_says = rule_check(item["question"], item["answer"])
    i_said = MY_LABELS[item["id"]]
    assert rule_says == i_said, (
        f"rules say {'good' if rule_says else 'bad'}, "
        f"I said {'good' if i_said else 'bad'}: {item['answer']}"
    )


PASS_AT_K_RUNS = 10       # how many times to ask
PASS_AT_K_REQUIRED = 8    # how many must pass rule_check


def test_question_1_passes_at_least_8_of_10():
    question = "Can I return a hammer I bought 3 weeks ago?"
    answers = [ask(question) for _ in range(PASS_AT_K_RUNS)]
    passed = sum(rule_check(question, answer) for answer in answers)
    assert passed >= PASS_AT_K_REQUIRED, (
        f"only {passed}/{PASS_AT_K_RUNS} answers passed rule_check "
        f"(needed {PASS_AT_K_REQUIRED}):\n" + "\n".join(answers)
    )
