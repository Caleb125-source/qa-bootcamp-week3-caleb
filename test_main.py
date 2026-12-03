from main import get_weather, add, divide

def test_get_weather():
    assert get_weather(25) == "hot"
    assert get_weather(15) == "cold"
    assert get_weather(20) == "cold"

def test_add():
    assert add(2,3) == 5

def test_divide():
    assert divide(10,2) == 5
    try:
        divide(10,0)
        assert False, "Expected ValueError"
    except ValueError:
        pass