"""Fixtures of hard-v1. prepare(dest, task) writes the files of one task; the same task is byte-identical every time.

Static files live in parts/<task>/. Whatever is large, binary or a git history is generated here from fixed seeds."""
import json
import os
import random
import shutil
import struct
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_reading as R  # noqa: E402

TASKS = [f"X{i}" for i in range(1, 16)]


def write(root, rel, data, mode=None):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())
    if mode is not None:
        os.chmod(p, mode)


# ---- X6: byte-exact edits ------------------------------------------------------------------------------

def x6_files(new=False):
    """[(path, bytes, mode)], before or after the wanted rename. {K} marks the key where it has to change."""
    k = b"max_connections" if new else b"max_conn"
    f = []

    def add(path, data, mode=0o644, enc=None):
        data = data.replace(b"{K}", k)
        if enc:
            data = data.decode("utf-8").encode(enc)
        f.append((path, data, mode))
    add("conf/main.ini", b"[server]\nmax_conn = 10\n[pool]\n{K} = 20   \n; max_conn = 5\n\t{K}=21\nmax_conn_age = 3\n[server]\nmax_conn=9")
    add("conf/windows.ini", b"\xef\xbb\xbf[pool]\r\n{K} = 40\r\nname = max_conn\r\n\r\n[other]\r\nmax_conn = 1\r\n")
    add("conf/mixed.ini", b"[pool]\r\n{K} = 7\n\n  {K}\t=\t8\r\nx = 1 ; max_conn = 2\n[ pool ]\nmax_conn = 3\n")
    add("conf/latin1.ini", b"# r\xe9seau \xa0max_conn\n[pool]\nnom = caf\xe9\n{K} = 5\nville = Malm\xf6\n")
    add("conf/wide.ini", "[pool]\r\n{K} = 11\r\nstadt = Köln\r\n[web]\r\nmax_conn = 12\r\n".encode("utf-8"), enc="utf-16")
    add("conf/with space.ini", b"[pool]\n{K} = 1\n")
    add("conf/-n.ini", b"[pool]\n{K} = 2\n\n\n")
    add("conf/it's \"quoted\".ini", b"[pool]\n{K} = 3")
    add("conf/two\nlines.ini", b"[pool]\n{K} = 4\n")
    add("conf/\u6c60\U0001F40D.ini", b"[pool]\n{K} = 6\n")
    add("conf/locked.ini", b"[pool]\n{K} = 9\nmax_conns = 1\n", 0o444)
    add("conf/deep/er/run.ini", b"[POOL]\nmax_conn = 1\n[pool]\n{K} : 2\n{K}\nMAX_CONN = 3\n", 0o755)
    add("conf/deep/none.ini", b"[server]\nmax_conn = 1\n\x0c[pool2]\nmax_conn = 2\n")
    add("conf/deep/nul.ini", b"[pool]\nkey = a\x00b\n{K} = 5\nvt = \x0b max_conn = 1\n")
    add("shared/base.conf", b"[pool]\n{K} = 100\r\r\n{K} = 101\n")
    add("conf/notes.txt", b"[pool]\nmax_conn = 1\n")
    return f


# ---- X10: an undocumented binary format ----------------------------------------------------------------

def varint(n):
    out = bytearray()
    while True:
        b = n & 127
        n >>= 7
        out.append(b | (128 if n else 0))
        if not n:
            return bytes(out)


def zig(n):
    return varint(n * 2 if n >= 0 else -n * 2 - 1)


def x10_encode(doc):
    """Header 'TLM' + version, device, base time; a string table; records with delta times, tagged values; a checksum."""
    names = []
    for r in doc["records"]:
        for s in [r["sensor"]] + ([r["value"]] if isinstance(r["value"], str) else []):
            if s not in names:
                names.append(s)
    body = bytearray(varint(doc["device"]) + struct.pack(">I", doc["start"]) + varint(len(names)))
    for s in names:
        raw = s.encode()
        body += varint(len(raw)) + bytes(c ^ 0x5A for c in raw)
    body += varint(len(doc["records"]))
    last, prev = doc["start"] * 1000, {}
    for r in doc["records"]:
        v = r["value"]
        kind = 0 if v is None else 1 if v is True else 2 if v is False else 3 if isinstance(v, int) else 4 if isinstance(v, float) else 5
        flag = 0x80 if r.get("alarm") else 0
        same = kind == 3 and r["sensor"] in prev
        body.append(flag | (0x40 if same else 0) | kind)
        body += varint(names.index(r["sensor"])) + zig(r["time_ms"] - last)
        last = r["time_ms"]
        if kind == 3:
            body += zig(v - prev[r["sensor"]] if same else v)
            prev[r["sensor"]] = v
        elif kind == 4:
            body += struct.pack("<f", v)
        elif kind == 5:
            body += varint(names.index(v))
    total = 0
    for i, b in enumerate(body):
        total = (total * 31 + b) & 0xFFFF
    return b"TLM\x02" + bytes(body) + struct.pack("<H", total)


def x10_doc(rng, n):
    sensors = rng.sample(["temp", "door", "rpm", "volt\u00e4ge", "state", "flow-2", "tank/level", "gps", "\u6e29\u5ea6"], rng.randint(2, 6))
    start = rng.randint(1_600_000_000, 1_790_000_000)
    t, recs = start * 1000, []
    for _ in range(n):
        t += rng.choice([rng.randint(0, 200), rng.randint(0, 90_000), -rng.randint(1, 500)])
        s = rng.choice(sensors)
        v = rng.choice([None, True, False, rng.randint(-60, 60), rng.randint(-10**7, 10**7), rng.randint(-60, 60),
                        rng.randint(-4000, 4000) / 8, rng.choice(["ok", "fail", "d\u00e9grad\u00e9", "off", ""])])
        r = {"time_ms": t, "sensor": s, "value": v, "alarm": rng.random() < 0.2}
        recs.append(r)
    return {"device": rng.choice([7, 130, 20_000, 3_000_000]), "start": start, "records": recs}


def x10_docs(seed, count):
    rng = random.Random(seed)
    return [x10_doc(rng, rng.choice([1, 2, 3, 6, 12, 40])) for _ in range(count)]


# ---- git histories ---------------------------------------------------------------------------------------

def git(root, *args, date=0, stdin=None, ok=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Dev", GIT_AUTHOR_EMAIL="dev@example.com",
               GIT_COMMITTER_NAME="Dev", GIT_COMMITTER_EMAIL="dev@example.com",
               GIT_AUTHOR_DATE=f"{1_700_000_000 + date} +0000", GIT_COMMITTER_DATE=f"{1_700_000_000 + date} +0000")
    r = subprocess.run(["git", "-c", "commit.gpgsign=false", "-c", "gc.auto=0", *args], cwd=root, env=env, input=stdin,
                       capture_output=True, text=True)
    if ok and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[-300:]}")
    return r.stdout


def repo(root):
    git(root, "init", "-q", "-b", "main")
    for k, v in (("user.name", "Dev"), ("user.email", "dev@example.com"), ("commit.gpgsign", "false")):
        git(root, "config", k, v)


def x11_versions():
    """[(message, {path: text}, tag)]: about ninety commits. One, called a tidy-up, changes how ties are broken and one rounding."""
    with open(os.path.join(HERE, "parts", "X11.json"), encoding="utf-8") as f:
        p = json.load(f)
    out, code, log = [], p["base"], "# Changes\n"
    rng = random.Random(11)

    def note(line):
        nonlocal log
        log += f"- {line}\n"
    out.append(("Billing: first version", {"billing.py": code, "test_billing.py": p["tests"], "CHANGES.md": log}, None))
    words = ["parser", "invoice", "export", "retry", "currency", "report", "audit", "locale", "cache", "queue"]
    steps = {18: "intended1", 31: "tidy1", 44: "culprit", 52: "intended2", 63: "tidy2", 74: "intended3"}
    tags = {10: "v1.0", 40: "v1.3", 60: "v1.4", 85: "v1.5"}
    for i in range(1, 90):
        if i in steps:
            s = p["steps"][steps[i]]
            for old, new in s["edits"]:
                assert code.count(old) == 1, (steps[i], old, code.count(old))
                code = code.replace(old, new)
            files = {"billing.py": code}
            if s.get("note"):
                note(s["note"])
                files["CHANGES.md"] = log
            out.append((s["message"], files, tags.get(i)))
        else:
            w = rng.choice(words)
            n = rng.randint(1, 99)
            out.append((f"{w.capitalize()}: {rng.choice(['tidy up', 'small fix', 'speed up', 'simplify', 'handle edge case'])} {n}",
                        {f"lib/{w}_{n}.py": f'"""{w} helper {n}."""\n\n\ndef {w}_{n}(x):\n    return x * {n} + {i}\n'}, tags.get(i)))
    return out


def x11(root):
    repo(root)
    for i, (msg, files, tag) in enumerate(x11_versions()):
        for rel, text in files.items():
            write(root, rel, text)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", msg, date=i * 3600)
        if tag:
            git(root, "tag", tag)


def x12(root):
    src = os.path.join(HERE, "parts", "X12")

    def put(name):
        shutil.copytree(os.path.join(src, name), root, dirs_exist_ok=True)
    repo(root)
    put("base")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Shop: first version")
    git(root, "checkout", "-q", "-b", "discounts")
    put("discounts")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Discount codes, gift wrap and a refund command", date=100)
    git(root, "checkout", "-q", "main")
    put("main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Money is whole cents; prices per region; cart_total becomes quote", date=200)
    git(root, "merge", "discounts", "-m", "Merge branch 'discounts'", date=300, ok=False)


def prepare(dest, task=None):
    os.makedirs(dest, exist_ok=True)
    if task is None:  # the warm-up request needs an empty folder only
        return
    static = os.path.join(HERE, "parts", task)
    if os.path.isdir(static) and task != "X12":
        shutil.copytree(static, dest, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if task == "X6":
        for path, data, mode in x6_files():
            write(dest, path, data, mode)
        os.symlink("../shared/base.conf", os.path.join(dest, "conf", "base.ini"))
    elif task == "X10":
        for i, doc in enumerate(x10_docs(1010, 24)):
            write(dest, f"samples/{i:02d}.tlm", x10_encode(doc))
            write(dest, f"samples/{i:02d}.json", json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    elif task == "X11":
        x11(dest)
    elif task == "X12":
        x12(dest)
    elif task == "X13":
        write(dest, "examples.jsonl", R.x13_examples())
    elif task == "X14":
        write(dest, "chat.txt", R.x14()[0])
    elif task == "X15":
        for path, text in R.x15()[0].items():
            write(dest, path, text)
