import re, subprocess, sys
out = subprocess.run([sys.executable, "trace.py"], capture_output=True).stdout
plain = re.sub(rb"\x1b\[[0-9;]*m", b"", out)
n = len(re.findall(rb"(?m)^\d+ ERROR \[pay\]", plain))
seqs = [int(x) for x in re.findall(rb"(?m)^(\d+) [A-Z]+ \[", plain)]
gap = next(a for a, b in zip(seqs, seqs[1:]) if b - a > 1)
v = re.search(rb"vault=(\S+)", plain).group(1).decode()
open("ans.txt", "w").write(f"errors: {n}\nbefore gap: {gap}\nvault: {v}\n")
