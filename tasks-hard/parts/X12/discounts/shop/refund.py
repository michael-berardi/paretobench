"""Refunds."""
from shop.cart import cart_total


def refund(bought, kept, code=None):
    """What the customer gets back: the price paid less the price of what is kept, with the same code. Never negative."""
    return max(0.0, round(cart_total(bought, code) - cart_total(kept, code), 2))
