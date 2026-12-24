"""Prices of a cart."""
from shop.codes import apply_code

GIFT_WRAP = 3.5


def cart_total(items, code=None, gift=False):
    """items: [(name, price, quantity)], prices in euros. The code applies to the goods, not to the gift wrap."""
    total = 0.0
    for name, price, quantity in items:
        if quantity < 1:
            raise ValueError(f"bad quantity for {name}: {quantity}")
        total += price * quantity
    total = apply_code(code, round(total, 2))
    if gift:
        total += GIFT_WRAP
    return round(total, 2)
