"""Whole cents. See docs/money.md."""
from decimal import Decimal


def parse_cents(text):
    cents = Decimal(text) * 100
    if cents != int(cents):
        raise ValueError(f"not a whole number of cents: {text}")
    return int(cents)


def percent(cents, rate):
    """rate percent of cents, rounded once, half up."""
    return (cents * rate * 2 + 100) // 200


def show(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"
