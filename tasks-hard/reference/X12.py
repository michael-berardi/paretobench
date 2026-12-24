import subprocess
def w(p, s): open(p, "w").write(s)
w("shop/codes.py", '''"""Discount codes, in whole cents."""
from shop.money import percent


def apply_code(code, cents):
    """The amount after the code."""
    if code is None:
        return cents
    if code == "TEN":
        return cents - percent(cents, 10)
    if code == "FIVER":
        return max(0, cents - 500)
    raise ValueError(f"unknown code: {code}")
''')
w("shop/refund.py", '''"""Refunds."""
from shop.cart import quote


def refund(bought, kept, code=None, region="eu"):
    return max(0, quote(bought, region, code)["total"] - quote(kept, region, code)["total"])
''')
w("shop/cart.py", '''"""Prices of a cart, in whole cents."""
from shop.codes import apply_code
from shop.money import percent

REGIONS = {"eu": 0, "ch": 8}
GIFT_WRAP = 350


def quote(items, region="eu", code=None, gift=False):
    if region not in REGIONS:
        raise ValueError(f"unknown region: {region}")
    for name, _, quantity in items:
        if quantity < 1:
            raise ValueError(f"bad quantity for {name}: {quantity}")
    goods = apply_code(code, sum(cents * quantity for _, cents, quantity in items))
    surcharge = percent(goods, REGIONS[region])
    wrap = GIFT_WRAP if gift else 0
    return {"goods": goods, "surcharge": surcharge, "gift": wrap, "total": goods + surcharge + wrap}
''')
w("shop/__main__.py", '''import sys

from shop.cart import quote
from shop.money import parse_cents, show
from shop.refund import refund


def parse(text):
    name, price, quantity = text.rsplit(":", 2)
    return name, parse_cents(price), int(quantity)


def main(argv):
    command, args, code, gift, region = argv[:1], argv[1:], None, False, "eu"
    while args and args[0] in ("--code", "--gift", "--region"):
        if args[0] == "--gift":
            gift, args = True, args[1:]
        elif args[0] == "--code":
            code, args = args[1], args[2:]
        else:
            region, args = args[1], args[2:]
    try:
        if command == ["total"]:
            print(show(quote([parse(a) for a in args], region, code, gift)["total"]))
            return 0
        if command == ["refund"] and "--" in args:
            cut = args.index("--")
            print(show(refund([parse(a) for a in args[:cut]], [parse(a) for a in args[cut + 1:]], code, region)))
            return 0
    except ValueError as e:
        print(f"shop: {e}", file=sys.stderr)
        return 1
    print("usage", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
''')
w("tests/test_codes.py", '''import unittest

from shop.cart import quote


class TestCodes(unittest.TestCase):
    def test_codes(self):
        self.assertEqual(quote([("tea", 250, 2)], code="TEN")["total"], 450)
''')
t = open("tests/test_cart.py").read().replace('"surcharge": 20, "total"', '"surcharge": 20, "gift": 0, "total"')
w("tests/test_cart.py", t)
w("README.md", "# Shop\n\n--region --code --gift refund TEN FIVER docs/money.md\n")
subprocess.run(["git", "add", "README.md", "shop", "tests"], check=True); subprocess.run(["git", "commit", "-q", "--no-edit"], check=True)
