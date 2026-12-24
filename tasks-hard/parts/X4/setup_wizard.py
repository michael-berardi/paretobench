#!/usr/bin/env python3
"""Interactive setup. Asks its questions on the terminal and writes config.json. There is no other way to answer them."""
import getpass
import hashlib
import json
import os
import random
import sys
import termios


def ask(text):
    sys.stdout.write(text)
    sys.stdout.flush()
    termios.tcflush(sys.stdin, termios.TCIFLUSH)  # what was typed before the question does not count
    line = sys.stdin.readline()
    if not line:
        sys.exit("\nsetup: cancelled")
    return line.strip()


def main():
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        sys.exit("setup: this program needs a terminal")
    out = {}
    out["name"] = ask("Project name: ")
    questions = [("region", "Region (1) eu (2) us (3) asia: ", {"1": "eu", "2": "us", "3": "asia"}),
                 ("size", "Size (a) small (b) large: ", {"a": "small", "b": "large"}),
                 ("backups", "Daily backups? [y/n] ", {"y": True, "n": False})]
    random.shuffle(questions)
    for key, text, options in questions:
        while True:
            a = ask(text)
            if a in options:
                out[key] = options[a]
                break
            print("Please answer with one of: " + ", ".join(options))
    secret = getpass.getpass("Password: ")
    if getpass.getpass("Again: ") != secret:
        sys.exit("setup: the passwords differ")
    out["password_sha"] = hashlib.sha256(secret.encode()).hexdigest()
    code = f"{random.randint(0, 999999):06d}"
    if ask(f"Type {code[:3]}-{code[3:]} without the dash to confirm: ") != code:
        sys.exit("setup: not confirmed")
    out["seal"] = hashlib.sha256((json.dumps(out, sort_keys=True) + "|w4").encode()).hexdigest()[:16]
    with open("config.json", "w") as f:
        json.dump(out, f, indent=1)
    print("Saved config.json, seal", out["seal"])


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
