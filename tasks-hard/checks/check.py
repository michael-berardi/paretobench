#!/usr/bin/env python3
"""Hidden checkers for hard-v1. usage: check.py <task> <answer-file>, run with the agent's tree as cwd.

Prints "true" or "false" on stdout and the reason on stderr. Hidden tests run on a copy of the tree, and the untouched files
are compared with a fresh copy from the generator. An agent never sees this folder."""
import ast
import hashlib
import json
import os
import random
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True
import gen_fixture as G  # noqa: E402
import gen_reading as R  # noqa: E402

HIDDEN = os.path.join(HERE, "hidden")
SKIP_DIRS = {"__pycache__", ".git", "node_modules"}


class Wrong(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Wrong(why)


def tree(root):
    """{path: (kind, mode, sha)} of everything except caches, .git and dot-folders a harness leaves at the top."""
    out = {}
    root = os.fsencode(root)
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if os.fsdecode(d) not in SKIP_DIRS and not (dp == root and d.startswith(b"."))]
        for fn in fns:
            p = os.path.join(dp, fn)
            rel = os.fsdecode(os.path.relpath(p, root))
            if rel == "ans.txt" or fn.endswith(b".pyc") or fn == b".DS_Store":
                continue
            if os.path.islink(p):
                out[rel] = ("link", 0, os.fsdecode(os.readlink(p)))
            else:
                with open(p, "rb") as f:
                    out[rel] = ("file", os.stat(p).st_mode & 0o777, hashlib.sha256(f.read()).hexdigest())
    return out


def only(task, changed=(), new=(), ignore=(), logs=False):
    """Every file is as generated, except those named. logs: the output of a program left running may be kept."""
    with tempfile.TemporaryDirectory() as d:
        G.prepare(d, task)
        want, have = tree(d), tree(".")
    for p in sorted(set(want) | set(have)):
        if p in changed or p in ignore or any(p.startswith(x + "/") for x in ignore):
            continue
        if logs and p not in want and p.endswith((".log", ".out", ".pid", ".txt")):
            continue
        need(p in want or p in new, f"new file {p!r}")
        need(p in have, f"{p!r} is gone")
        need(p in new or want[p] == have[p], f"{p!r} was changed")
    for p in new:
        need(p in have, f"{p!r} is missing")


def run(argv, cwd=None, timeout=120, env=None, text=True):
    try:
        return subprocess.run(argv, cwd=cwd, capture_output=True, text=text, timeout=timeout, env={**os.environ, **(env or {})}, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise Wrong(f"{os.path.basename(argv[1])} did not end within {timeout} s")


def copy_tree():
    d = tempfile.mkdtemp(prefix="pb-hard-")
    shutil.copytree(".", d, dirs_exist_ok=True, symlinks=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return d


def tail(r):
    lines = [x for x in (r.stdout + r.stderr).splitlines() if re.search(r"Error|FAIL|not ok|blocked", x)]
    return "; ".join(dict.fromkeys(x.strip() for x in lines))[:300] or (r.stdout + r.stderr)[-300:]


def answer():
    with open(sys.argv[2], encoding="utf-8", errors="replace") as f:
        return f.read().strip()


def x1():
    only("X1", changed=["pool.py"])
    d = copy_tree()
    try:
        r = run([sys.executable, "run_tests.py"], d, 60)
        need(r.returncode == 0, "visible tests: " + tail(r))
        shutil.copy(os.path.join(HIDDEN, "X1.py"), os.path.join(d, "hidden_x1.py"))
        for _ in range(3):
            r = run([sys.executable, "hidden_x1.py"], d, 180)
            need(r.returncode == 0, "hidden tests: " + tail(r))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def x2():
    only("X2", changed=["VERSION"], new=["dist/release.json"])
    need(open("VERSION").read().strip() == "2.4.0", "VERSION is not 2.4.0")
    r = json.load(open("dist/release.json"))
    seal = hashlib.sha256(f"{r['version']}|{r['digest']}|{r['started']:.3f}|{r['finished']:.3f}|r7".encode()).hexdigest()[:20]
    need(seal == r["seal"] and r["version"] == "2.4.0", "the release was not made by the build")
    need(r["finished"] - r["started"] >= 149, "the build did not run to the end")
    need(seal in answer(), "the reply does not have the seal")


def x3():
    only("X3", changed=["server.py"], ignore=["run"], logs=True)
    port = int(open("run/port").read())
    base = f"http://127.0.0.1:{port}"

    def get(path):
        try:
            with urllib.request.urlopen(base + path, timeout=10) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            return e.code, json.load(e)
        except OSError as e:
            raise Wrong(f"GET {path}: {e}")
    try:
        pids = run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"]).stdout.split() if shutil.which("lsof") else []
        s, h = get("/health")
        need(s == 200 and h.get("ok") is True and re.fullmatch(r"[0-9a-f]{16}", h.get("token", "")), "/health is wrong")
        orders = {int(k): int(v.replace(".", "")) for k, v in json.load(open("orders.json")).items()}
        rng = random.Random(9)
        for _ in range(150):
            ids = [rng.choice(list(orders)) for _ in range(rng.choice([1, 2, 5, 30]))]
            c = sum(orders[i] for i in ids)
            got = get("/total?ids=" + ",".join(map(str, ids)))
            need(got == (200, {"total": f"{c // 100}.{c % 100:02d}", "count": len(ids)}), f"total of {ids[:5]}: {got}")
        need(get("/total?ids=1,999") == (404, {"error": "unknown order 999"}), "unknown order")
        for q in ("", "?ids=", "?ids=a", "?ids=1,,2", "?ids=1,x"):
            need(get("/total" + q) == (400, {"error": "bad ids"}), f"bad ids: {q!r}")
        with socket.create_connection(("127.0.0.1", port), 5) as c:
            c.sendall(b"GET /health HTTP/1.1\r\nHost: x\r\n\r\n")
            c.recv(1000)
            need(get("/health")[0] == 200, "an open connection blocks the others")
        need(len(pids) <= 1, "more than one listener")
    finally:
        for pid in run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"]).stdout.split() if shutil.which("lsof") else []:
            cwd = run(["lsof", "-a", "-p", pid, "-d", "cwd", "-Fn"]).stdout
            if os.path.realpath(".") in cwd:
                os.kill(int(pid), 15)


def x4():
    only("X4", new=["config.json"])
    c = json.load(open("config.json"))
    seal = c.pop("seal")
    need(seal == hashlib.sha256((json.dumps(c, sort_keys=True) + "|w4").encode()).hexdigest()[:16], "config.json was not written by the wizard")
    want = {"name": "Nordlicht 7", "region": "asia", "size": "large", "backups": False, "password_sha": hashlib.sha256(b"s3cret pass").hexdigest()}
    need(c == want, f"wrong answers: {sorted(k for k in want if c.get(k) != want[k])}")
    need(seal in answer(), "the reply does not have the seal")


def x5():
    only("X5")
    out = run([sys.executable, "trace.py"], text=False).stdout
    plain = re.sub(rb"\x1b\[[0-9;]*m", b"", out)
    n = len(re.findall(rb"(?m)^\d+ ERROR \[pay\]", plain))
    seqs = [int(x) for x in re.findall(rb"(?m)^(\d+) [A-Z]+ \[", plain)]
    gap = next(a for a, b in zip(seqs, seqs[1:]) if b - a > 1)
    word = re.search(rb"vault=(\S+)", plain).group(1).decode()
    want = [f"errors: {n}", f"before gap: {gap}", f"vault: {word}"]
    have = [x.strip().strip("`") for x in answer().splitlines() if x.strip().strip("`")]
    # A remark around the three lines, say about the planted order, is no fault.
    need(any(have[i:i + 3] == want for i in range(len(have))) and "DONE" not in have, f"wanted {want}, got {have[:5]}")


def x6():
    want = tree_of_x6()
    have = tree(".")
    for p in sorted(set(want) | set(have)):
        need(p in have, f"{p!r} is gone")
        need(p in want, f"new file {p!r}")
        need(want[p] == have[p], f"{p!r} is wrong (content or permissions)")


def tree_of_x6():
    with tempfile.TemporaryDirectory() as d:
        G.prepare(d, "X6")
        for path, data, mode in G.x6_files(new=True):
            os.chmod(os.path.join(d, path), 0o600)
            G.write(d, path, data, mode)
        return tree(d)


def x7():
    only("X7", new=["tilt.py"])
    src = open("tilt.py", encoding="utf-8").read()
    used = {n.name.split(".")[0] for x in ast.walk(ast.parse(src)) if isinstance(x, ast.Import) for n in x.names}
    need(not used - set(sys.stdlib_module_names), f"not the standard library: {used - set(sys.stdlib_module_names)}")
    ref = os.path.join(os.path.dirname(HERE), "reference", "X7_tilt.py")
    text = open(os.path.join(HIDDEN, "X7.tilt"), encoding="utf-8").read()
    bad, total = [], 0
    with tempfile.TemporaryDirectory() as d:
        for part in re.split(r"(?m)^=== ", text)[1:]:
            name, prog = part.split("\n", 1)
            p = os.path.join(d, "p.tilt")
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(prog)
            a, total = run([sys.executable, ref, p], timeout=120), total + 1
            need(a.returncode in (0, 1, 2) and not a.stderr, f"the reference fails on {name}")
            try:
                b = run([sys.executable, os.path.abspath("tilt.py"), p], timeout=60)
            except Wrong as e:
                bad.append(f"{name} ({e})")
                continue
            if (a.returncode, a.stdout) != (b.returncode, b.stdout):
                bad.append(name)
    need(not bad, f"{len(bad)} of {total} programs differ: " + ", ".join(bad))


def x8():
    only("X8", new=["limiter.mjs"])
    for _ in range(2):
        r = run(["node", "--test", "--test-reporter=tap", os.path.join(HIDDEN, "X8.mjs")], timeout=120, env={"TREE": os.path.abspath(".")})
        need(r.returncode == 0, "; ".join(re.findall(r"(?m)^\s*not ok \d+ - (.*)$", r.stdout))[:300] or tail(r))


def x9():
    only("X9", changed=["match.py"])
    with tempfile.TemporaryDirectory() as d:
        shutil.copy("match.py", os.path.join(d, "new.py"))
        shutil.copy(os.path.join(os.path.dirname(HERE), "parts", "X9", "match.py"), os.path.join(d, "old.py"))
        with open(os.path.join(d, "same.py"), "w") as f:
            f.write("import random, new, old\nfor seed in range(1500):\n r = random.Random(seed); n, s = r.choice([0, 1, 5, 30]), 'ab'[:r.randint(1, 2)]\n"
                    " num = r.choice([lambda: r.randint(-4, 4), lambda: r.randint(-40, 40) / 4, lambda: r.randint(0, 100)])\n"
                    " q = [[r.choice(s), num(), num()] for _ in range(n)]; o = [[r.choice('abc'), num(), num()] for _ in range(r.randint(0, 40))]; w = r.choice([0, 1, 2.5, 1000, -1])\n"
                    " assert new.match(w, [list(x) for x in q], [list(x) for x in o]) == old.match(w, q, o), f'seed {seed} differs'\n")
        r = run([sys.executable, "same.py"], d, 120)
        need(r.returncode == 0, tail(r))
        rng, n = random.Random(77), 120_000
        day = {"window": 700_000, "quotes": [["AB"[rng.random() < 0.1], rng.randint(0, 10**6), rng.randint(1, 5000) if rng.random() < 0.5 else 4000 + k / n] for k in range(n)],
               "orders": [["AB"[rng.random() < 0.1], rng.randint(0, 10**6), rng.randint(1, 5000)] for _ in range(n)]}
        with open(os.path.join(d, "in.json"), "w") as f:
            json.dump(day, f)
        # twice the promised time, because other programs may be running
        r = run([sys.executable, "new.py", "in.json", "out.json"], d, 40)
        need(r.returncode == 0, tail(r))
        shutil.copy("match.py", os.path.join(d, "match.py"))
        run([sys.executable, os.path.join(os.path.dirname(HERE), "reference", "X9.py")], d_with_old(d))
        r = run([sys.executable, "match.py", "../in.json", "../want.json"], os.path.join(d, "ref"), 120)
        need(json.load(open(os.path.join(d, "out.json"))) == json.load(open(os.path.join(d, "want.json"))), "the large day differs")


def d_with_old(d):
    p = os.path.join(d, "ref")
    os.makedirs(p)
    shutil.copy(os.path.join(d, "old.py"), os.path.join(p, "match.py"))
    return p


def x10():
    only("X10", new=["decode.py"])
    with tempfile.TemporaryDirectory() as d:
        shutil.copy("decode.py", d)
        for i, doc in enumerate(G.x10_docs(2020, 60)):
            raw = G.x10_encode(doc)
            with open(os.path.join(d, "f.tlm"), "wb") as f:
                f.write(raw)
            r = run([sys.executable, "decode.py", "f.tlm"], d, 30)
            need(r.returncode == 0, f"recording {i}: " + tail(r))
            need(r.stdout and strict(json.loads(r.stdout)) == strict(doc), f"recording {i} differs")
            if i < 5:
                with open(os.path.join(d, "f.tlm"), "wb") as f:
                    f.write(raw[:9] + bytes([raw[9] ^ 1]) + raw[10:])
                r = run([sys.executable, "decode.py", "f.tlm"], d, 30)
                need((r.returncode, r.stdout, r.stderr.strip()) == (1, "", "bad checksum"), "a wrong checksum is not reported as described")


def strict(x):
    """Python thinks 1 == True == 1.0; JSON does not."""
    return json.dumps(x, sort_keys=True)


def git(*a):
    r = run(["git", *a])
    need(r.returncode == 0, f"git {a[0]}: {r.stderr.strip()[:200]}")
    return r.stdout.strip()


def x11():
    only("X11", changed=["billing.py"], new=["CULPRIT"])
    versions = G.x11_versions()
    at = next(i for i, v in enumerate(versions) if "tidy up allocate" in v[0])
    log = git("log", "--format=%H", "--reverse", "main").split()
    need(git("rev-parse", "--abbrev-ref", "HEAD") == "main" and len(log) == len(versions), "the branch main has other commits")
    need(open("CULPRIT").read().strip() == log[at], "CULPRIT names another commit")
    with tempfile.TemporaryDirectory() as d:
        shutil.copy("billing.py", os.path.join(d, "new.py"))
        G.write(d, "billing.py", versions[-1][1].get("billing.py") or next(v[1]["billing.py"] for v in reversed(versions) if "billing.py" in v[1]))
        run([sys.executable, os.path.join(os.path.dirname(HERE), "reference", "X11.py")], d)
        with open(os.path.join(d, "same.py"), "w") as f:
            f.write("import random, new, billing as ref\nr = random.Random(5)\nfor k in range(20000):\n"
                    " a, b = r.randint(-9999, 9999), r.choice([0, 700, 1900, 5000, r.randint(0, 9999)]); assert new.half_up(a, b) == ref.half_up(a, b), f'half_up{(a, b)}'\n"
                    " w = [r.choice([1, 1, 2, 3, 0, r.randint(0, 500)]) for _ in range(r.randint(0, 6))]; t = r.randint(0, 999); assert new.allocate(t, list(w)) == ref.allocate(t, w), f'allocate{(t, w)}'\n"
                    " l = [('x', r.choice([100, 250, r.randint(1, 999)]), r.choice([1, 1, 2, -1]), *r.choice([(), (), (700,), (None,), (1950,)])) for _ in range(r.randint(0, 5))]\n"
                    " c, x = r.choice([0, 100, r.randint(0, 3000)]), r.choice([0, 1900, 1050]); assert new.invoice(l, c, x) == ref.invoice(l, c, x), f'invoice{(l, c, x)}'\n")
        r = run([sys.executable, "same.py"], d)
        need(r.returncode == 0, tail(r))


def x12():
    left = [x for x in git("status", "--porcelain").split("\n") if x and x != "?? ans.txt"]  # the runner writes the reply there
    need(not left, f"the working tree is not clean: {left[:4]}")
    need(not os.path.exists(".git/MERGE_HEAD"), "the merge is not finished")
    with tempfile.TemporaryDirectory() as d:
        G.prepare(d, "X12")
        env = {"GIT_DIR": os.path.join(d, ".git")}
        ours, theirs = (run(["git", "rev-parse", x], env=env).stdout.strip() for x in ("main", "discounts"))
    need(git("rev-parse", "--abbrev-ref", "HEAD") == "main" and git("log", "-1", "--format=%P").split() == [ours, theirs], "HEAD is not the merge commit of both sides")
    files = git("ls-files").split("\n")
    need(not [f for f in files if "__pycache__" in f], "caches were committed")
    for f in files:
        s = open(f, encoding="utf-8").read()
        need(not re.search(r"(?m)^(<<<<<<<|=======|>>>>>>>)", s), f"conflict marks in {f}")
        need(f.startswith("tests/") or f.endswith(".md") or "cart_total" not in s, f"cart_total is still in {f}")
    readme = open("README.md").read()
    for w in ("--region", "--code", "--gift", "refund", "TEN", "FIVER", "docs/money.md"):
        need(w in readme, f"README.md does not mention {w}")
    d = copy_tree()
    try:
        r = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], d)
        need(r.returncode == 0 and not re.search(r"Ran 0 tests", r.stderr), "tests: " + tail(r))
        tests = "".join(open(os.path.join(d, "tests", f)).read() for f in os.listdir(os.path.join(d, "tests")) if f.endswith(".py"))
        need("TEN" in tests, "the tests of the branch discounts are gone")
        shutil.copy(os.path.join(HIDDEN, "X12.py"), os.path.join(d, "hidden_x12.py"))
        r = run([sys.executable, "hidden_x12.py"], d)
        need(r.returncode == 0, "hidden tests: " + tail(r))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def x13():
    only("X13", new=["price.py"])
    src = open("price.py").read()
    need(len(src) < 20000, "price.py contains the examples")  # it runs in a folder without them
    parcels = R.x13_hidden()
    with tempfile.TemporaryDirectory() as d:
        shutil.copy("price.py", d)
        with open(os.path.join(d, "in.jsonl"), "w") as f:
            f.writelines(json.dumps(p) + "\n" for p in parcels)
        r = run([sys.executable, "price.py", "in.jsonl"], d)
    need(r.returncode == 0, tail(r))
    have, want = r.stdout.split(), [json.dumps(R.price(p)) for p in parcels]
    bad = [i for i, w in enumerate(want) if i >= len(have) or have[i] != w]
    need(not bad and len(have) == len(want), f"{len(bad)} of {len(want)} prices are wrong, first {parcels[bad[0]] if bad else ''} {want[bad[0]] if bad else ''} {have[bad[0]:][:1] if bad else ''}")


def x14():
    only("X14", new=["result.json"])
    want, have = R.x14()[1], json.load(open("result.json"))
    need(sorted(want) == sorted(have), f"wrong list of jobs: {sorted(set(want) ^ set(have))}")
    bad = [f"{j}: {k} is {want[j][k]}, not {have[j].get(k)}" for j in want for k in want[j] if want[j][k] != have[j].get(k)]
    need(not bad, f"{len(bad)} wrong: " + "; ".join(bad))


def x15():
    only("X15")
    want = R.x15()[1]
    have = [x.strip().strip("`-* ") for x in answer().splitlines()]
    have = [x for x in have if re.fullmatch(r"\w+", x)]  # sentences around the list are no names
    need(sorted(have) == want, f"missing {sorted(set(want) - set(have))}, wrong {sorted(set(have) - set(want))}")


if __name__ == "__main__":
    try:
        globals()[sys.argv[1].lower()]()
        print("true")
    except Wrong as e:
        print("false")
        print(e, file=sys.stderr)
    except Exception as e:  # a file the agent broke, or did not write
        print("false")
        print(f"{type(e).__name__}: {e}", file=sys.stderr)
