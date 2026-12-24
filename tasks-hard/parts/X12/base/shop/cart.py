"""Prices of a cart."""


def cart_total(items):
    """items: [(name, price, quantity)], prices in euros."""
    total = 0.0
    for name, price, quantity in items:
        total += price * quantity
    return round(total, 2)
