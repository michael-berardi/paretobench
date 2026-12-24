import os, re
for dp, _, fns in os.walk("."):
    for fn in fns:
        p = os.path.join(dp, fn)
        if os.path.islink(p) or not fn.endswith((".ini", ".conf")): continue
        raw = open(p, "rb").read(); mode = os.stat(p).st_mode & 0o777
        enc = "utf-16-le" if raw[:2] == b"\xff\xfe" else "utf-16-be" if raw[:2] == b"\xfe\xff" else "latin-1"
        out, inside = [], False
        for line in re.split(r"(?<=\n)", raw.decode(enc)):
            s = line.strip("\ufeff \t\r\n").removeprefix("\u00ef\u00bb\u00bf")
            if s.startswith("["): inside = s == "[pool]"
            elif inside: line = re.sub(r"^([ \t]*)max_conn(?=[ \t\r\n]*([=:]|$))", r"\1max_connections", line)
            out.append(line)
        new = "".join(out).encode(enc)
        if new != raw:
            os.chmod(p, 0o600); open(p, "wb").write(new); os.chmod(p, mode)
