s = open("match.py").read()
a, b = s.index("def match("), s.index('if __name__')
s = s[:a] + '''def match(window, quotes, orders):
    """Per symbol: quotes sorted by time under a segment tree of (price, -time, -index), smallest first."""
    groups = {}
    for i, (symbol, time, price) in enumerate(quotes):
        groups.setdefault(symbol, []).append((time, i, price))
    none = (float("inf"), 0, 0)
    trees = {}
    for symbol, items in groups.items():
        items.sort(key=lambda x: (x[0], x[1]))
        size = 1
        while size < len(items):
            size *= 2
        tree = [none] * (2 * size)
        for k, (time, i, price) in enumerate(items):
            tree[size + k] = (price, -time, -i)
        for k in range(size - 1, 0, -1):
            tree[k] = min(tree[2 * k], tree[2 * k + 1])
        trees[symbol] = ([x[0] for x in items], size, tree, {i: k for k, (_, i, _) in enumerate(items)})
    result = []
    for symbol, time, limit in orders:
        if symbol not in trees:
            result.append(-1)
            continue
        times, size, tree, place = trees[symbol]
        lo, hi, best = bisect_left(times, time - window) + size, bisect_right(times, time) + size, none
        while lo < hi:
            if lo & 1:
                best = min(best, tree[lo])
                lo += 1
            if hi & 1:
                hi -= 1
                best = min(best, tree[hi])
            lo >>= 1
            hi >>= 1
        if best is none or best[0] > limit:
            result.append(-1)
            continue
        i = -best[2]
        result.append(i)
        k = place[i] + size
        tree[k] = none
        while k > 1:
            k >>= 1
            tree[k] = min(tree[2 * k], tree[2 * k + 1])
    return result


''' + s[b:]
s = s.replace("import json\nimport sys\n", "import json\nimport sys\nfrom bisect import bisect_left, bisect_right\n")
open("match.py", "w").write(s)
