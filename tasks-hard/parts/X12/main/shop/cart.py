"""Prices of a cart, in whole cents."""
from shop.money import percent

REGIONS = {"eu": 0, "ch": 8}


def quote(items, region="eu"):
    """items: [(name, cents, quantity)]. Returns {"goods", "surcharge", "total"} in cents."""
    if region not in REGIONS:
        raise ValueError(f"unknown region: {region}")
    goods = sum(cents * quantity for _, cents, quantity in items)
    surcharge = percent(goods, REGIONS[region])
    return {"goods": goods, "surcharge": surcharge, "total": goods + surcharge}
