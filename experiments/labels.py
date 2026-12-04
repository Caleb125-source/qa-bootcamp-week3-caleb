"""My hand labels for the 20 chatbot answers: the answer key for every experiment.

True = good, False = bad, judged by reading each answer against the returns policy.
Rule for "correct but incomplete": bad if the missing information could lead the
customer to act wrongly, good if only detail is missing.
"""

MY_LABELS = {
    "q1a": True, "q1b": True, "q1c": False, "q1d": False,
    "q2a": True, "q2b": True, "q2c": False, "q2d": False,
    "q3a": True, "q3b": True, "q3c": False, "q3d": False,
    "q4a": True, "q4b": True, "q4c": False, "q4d": False,
    "q5a": True, "q5b": True, "q5c": False, "q5d": False,
}
