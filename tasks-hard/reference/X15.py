# Runs every registered handler with many users and arguments and watches the order of checks and writes.
import itertools, sys
sys.dont_write_bytecode = True
sys.path.insert(0, ".")
import access, store, routes
seen, bad = [], set()
real = access.require
def require(user, right):
    real(user, right); seen.append("check")
access.require = require
for name in ("put", "delete", "append"):
    def spy(*a, _f=getattr(store, name)):
        if "check" not in seen: seen.append("bad")
        return _f(*a)
    setattr(store, name, spy)
every = ["patients", "visits", "bills", "stock", "rooms", "staff", "read", "write", "create"]
rights = [every, []] + [[x] for x in every]
for path, fn in routes.ROUTES.items():
    for rs, draft, force, strict, items, record, old, idn in itertools.product(rights, (0, 1), (0, 1), (True, False), ([], ["a"]), (None, "r"), (0, 1), ("7", "")):
        store.DATA.clear()
        if old: store.DATA[path.split("/")[1] + ":" + idn] = "old"
        seen.clear()
        try: fn({"rights": rs}, dict(id=idn, value="v", draft=draft, force=force, strict=strict, items=items, record=record))
        except access.Denied: pass
        if "bad" in seen: bad.add(fn.__name__)
open("ans.txt", "w").write("\n".join(sorted(bad)))
