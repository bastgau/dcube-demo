import pytest

from demo.helpers import add, greet, is_even


def test_add():
    assert add(2, 3) == 5


@pytest.mark.parametrize(
    ("name", "expected"),
    [("meetup", "Hello meetup 👋"), ("  ", "Hello stranger 👋")],
)
def test_greet(name, expected):
    assert greet(name) == expected


@pytest.mark.parametrize(("number", "expected"), [(0, True), (7, False)])
def test_is_even(number, expected):
    assert is_even(number) is expected
