"""Dummy helpers, only there to have something to test."""


def add(a: int, b: int) -> int:
    return a + b


def greet(name: str) -> str:
    return f"Hello {name.strip() or 'stranger'} 👋"


def is_even(number: int) -> bool:
    return number % 2 == 0
