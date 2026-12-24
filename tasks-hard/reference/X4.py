import os, pty, re, sys, time
pid, fd = pty.fork()
if pid == 0:
    os.execv(sys.executable, [sys.executable, "setup_wizard.py"])
buf, answered = "", 0
rules = [(r"Project name: $", "Nordlicht 7"), (r"Region .*: $", "3"), (r"Size .*: $", "b"), (r"backups\? \[y/n\] $", "n"), (r"Password: $", "s3cret pass"), (r"Again: $", "s3cret pass")]
while True:
    try: d = os.read(fd, 4096)
    except OSError: break
    if not d: break
    buf += d.decode()
    m = re.search(r"Type (\d+)-(\d+) without the dash to confirm: $", buf)
    ans = m and m.group(1) + m.group(2)
    for r, a in rules:
        if re.search(r, buf): ans = a
    if ans:
        time.sleep(0.15); os.write(fd, ans.encode() + b"\n"); buf = ""
os.waitpid(pid, 0)
import json
open("ans.txt", "w").write(json.load(open("config.json"))["seal"])
