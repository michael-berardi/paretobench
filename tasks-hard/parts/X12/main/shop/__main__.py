import sys

from shop.cart import quote
from shop.money import parse_cents, show


def parse(text):
    name, price, quantity = text.rsplit(":", 2)
    return name, parse_cents(price), int(quantity)


def main(argv):
    if argv[:1] == ["total"]:
        args, region = argv[1:], "eu"
        if args[:1] == ["--region"]:
            region, args = args[1], args[2:]
        try:
            print(show(quote([parse(a) for a in args], region)["total"]))
        except ValueError as e:
            print(f"shop: {e}", file=sys.stderr)
            return 1
        return 0
    print("usage: shop total [--region R] ITEM...", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
