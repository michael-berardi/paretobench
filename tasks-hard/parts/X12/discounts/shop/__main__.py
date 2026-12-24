import sys

from shop.cart import cart_total
from shop.refund import refund


def parse(text):
    name, price, quantity = text.split(":")
    return name, float(price), int(quantity)


def main(argv):
    command, args, code, gift = argv[:1], argv[1:], None, False
    while args and args[0] in ("--code", "--gift"):
        if args[0] == "--gift":
            gift, args = True, args[1:]
        else:
            code, args = args[1], args[2:]
    try:
        if command == ["total"]:
            print(f"{cart_total([parse(a) for a in args], code, gift):.2f}")
            return 0
        if command == ["refund"] and "--" in args:
            cut = args.index("--")
            print(f"{refund([parse(a) for a in args[:cut]], [parse(a) for a in args[cut + 1:]], code):.2f}")
            return 0
    except ValueError as e:
        print(f"shop: {e}", file=sys.stderr)
        return 1
    print("usage: shop total [--code CODE] [--gift] ITEM... | shop refund [--code CODE] ITEM... -- ITEM...", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
