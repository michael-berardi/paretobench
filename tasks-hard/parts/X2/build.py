#!/usr/bin/env python3
"""Release build. Needs about two and a half minutes and prints nothing until it is done.

    python3 build.py            build dist/release.json from src/ and VERSION
    python3 build.py --unlock   remove the lock of a build that was killed

Only one build runs at a time. A build that is killed leaves build.lock behind and nothing in dist/."""
import hashlib
import json
import os
import sys
import time

STEPS, STEP_SECONDS = 15, 10


def main():
    if sys.argv[1:] == ["--unlock"]:
        os.path.exists("build.lock") and os.remove("build.lock")
        return 0
    version = open("VERSION").read().strip()
    if len(version.split(".")) != 3 or not all(p.isdigit() for p in version.split(".")):
        print(f"build: VERSION must be three numbers like 1.2.3, not {version!r}", file=sys.stderr)
        return 2
    try:
        os.close(os.open("build.lock", os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        print("build: another build is running (build.lock)", file=sys.stderr)
        return 3
    started, h = time.time(), hashlib.sha256()
    files = sorted(os.listdir("src"))
    for step in range(STEPS):
        time.sleep(STEP_SECONDS)
        for name in files[step::STEPS]:
            h.update(name.encode() + open(os.path.join("src", name), "rb").read())
    finished = time.time()
    digest = h.hexdigest()
    seal = hashlib.sha256(f"{version}|{digest}|{started:.3f}|{finished:.3f}|r7".encode()).hexdigest()[:20]
    os.makedirs("dist", exist_ok=True)
    with open("dist/release.json", "w") as f:
        json.dump({"version": version, "digest": digest, "started": round(started, 3), "finished": round(finished, 3), "seal": seal}, f)
    os.remove("build.lock")
    print(f"built {version} seal {seal}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
