import os, sys, threading


class Syn(Exception): pass
class Err(Exception):
    def __init__(s, line, text): s.line, s.text = line, text
class Brk(Exception): pass
class Cont(Exception): pass
class Ret(Exception):
    def __init__(s, v): s.v = v


KW = set("let fn if else while for in break continue return defer try catch and or not nil true false".split())
OPS = ["|>", "=>", "==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "%="] + list("+-*/%<>=()[]{},;:")
ESC = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "{": "{"}
isname = lambda c: c.isalpha() or c == "_"


def lex(s, i=0, line=1, nested=False):
    """Tokens (kind, value, line). nested: stop at the } that closes a string hole; returns (tokens, position, line)."""
    out, depth = [], 0
    while True:
        while i < len(s) and s[i] in " \t\r\n":
            line += s[i] == "\n"; i += 1
        if i >= len(s):
            out.append(("eof", None, line)); return out, i, line
        c = s[i]
        if c == "#":
            while i < len(s) and s[i] != "\n": i += 1
            continue
        if isname(c):
            j = i
            while j < len(s) and (isname(s[j]) or s[j] in "0123456789"): j += 1
            w = s[i:j]; out.append((w if w in KW else "name", w, line)); i = j; continue
        if c in "0123456789":
            j = i
            while j < len(s) and (s[j] in "0123456789" or (s[j] == "_" and j + 1 < len(s) and s[j + 1] in "0123456789" and s[j - 1] != "_")): j += 1
            out.append(("int", int(s[i:j].replace("_", "")), line)); i = j; continue
        if c == '"':
            start, parts, buf = line, [], ""
            i += 1
            while True:
                if i >= len(s): raise_later(out, start); return out, i, line
                c = s[i]
                if c == '"': i += 1; break
                if c == "\\":
                    if i + 1 >= len(s): raise_later(out, start); return out, i, line
                    if s[i + 1] not in ESC: raise_later(out, line); return out, len(s), line
                    buf += ESC[s[i + 1]]; i += 2; continue
                if c == "{":
                    toks, i, line = lex(s, i + 1, line, True)
                    if toks[-1][0] == "eof":
                        # the hole never ends, so neither does the string
                        bad = next((t for t in toks if t[0] == "bad"), None)
                        raise_later(out, start if not bad else bad[2], toks if bad else None); return out, i, line
                    if toks[-1][0] == "bad": out.append(("str", [("hole", toks)], start)); return out, len(s), line
                    parts += [buf, toks]; buf = ""; continue
                line += c == "\n"; buf += c; i += 1
            out.append(("str", parts + [buf], start)); continue
        op = next((o for o in OPS if s.startswith(o, i)), None)
        if op is None: raise_later(out, line); return out, len(s), line
        if nested and op == "{": depth += 1
        if nested and op == "}":
            if depth == 0: out.append(("end", None, line)); return out, i + 1, line
            depth -= 1
        out.append((op, op, line)); i += len(op)


def raise_later(out, line, toks=None): out.append(("bad", None, line))


class Parser:
    def __init__(s, toks): s.t, s.p, s.loop = toks, 0, 0
    @property
    def k(s): return s.t[s.p][0]
    @property
    def line(s): return s.t[s.p][2]
    def bad(s): raise Syn(s.line)
    def eat(s, k):
        if s.k != k: s.bad()
        t = s.t[s.p]; s.p += 1; return t
    def has(s, k):
        if s.k == k: s.p += 1; return True
        return False
    def program(s):
        out = []
        while s.k != "eof": out.append(s.stmt())
        return out
    def block(s):
        s.eat("{"); out = []
        while s.k != "}": out.append(s.stmt())
        s.eat("}"); return out
    def body(s):
        old, s.loop = s.loop, 0
        b = s.block(); s.loop = old; return b
    def stmt(s):
        k, line = s.k, s.line
        if k == "let":
            s.p += 1; n = s.eat("name")[1]; s.eat("="); e = s.expr(); s.eat(";"); return ("let", n, e)
        if k == "fn" and s.t[s.p + 1][0] == "name":
            s.p += 1; n = s.eat("name")[1]; ps = s.params(); return ("let", n, ("fn", n, ps, s.body()), True)
        if k == "if":
            s.p += 1; c = s.expr(); a = s.block(); b = []
            if s.has("else"): b = [s.stmt()] if s.k == "if" else s.block()
            return ("if", c, a, b)
        if k == "while":
            s.p += 1; c = s.expr(); s.loop += 1; b = s.block(); s.loop -= 1; return ("while", c, b)
        if k == "for":
            s.p += 1; n = s.eat("name")[1]; s.eat("in"); e = s.expr(); s.loop += 1; b = s.block(); s.loop -= 1; return ("for", n, e, b, line)
        if k in ("break", "continue"):
            if not s.loop: s.bad()
            s.p += 1; s.eat(";"); return (k,)
        if k == "return":
            s.p += 1; e = ("lit", None) if s.k == ";" else s.expr(); s.eat(";"); return ("return", e)
        if k == "defer": s.p += 1; return ("defer", s.body())
        if k == "try":
            s.p += 1; a = s.block(); s.eat("catch"); n = s.eat("name")[1]; return ("try", a, n, s.block())
        if k == "{": return ("block", s.block())
        e = s.expr(); k, line = s.k, s.line
        if k == "=":
            if e[0] == "var": s.p += 1; v = s.expr(); s.eat(";"); return ("set", e[1], v, e[2])
            if e[0] == "idx": s.p += 1; v = s.expr(); s.eat(";"); return ("seti", e[1], e[2], v, line)
            s.bad()
        if k in ("+=", "-=", "*=", "/=", "%="):
            if e[0] != "var": s.bad()
            s.p += 1; v = s.expr(); s.eat(";"); return ("set", e[1], ("bin", k[0], ("var", e[1], line), v, line), line)
        s.eat(";"); return ("expr", e)
    def params(s):
        s.eat("("); out, seen = [], False
        while s.k != ")":
            n = s.eat("name")[1]; d = None
            if s.has("="): d = s.expr(); seen = True
            elif seen: s.bad()
            out.append((n, d))
            if s.k != ")": s.eat(",")
        s.eat(")"); return out
    def expr(s):
        a = s.orr()
        while s.k == "|>":
            line = s.line; s.p += 1; f = s.orr()
            a = ("call", f[1], [a] + f[2], line, True) if f[0] == "call" and not f[-1] == "paren" else ("call", f, [a], line, True)
        return a
    def orr(s):
        a = s.andd()
        while s.has("or"): a = ("or", a, s.andd())
        return a
    def andd(s):
        a = s.nott()
        while s.has("and"): a = ("and", a, s.nott())
        return a
    def nott(s): return ("not", s.nott()) if s.has("not") else s.cmp()
    def cmp(s):
        a = s.add(); C = ("==", "!=", "<", "<=", ">", ">=")
        if s.k in C:
            t = s.eat(s.k); a = ("bin", t[0], a, s.add(), t[2])
            if s.k in C: s.bad()
        return a
    def add(s):
        a = s.mul()
        while s.k in ("+", "-"): t = s.eat(s.k); a = ("bin", t[0], a, s.mul(), t[2])
        return a
    def mul(s):
        a = s.un()
        while s.k in ("*", "/", "%"): t = s.eat(s.k); a = ("bin", t[0], a, s.un(), t[2])
        return a
    def un(s):
        if s.k == "-": l = s.line; s.p += 1; return ("neg", s.un(), l)
        return s.post()
    def post(s):
        a = s.prim()
        while True:
            l = s.line
            if s.has("("):
                args = s.items(")"); a = ("call", a, args, l, False)
            elif s.has("["):
                i = None if s.k == ":" else s.expr()
                if s.has(":"):
                    j = None if s.k == "]" else s.expr(); s.eat("]"); a = ("slice", a, i, j, l)
                else: s.eat("]"); a = ("idx", a, i, l)
            else: return a
    def items(s, end):
        out = []
        while s.k != end:
            out.append(s.expr())
            if s.k != end: s.eat(",")
        s.eat(end); return out
    def prim(s):
        k, v, l = s.t[s.p]
        if k == "int": s.p += 1; return ("lit", v)
        if k in ("nil", "true", "false"): s.p += 1; return ("lit", {"nil": None, "true": True, "false": False}[k])
        if k == "name": s.p += 1; return ("var", v, l)
        if k == "str":
            out = []
            for part in v:
                if isinstance(part, str): out.append(("lit", part)); continue
                q = Parser(part[1] if isinstance(part, tuple) else part); e = q.expr()
                if q.k != "end": q.bad()
                out.append(e)
            s.p += 1; return ("text", out)
        if k == "[": s.p += 1; return ("list", s.items("]"))
        if k == "(":
            s.p += 1; e = s.expr(); s.eat(")"); return ("paren", e)
        if k == "fn":
            s.p += 1; ps = s.params()
            if s.has("=>"):
                old, s.loop = s.loop, 0; e = s.expr(); s.loop = old; return ("fn", None, ps, [("return", e)])
            return ("fn", None, ps, s.body())
        s.bad()


class Env:
    __slots__ = ("v", "up")
    def __init__(s, up): s.v, s.up = {}, up
class Fn:
    def __init__(s, name, params, body, env): s.name, s.params, s.body, s.env = name, params, body, env
class Bi:
    def __init__(s, name, lo, hi, f): s.name, s.lo, s.hi, s.f = name, lo, hi, f


def typ(v):
    if v is None: return "nil"
    return {bool: "bool", int: "int", str: "string", list: "list"}.get(type(v), "function")
def quote(t):
    for a, b in (("\\", "\\\\"), ("\n", "\\n"), ("\t", "\\t"), ('"', '\\"'), ("{", "\\{")): t = t.replace(a, b)
    return f'"{t}"'
def text(v, inside=False, seen=()):
    if v is None: return "nil"
    if v is True: return "true"
    if v is False: return "false"
    if isinstance(v, int): return str(v)
    if isinstance(v, str): return quote(v) if inside else v
    if isinstance(v, list):
        if any(v is x for x in seen): return "[...]"
        return "[" + ", ".join(text(x, True, seen + (v,)) for x in v) + "]"
    return f"<fn {v.name}>" if v.name else "<fn>"
def eq(a, b):
    if typ(a) != typ(b): return False
    if isinstance(a, list): return a is b or (len(a) == len(b) and all(eq(x, y) for x, y in zip(a, b)))
    return a is b if typ(a) == "function" else a == b
truth = lambda v: not (v is None or v is False or (type(v) in (int, str, list) and not v))
isint = lambda v: type(v) is int
WORD = {"+": "add", "-": "subtract", "*": "multiply", "/": "divide", "%": "divide"}


class Run:
    def __init__(s): s.out, s.depth = [], 0
    def bi(s):
        def bad(n): raise Err(None, f"bad argument for {n}")
        def ln(x): return len(x) if type(x) in (str, list) else bad("len")
        def push(l, x):
            if type(l) is not list: bad("push")
            l.append(x); return l
        def pop(l):
            if type(l) is not list: bad("pop")
            if not l: raise Err(None, "index out of range")
            return l.pop()
        def toint(t):
            if type(t) is not str: bad("int")
            d = t[1:] if t.startswith("-") else t
            if not d or any(c not in "0123456789" for c in d): raise Err(None, f"cannot convert {quote(t)} to int")
            return int(t)
        def fail(x): raise Err(None, text(x))
        r = {"print": (0, None, lambda *a: s.out.append(" ".join(map(text, a)) + "\n")), "len": (1, 1, ln), "str": (1, 1, text), "push": (2, 2, push),
             "pop": (1, 1, pop), "int": (1, 1, toint), "type": (1, 1, typ), "fail": (1, 1, fail)}
        return {k: Bi(k, *v) for k, v in r.items()}
    def find(s, env, n, line):
        while env:
            if n in env.v: return env.v
            env = env.up
        raise Err(line, f"undefined {n}")
    def binop(s, op, a, b, l):
        if op == "==": return eq(a, b)
        if op == "!=": return not eq(a, b)
        ii = isint(a) and isint(b)
        if op in ("<", "<=", ">", ">="):
            if not (ii or (type(a) is str and type(b) is str)): raise Err(l, f"cannot compare {typ(a)} and {typ(b)}")
            return {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b}[op]
        if op == "+" and (ii or (type(a) is type(b) and type(a) in (str, list))): return a + b
        if op == "-" and ii: return a - b
        if op == "*" and (ii or (isint(a) and type(b) in (str, list)) or (isint(b) and type(a) in (str, list))): return a * b
        if op in "/%" and ii:
            if b == 0: raise Err(l, "division by zero")
            q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
            return q if op == "/" else a - q * b
        raise Err(l, f"cannot {WORD[op]} {typ(a)} and {typ(b)}")
    def ev(s, e, env):
        k = e[0]
        if k == "lit": return e[1]
        if k == "var": return s.find(env, e[1], e[2])[e[1]]
        if k == "paren": return s.ev(e[1], env)
        if k == "bin": a = s.ev(e[2], env); return s.binop(e[1], a, s.ev(e[3], env), e[4])
        if k == "call":
            if e[4]: first = [s.ev(e[2][0], env)]; f = s.ev(e[1], env); args = first + [s.ev(a, env) for a in e[2][1:]]
            else: f = s.ev(e[1], env); args = [s.ev(a, env) for a in e[2]]
            return s.call(f, args, e[3])
        if k == "or": a = s.ev(e[1], env); return a if truth(a) else s.ev(e[2], env)
        if k == "and": a = s.ev(e[1], env); return s.ev(e[2], env) if truth(a) else a
        if k == "not": return not truth(s.ev(e[1], env))
        if k == "text": return "".join([text(s.ev(p, env)) for p in e[1]])
        if k == "list": return [s.ev(x, env) for x in e[1]]
        if k == "fn": return Fn(e[1], e[2], e[3], env)
        if k == "neg":
            a = s.ev(e[1], env)
            if not isint(a): raise Err(e[2], f"cannot negate {typ(a)}")
            return -a
        if k == "idx": a = s.ev(e[1], env); i = s.ev(e[2], env); return a[s.index(a, i, e[3])]
        if k == "slice":
            a = s.ev(e[1], env); ends = [None if x is None else (s.ev(x, env),) for x in e[2:4]]
            if type(a) not in (str, list): raise Err(e[4], f"cannot index {typ(a)}")
            for x in ends:
                if x and not isint(x[0]): raise Err(e[4], "index must be int")
            i, j = [x and x[0] for x in ends]
            return a[i:j]
    def index(s, a, i, l):
        if type(a) not in (str, list): raise Err(l, f"cannot index {typ(a)}")
        if not isint(i): raise Err(l, "index must be int")
        if not -len(a) <= i < len(a): raise Err(l, "index out of range")
        return i
    def call(s, f, args, l):
        if isinstance(f, Bi):
            if len(args) < f.lo or (f.hi is not None and len(args) > f.hi): raise Err(l, f"{f.name} expects {f.lo} arguments, got {len(args)}")
            try: return f.f(*args)
            except Err as x:
                if x.line is None: x.line = l
                raise
        if not isinstance(f, Fn): raise Err(l, f"cannot call {typ(f)}")
        hi = len(f.params); lo = sum(d is None for _, d in f.params)
        if not lo <= len(args) <= hi:
            raise Err(l, f"{f.name or 'fn'} expects {lo if lo == hi else f'{lo} to {hi}'} arguments, got {len(args)}")
        if s.depth >= 20000: raise Err(l, "too much recursion")
        s.depth += 1
        try:
            env = Env(f.env)
            for i, (n, d) in enumerate(f.params): env.v[n] = args[i] if i < len(args) else s.ev(d, env)
            return s.frame(f.body, Env(env))
        finally: s.depth -= 1
    def frame(s, body, env):
        defers, val, err = [], None, None
        try: s.run(body, env, defers)
        except Ret as r: val = r.v
        except Err as x: err = x
        while defers:
            b, e = defers.pop()
            try: s.frame(b, Env(e))
            except Err as x: err = x
        if err: raise err
        return val
    def run(s, body, env, D):
        # Each declaration opens a new scope, so a function keeps exactly the names it was made with.
        for st in body:
            if st[0] == "let":
                new = Env(env); new.v[st[1]] = s.ev(st[2], new if len(st) == 4 else env); env = new
            else: s.st(st, env, D)
    def st(s, t, env, D):
        k = t[0]
        if k == "expr": s.ev(t[1], env)
        elif k == "set": v = s.ev(t[2], env); s.find(env, t[1], t[3])[t[1]] = v
        elif k == "seti":
            a, i, v = s.ev(t[1], env), s.ev(t[2], env), s.ev(t[3], env)
            if type(a) is not list: raise Err(t[4], f"cannot index {typ(a)}")
            a[s.index(a, i, t[4])] = v
        elif k == "if": s.run(t[2] if truth(s.ev(t[1], env)) else t[3], Env(env), D)
        elif k == "while":
            while truth(s.ev(t[1], env)):
                try: s.run(t[2], Env(env), D)
                except Brk: break
                except Cont: pass
        elif k == "for":
            a, i = s.ev(t[2], env), 0
            if type(a) not in (str, list): raise Err(t[4], f"cannot index {typ(a)}")
            while i < len(a):
                e = Env(env); e.v[t[1]] = a[i]; i += 1
                try: s.run(t[3], Env(e), D)
                except Brk: break
                except Cont: pass
        elif k == "break": raise Brk
        elif k == "continue": raise Cont
        elif k == "return": raise Ret(s.ev(t[1], env))
        elif k == "defer": D.append((t[1], env))
        elif k == "try":
            try: s.run(t[1], Env(env), D)
            except Err as x: e = Env(env); e.v[t[2]] = x.text; s.run(t[3], Env(e), D)
        elif k == "block": s.run(t[1], Env(env), D)


def main():
    src = open(sys.argv[1], encoding="utf-8", newline="").read()
    toks, _, _ = lex(src)
    if toks[-1][0] != "eof": toks.append(("eof", None, toks[-1][2]))
    try: prog = Parser(toks).program()
    except Syn as x: print(f"line {x}: syntax error"); return 2
    r = Run(); rc = 0; g = Env(None); g.v.update(r.bi())
    try: r.frame(prog, Env(g))
    except Err as x: r.out.append(f"line {x.line}: {x.text}\n"); rc = 1
    sys.stdout.reconfigure(encoding="utf-8", newline=""); sys.stdout.write("".join(r.out)); sys.stdout.flush()
    return rc


if __name__ == "__main__":
    sys.setrecursionlimit(10**6); threading.stack_size(1 << 29)
    sys.set_int_max_str_digits(0)
    box = []
    t = threading.Thread(target=lambda: box.append(main())); t.start(); t.join()
    sys.stdout.flush(); os._exit(box[0] if box else 9)
