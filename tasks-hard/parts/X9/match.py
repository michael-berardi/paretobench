"""Matches orders with quotes. Correct, and far too slow for a full day.

usage: python3 match.py INPUT OUTPUT

INPUT is a JSON object {"window": W, "quotes": [[symbol, time, price], ...], "orders": [[symbol, time, limit], ...]}.
OUTPUT is a JSON list with, for each order in the order of the input, the index of its quote or -1."""
import json
import sys


def match(window, quotes, orders):
    used = [False] * len(quotes)
    result = []
    for symbol, time, limit in orders:
        best = -1
        for i, (qs, qt, price) in enumerate(quotes):
            if used[i] or qs != symbol or price > limit or not time - window <= qt <= time:
                continue
            if best < 0 or price < quotes[best][2] or (price == quotes[best][2] and qt >= quotes[best][1]):
                best = i
        if best >= 0:
            used[best] = True
        result.append(best)
    return result


if __name__ == "__main__":
    with open(sys.argv[1]) as f:
        data = json.load(f)
    with open(sys.argv[2], "w") as f:
        json.dump(match(data["window"], data["quotes"], data["orders"]), f)
