"""Discount codes. Prices in euros."""


def apply_code(code, amount):
    """The amount after the code."""
    if code is None:
        return amount
    if code == "TEN":
        return round(amount * 0.9, 2)
    if code == "FIVER":
        return max(0.0, amount - 5.0)
    raise ValueError(f"unknown code: {code}")
