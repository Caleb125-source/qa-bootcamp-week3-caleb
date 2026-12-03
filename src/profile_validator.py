from typing import NotRequired, TypedDict


class UserSettings(TypedDict):
    notifications: NotRequired[bool]


class UserProfile(TypedDict):
    id: int
    username: str
    settings: NotRequired[UserSettings]


users: list[UserProfile] = [
    {"id": 1, "username": "amina", "settings": {"notifications": True}},   # notifications set
    {"id": 2, "username": "brian"},                                        # no settings
    {"id": 3, "username": "chebet", "settings": {}},                       # settings, no notifications
    {"id": 4, "username": "daudi", "settings": {"notifications": False}},  # explicitly off
]


def is_notified(user: UserProfile) -> bool:
    # .get() returns None instead of raising KeyError when a key is missing.
    # "or {}" also covers settings being present but set to None.
    settings = user.get("settings") or {}
    return settings.get("notifications", False)


if __name__ == "__main__":
    for user in users:
        print(f"User {user['id']} ({user['username']}): notifications = {is_notified(user)}")
