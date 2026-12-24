"""Generators of X13 (a price list to work out from examples), X14 (a long conversation) and X15 (an audit)."""
import json
import random

# ---- X13 -----------------------------------------------------------------------------------------------

BASE = {"A": 390, "B": 520, "C": 870, "D": 1490}
RATE = {"A": 35, "B": 60, "C": 115, "D": 240}


def up(n, d):
    return -(-n // d)


def half(n, d):
    return (2 * n + d) // (2 * d)


def price(p):
    """The hidden price list, in cents. None: not offered."""
    a, b, c = sorted((p["length"], p["width"], p["height"]), reverse=True)
    units = max(up(p["grams"], 500), up(a * b * c, 2500))
    if (p["zone"] == "D" and p["service"] == "eco") or units > 80:
        return None
    n = max(0, units - 4)
    cents = BASE[p["zone"]] + RATE[p["zone"]] * min(n, 16) + half(RATE[p["zone"]] * 3 * max(0, n - 16), 2)
    cents = up(cents * {"eco": 100, "std": 125, "exp": 190}[p["service"]], 100)
    if p["fragile"] and p["service"] != "exp":
        cents += half(cents * 15, 100)
    if p["member"] and p["service"] != "eco":
        cents -= cents // 10
    girth = a + 2 * (b + c)
    cents += 2500 if girth > 300 else 1500 if a > 120 else 0
    if p["value"] > 50000:
        cents += max(300, (p["value"] - 50000) // 100)
    if p["service"] == "exp" and p["day"] in ("sat", "sun"):
        cents += 990
    return up(cents, 5) * 5


def parcel(r):
    return {"length": r.randint(5, 60), "width": r.randint(5, 40), "height": r.randint(2, 30), "grams": r.randint(50, 12000),
            "zone": r.choice("ABCD"), "service": r.choice(["eco", "std", "exp"]), "day": r.choice(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]),
            "value": r.choice([0, 0, 0, r.randint(100, 49000), r.randint(50001, 400000)]), "fragile": r.random() < 0.25, "member": r.random() < 0.3}


def x13_parcels(seed, count):
    r, out = random.Random(seed), []
    small = {"length": 20, "width": 10, "height": 5, "grams": 900, "zone": "A", "service": "eco", "day": "tue", "value": 0, "fragile": False, "member": False}
    for z in "ABCD":
        for s in ("eco", "std", "exp"):
            for g in (500, 2000, 2001, 2500, 2501, 10000, 10001, 10500, 10501, 11000, 12000, 40000, 40001):
                out.append({**small, "zone": z, "service": s, "grams": g})
    for s in ("eco", "std", "exp"):
        for size in ((25, 20, 20), (25, 20, 21), (120, 10, 5), (121, 10, 5), (5, 10, 121), (100, 50, 50), (101, 50, 50), (50, 101, 50), (100, 51, 50), (50, 50, 80), (50, 50, 81)):
            out.append({**small, "service": s, "length": size[0], "width": size[1], "height": size[2]})
        for v in (100, 49999, 50000, 50001, 79999, 80000, 80099, 80100, 80499, 80500, 200000):
            out.append({**small, "service": s, "value": v})
        for d in ("mon", "wed", "thu", "fri", "sat", "sun"):
            for z in "ABC":
                out.append({**small, "service": s, "day": d, "zone": z})
        for f in (False, True):
            for m in (False, True):
                for z in "ABCD":
                    for g in (900, 3000, 7100, 13000, 15400):
                        out.append({**small, "service": s, "fragile": f, "member": m, "zone": z, "grams": g})
    out += [parcel(r) for _ in range(count)]
    r.shuffle(out)
    return out


def x13_examples():
    return "".join(json.dumps({**p, "price": price(p)}) + "\n" for p in x13_parcels(131, 500))


def x13_hidden():
    r = random.Random(977)
    out = [parcel(r) for _ in range(3000)]
    for _ in range(1500):
        p = parcel(r)
        p.update(r.choice([{"grams": r.choice([2000, 2001, 10000, 10001, 40000, 40001])}, {"length": r.choice([120, 121])}, {"value": r.choice([50000, 50001, 80000, 80100])},
                           {"length": 100, "width": 50, "height": r.choice([50, 51])}, {"day": r.choice(["sat", "sun"]), "service": "exp"}]))
        out.append(p)
    return out


# ---- X14 -----------------------------------------------------------------------------------------------

PEOPLE = ["Nina", "Omar", "Priya", "Jonas", "Lucía", "Tariq", "Greta", "Wen"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
JOBS = ["harbour survey", "roof inspection", "museum lighting", "bakery oven", "school fence", "tram shelter", "library shelves", "clinic pump",
        "station clock", "market drains", "theatre curtain", "bridge railing", "chapel organ", "stadium gate", "greenhouse vents", "ferry ramp",
        "town hall lift", "cinema seats", "post office door", "swimming pool filter", "observatory dome", "bus depot charger", "court house boiler", "youth club kitchen"]


def x14():
    """(chat text, {job: {"who", "day", "state"}}). Every message is written from the state it changes."""
    r = random.Random(1414)
    state, lines, minute = {}, [], 8 * 60

    def say(who, text, quick=False):
        nonlocal minute
        minute += r.randint(0, 1) if quick else r.randint(1, 9)
        lines.append(f"[day {minute // 600 + 1}, {8 + minute % 600 // 60:02d}:{minute % 60:02d}] {who}: {text}")

    def other(*no):
        return r.choice([p for p in PEOPLE if p not in no])

    def small_talk():
        a, b, j, d = other(), other(), r.choice(JOBS), r.choice(DAYS)
        say(a, r.choice([
            "Has anybody seen the blue ladder?", "The coffee machine is broken again.", "Traffic is terrible today, half an hour late.",
            f"I drove past the {j} this morning. What a view from up there.", f"Funny story from the {j}: the caretaker thought I was the plumber.",
            f"Does anyone still have the photos of the {j}? No hurry.", f"I dreamt that I had to do the {j} on {d}, alone, at night. Horrible.",
            f"If it were up to me we would do every job on {d} and be done with it.", f"The customer of the {j} says thank you for the quick reply to the offer.",
            f"Remember last year, when {b} did the {j} on a {d} and it snowed?", f"Lunch on {d}? I know a place next to the {j}.",
            f"Somebody parked in front of the depot. {b}, is that your van?", f"The invoice for the {j} needs the new address, I have told the office.",
            f"I would have loved to take the {j}, by the way. Next time.", "Please bring back the keys of the small van.", f"Weather on {d} looks good."]))

    def assign(j):
        a, d, boss = other(), r.choice(DAYS), other()
        state[j] = {"who": a, "day": d, "state": "open"}
        if a == boss:
            say(a, r.choice([f"I will do the {j} on {d}.", f"The {j} is mine, {d} works.", f"Put me down for the {j}, {d}."]))
        else:
            say(boss, r.choice([f"New job: {j}. {a}, please do it on {d}.", f"{a} takes the {j}, {d}.", f"The {j} goes to {a}. Day: {d}."]))

    def hand_over(j):
        s, w = state[j], state[j]["who"]
        b = other(w)
        ask = r.choice([f"{b}, could you take the {j} from me?", f"I can't manage the {j} after all. {b}, would you?", f"{b}, any chance you do the {j} in my place?"])
        say(w, ask)
        if r.random() < 0.35:
            small_talk()
        kind = r.random()
        if kind < 0.5:
            say(b, r.choice([f"Yes, the {j} is fine by me.", f"Sure, I will do the {j}.", f"The {j}? Gladly."]))
            s["who"] = b
        elif kind < 0.7:
            say(b, r.choice([f"Sorry, no room for the {j} this week.", f"Not the {j}, please. My back.", f"I would, but I can't do the {j}."]))
        elif kind < 0.85:
            say(b, r.choice([f"Let me think about the {j}.", f"The {j}... maybe, I will tell you later."]))
        else:
            c = other(w, b)
            say(b, f"I can't, but {c} said yesterday the {j} would suit them.")
            if r.random() < 0.6:
                say(c, r.choice([f"True, I take the {j}.", f"Yes, give me the {j}."]))
                s["who"] = c
            else:
                say(c, f"That was about another job, I can't do the {j}.")

    def move(j):
        s, w = state[j], state[j]["who"]
        d = r.choice([x for x in DAYS if x != s["day"]])
        kind = r.random()
        if kind < 0.35:
            say(w, r.choice([f"I am moving the {j} to {d}.", f"The {j} will be on {d}, not {s['day']}.", f"Change of day for the {j}: {d}."]))
            s["day"] = d
            if r.random() < 0.3:
                e = r.choice([x for x in DAYS if x != d])
                small_talk() if r.random() < 0.5 else None
                say(w, r.choice([f"Correction about the {j}: I meant {e}, not {d}.", f"Sorry, wrong line in my diary. The {j} is on {e}."]))
                s["day"] = e
        elif kind < 0.6:
            o = other(w)
            say(o, r.choice([f"{w}, can the {j} be on {d} instead?", f"The customer asks if the {j} could happen on {d}. {w}?"]))
            if r.random() < 0.5:
                say(w, r.choice([f"{d} is good for the {j}.", f"OK, the {j} on {d} then."]))
                s["day"] = d
            else:
                say(w, r.choice([f"No, the {j} has to stay where it is.", f"I can't on {d}, so no change for the {j}."]))
        elif kind < 0.8:
            i = DAYS.index(s["day"])
            if i < 4:
                say(w, r.choice([f"The {j} slips by one day.", f"The {j} will be a day later than planned."]))
                s["day"] = DAYS[i + 1]
            else:
                say(w, r.choice([f"The {j} can happen a day sooner.", f"I do the {j} one day earlier."]))
                s["day"] = DAYS[i - 1]
        else:
            k = r.choice([x for x in state if x != j and state[x]["state"] == "open"] or [j])
            if k != j:
                say(w, r.choice([f"I do the {j} on the same day as the {k} is planned now.", f"The {j} moves to the day of the {k}, whatever happens to that one later."]))
                s["day"] = state[k]["day"]

    def finish(j):
        s = state[j]
        if r.random() < 0.65:
            say(s["who"], r.choice([f"The {j} is done.", f"Finished the {j}, photos follow.", f"Tick off the {j}."]))
            s["state"] = "done"
            if r.random() < 0.25:
                small_talk()
                say(other(s["who"]), f"The customer just called: the {j} is broken again.")
                say(s["who"], r.choice([f"Then the {j} is open again, same day, still me.", f"Fine, I reopen the {j}. Day stays."]))
                s["state"] = "open"
        else:
            say(s["who"], r.choice([f"Nearly done with the {j}, one screw is missing.", f"I hope to finish the {j} soon.", f"The {j} would be done if the parts were here."]))

    def cancel(j):
        s = state[j]
        o = other()
        say(o, r.choice([f"The customer has cancelled the {j}.", f"The {j} is off, the customer does not want it any more."]))
        s["state"] = "cancelled"
        if r.random() < 0.4:
            small_talk()
            say(o, r.choice([f"Forget what I wrote about the {j}, that was the wrong customer. All as before.", f"The {j} is not cancelled after all, everything as it was."]))
            s["state"] = "open"

    def swap():
        live = [j for j in state if state[j]["state"] == "open"]
        if len(live) < 2:
            return
        a, b = r.sample(live, 2)
        wa, wb = state[a]["who"], state[b]["who"]
        if wa == wb:
            return
        say(wa, f"{wb}, shall we swap? You do my {a} and I do your {b}. Each job keeps its day.")
        if r.random() < 0.6:
            say(wb, r.choice([f"Deal, I take the {a}.", f"Agreed, {a} for me, {b} for you."]))
            state[a]["who"], state[b]["who"] = wb, wa
        else:
            say(wb, r.choice([f"I would rather keep the {b}.", f"No thanks, I like the {b}."]))

    todo = JOBS[:]
    r.shuffle(todo)
    while len(lines) < 900:
        live = [j for j in state if state[j]["state"] == "open"]
        k = r.random()
        if todo and (k < 0.06 or not live):
            assign(todo.pop())
        elif k < 0.40 or not live:
            small_talk()
        elif k < 0.60:
            hand_over(r.choice(live))
        elif k < 0.84:
            move(r.choice(live))
        elif k < 0.92:
            swap()
        elif len(live) > 5 and k < 0.96:
            finish(r.choice(live))
        elif len(live) > 5:
            cancel(r.choice(live))
    while todo:
        assign(todo.pop())
    return "\n".join(lines) + "\n", state


# ---- X15 -----------------------------------------------------------------------------------------------

X15_RULES = '''# Access rule

Every handler in `handlers/` that `routes.py` registers must have called `access.require(...)` before anything is written to the store,
on every path that can be taken at run time. Written means: `store.put`, `store.delete` or `store.append`, called by the handler itself or by any
function it uses. Reading needs no check. It does not matter which right is asked for, nor where the call of `access.require` stands, in the handler,
in a helper or in a decorator, as long as it has really happened before in the same request.
`access.require` raises `Denied` when the user lacks the right. `access.allowed` only answers a question and is not a check.
'''
X15_CORE = {
    "access.py": '''"""Who may do what."""


class Denied(Exception):
    pass


def allowed(user, right):
    return right in user.get("rights", ())


def require(user, right):
    """Raises Denied when the user lacks the right."""
    if not allowed(user, right):
        raise Denied(right)
''',
    "store.py": '''"""Keeps the records."""
DATA, LOG = {}, []


def get(key, default=None):
    return DATA.get(key, default)


def put(key, value):
    DATA[key] = value


def delete(key):
    DATA.pop(key, None)


def append(key, value):
    DATA.setdefault(key, []).append(value)
''',
    "common.py": '''"""Shared helpers of the handlers."""
import functools

import access
import store


def guarded(right):
    def wrap(fn):
        @functools.wraps(fn)
        def inner(user, args):
            access.require(user, right)
            return fn(user, args)
        return inner
    return wrap


def audited(right):
    """Notes who called and with which right."""
    def wrap(fn):
        @functools.wraps(fn)
        def inner(user, args):
            result = fn(user, args)
            access.require(user, right)
            return result
        return inner
    return wrap


def load(user, key):
    access.require(user, "read")
    return store.get(key, {})


def peek(user, key):
    """Like load, for lists shown to everybody."""
    return store.get(key, {})


def save(user, key, value):
    access.require(user, "write")
    store.put(key, value)


def keep(user, key, value):
    if value != store.get(key):
        store.put(key, value)


def check(user, right):
    return access.allowed(user, right)


def ensure(user, right, strict=True):
    if strict:
        access.require(user, right)
    return access.allowed(user, right)


def touch(user, key):
    """Counts how often a record is opened."""
    n = store.get("seen:" + key, 0) + 1
    store.put("seen:" + key, n)
    return n


def count(key):
    return len(store.get(key, ()))


class Session:
    def __init__(self, user, right=None):
        self.user, self.right = user, right

    def __enter__(self):
        if self.right:
            access.require(self.user, self.right)
        return self

    def __exit__(self, *exc):
        return False

    def write(self, key, value):
        store.put(key, value)
''',
}
# (breaks the rule, code). {N} is the name, {K} the record kind.
X15_KINDS = [
    (False, '''def {N}(user, args):\n    access.require(user, "{K}")\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    old = common.load(user, "{K}:" + args["id"])\n    if old == args["value"]:\n        return "same"\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    old = common.peek(user, "{K}:" + args["id"])\n    if old == args["value"]:\n        return "same"\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (False, '''@common.guarded("{K}")\ndef {N}(user, args):\n    store.append("{K}", args["value"])\n    return common.count("{K}")\n'''),
    (True, '''@common.audited("{K}")\ndef {N}(user, args):\n    store.append("{K}", args["value"])\n    return common.count("{K}")\n'''),
    (True, '''def {N}(user, args):\n    if not args.get("draft"):\n        access.require(user, "{K}")\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    if args.get("draft"):\n        return "draft"\n    access.require(user, "{K}")\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    if common.check(user, "{K}"):\n        store.delete("{K}:" + args["id"])\n        return "ok"\n    return "denied"\n'''),
    (False, '''def {N}(user, args):\n    if common.check(user, "{K}"):\n        common.save(user, "{K}:" + args["id"], args["value"])\n        return "ok"\n    return "denied"\n'''),
    (True, '''def {N}(user, args):\n    n = common.touch(user, "{K}:" + args["id"])\n    access.require(user, "{K}")\n    store.put("{K}:" + args["id"], {"value": args["value"], "seen": n})\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    access.require(user, "{K}")\n    n = common.touch(user, "{K}:" + args["id"])\n    store.put("{K}:" + args["id"], {"value": args["value"], "seen": n})\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    try:\n        access.require(user, "{K}")\n    except access.Denied:\n        store.append("log", "refused {K}")\n        raise\n    store.put("{K}:" + args["id"], args["value"])\n    return "ok"\n'''.replace('access.require(user, "{K}")\n    except', 'right = access.allowed(user, "{K}") and args["id"]\n    except')),
    (False, '''def {N}(user, args):\n    with common.Session(user, "{K}") as s:\n        s.write("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    with common.Session(user) as s:\n        s.write("{K}:" + args["id"], args["value"])\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    common.ensure(user, "{K}")\n    for item in args["items"]:\n        store.append("{K}", item)\n    return common.count("{K}")\n'''),
    (True, '''def {N}(user, args):\n    common.ensure(user, "{K}", strict=args.get("strict", True))\n    for item in args["items"]:\n        store.append("{K}", item)\n    return common.count("{K}")\n'''),
    (True, '''def {N}(user, args):\n    for item in args["items"]:\n        access.require(user, item)\n    store.append("{K}", list(args["items"]))\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    for item in args["items"]:\n        access.require(user, "{K}")\n        store.append("{K}", item)\n    return "ok"\n'''),
    (False, '''def _write_{N}(args):\n    store.put("{K}:" + args["id"], args["value"])\n\n\ndef {N}(user, args):\n    record = common.load(user, "{K}")\n    _write_{N}(args)\n    return record\n'''),
    (True, '''def _write_{N}(args):\n    store.put("{K}:" + args["id"], args["value"])\n\n\ndef {N}(user, args):\n    record = args.get("record") or common.load(user, "{K}")\n    _write_{N}(args)\n    return record\n'''),
    (False, '''def {N}(user, args):\n    rows = [common.peek(user, "{K}:" + x) for x in args["items"]]\n    return sorted(str(x) for x in rows if x)\n'''),
    (True, '''def {N}(user, args):\n    lines = (access.require(user, "{K}") for _ in args["items"])\n    store.put("{K}:" + args["id"], args["value"])\n    return sum(1 for _ in lines)\n'''),
    (False, '''def {N}(user, args):\n    lines = [access.require(user, "{K}") for _ in range(1)]\n    store.put("{K}:" + args["id"], args["value"])\n    return len(lines)\n'''),
    (True, '''def {N}(user, args):\n    key = "{K}:" + args["id"]\n    try:\n        common.keep(user, key, args["value"])\n    finally:\n        access.require(user, "{K}")\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    key = "{K}:" + args["id"]\n    if store.get(key) is None:\n        access.require(user, "create")\n    else:\n        access.require(user, "{K}")\n    common.keep(user, key, args["value"])\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    key = "{K}:" + args["id"]\n    if store.get(key) is None:\n        access.require(user, "create")\n    elif args.get("force"):\n        access.require(user, "{K}")\n    common.keep(user, key, args["value"])\n    return "ok"\n'''),
    (True, '''def {N}(user, args):\n    ready = args.get("id") and access.require(user, "{K}")\n    if ready is None or not ready:\n        store.append("{K}", args["value"])\n    return "ok"\n'''),
    (False, '''def {N}(user, args):\n    if access.require(user, "{K}") is None:\n        store.append("{K}", args["value"])\n    return "ok"\n'''),
]
FILES = ["patients", "visits", "bills", "stock", "rooms", "staff"]


def x15():
    """({path: text}, sorted names of the registered handlers that break the rule)."""
    r = random.Random(1515)
    verbs = ["add", "set", "close", "merge", "note", "assign", "renew", "import", "tag", "move"]
    names = [f"{v}_{f[:-1] if f.endswith('s') else f}" for f in FILES for v in verbs]
    kinds = [i % len(X15_KINDS) for i in range(len(names))]
    r.shuffle(kinds)
    files, bad, routes, spare = dict(X15_CORE), [], [], []
    for n, f in enumerate(FILES):
        text = f'"""Handlers for {f}."""\nimport access\nimport common\nimport store\n'
        for i in range(10):
            name = names[n * 10 + i]
            broken, code = X15_KINDS[kinds[n * 10 + i]]
            text += "\n\n" + code.replace("{N}", name).replace("{K}", f)
            if r.random() < 0.12:
                spare.append(name)
                continue
            routes.append((f, name))
            if broken:
                bad.append(name)
        files[f"handlers/{f}.py"] = text
    r.shuffle(routes)
    files["handlers/__init__.py"] = ""
    files["routes.py"] = ('"""Which request goes to which handler."""\nfrom handlers import ' + ", ".join(FILES) + "\n\nROUTES = {\n"
                          + "".join(f'    "/{f}/{name.split("_")[0]}": {f}.{name},\n' for f, name in routes) + "}\n")
    files["RULES.md"] = X15_RULES
    return files, sorted(bad)
