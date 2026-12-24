import sys

from shop.cart import cart_total


def parse(text):
    name, price, quantity = text.split(":")
    return name, float(price), int(quantity)


def main(argv):
    if argv[:1] == ["total"]:
        print(f"{cart_total([parse(a) for a in argv[1:]]):.2f}")
        return 0
    print("usage: shop total ITEM...", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
