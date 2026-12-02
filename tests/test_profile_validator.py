import pytest

from profile_validator import is_notified


# One row per case: (user, expected). The id names each row in the test output.
@pytest.mark.parametrize(
    "user, expected",
    [
        pytest.param({"id": 1, "username": "amina", "settings": {"notifications": True}}, True, id="notifications_on"),
        pytest.param({"id": 2, "username": "brian"}, False, id="settings_missing"),
        pytest.param({"id": 3, "username": "chebet", "settings": {}}, False, id="notifications_missing"),
        pytest.param({"id": 4, "username": "daudi", "settings": {"notifications": False}}, False, id="notifications_off"),
        pytest.param({"id": 5, "username": "esther", "settings": None}, False, id="settings_is_none"),
        pytest.param({"id": 6, "username": "faith", "settings": {"notifications": None}}, False, id="notifications_is_none"),
    ],
)
def test_is_notified(user, expected):
    assert is_notified(user) is expected


# ---------------------------------------------------------------------------
# Original version: one test per case. Kept for reference; the parametrized
# test above covers the same six cases.
# ---------------------------------------------------------------------------

# # Case 1: notifications turned on
# def test_returns_true_when_notifications_on():
#     user = {"id": 1, "username": "amina", "settings": {"notifications": True}}
#     assert is_notified(user) is True
#
#
# # Case 2: no settings at all
# def test_returns_false_when_settings_missing():
#     user = {"id": 2, "username": "brian"}
#     assert is_notified(user) is False
#
#
# # Case 3: settings exist but don't mention notifications
# def test_returns_false_when_notifications_missing():
#     user = {"id": 3, "username": "chebet", "settings": {}}
#     assert is_notified(user) is False
#
#
# # Case 4: notifications turned off
# def test_returns_false_when_notifications_off():
#     user = {"id": 4, "username": "daudi", "settings": {"notifications": False}}
#     assert is_notified(user) is False
#
#
# # Case 5: settings key is there but holds None (bad data)
# def test_returns_false_when_settings_is_none():
#     user = {"id": 5, "username": "esther", "settings": None}
#     assert is_notified(user) is False
#
#
# # Case 6: notifications key is there but holds None (bad data one level down)
# def test_returns_false_when_notifications_is_none():
#     user = {"id": 6, "username": "faith", "settings": {"notifications": None}}
#     assert is_notified(user) is False
