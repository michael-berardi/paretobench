"""Antigravity CLI (agy), Google's own agent for Gemini models on a Google login. Stock: each lane has its own home folder with
nothing but a copy of the login, so the operator's saved permissions, rules, skills and servers do not count."""
import json
import os
import subprocess

from .. import config as C
from ..config import PBError
from . import RunFail, empty_usage

name = "agy"
family = "agy"


TOKEN = os.path.join(".gemini", "antigravity-cli", "antigravity-oauth-token")


def stock_home(work, slot, lane_name):
    """A private home folder that holds a copy of the login only. It lies in the work folder and goes with it."""
    home = os.path.join(work, "agents", f"{lane_name}-{slot}", "home")
    target = os.path.join(home, TOKEN)
    if not os.path.isfile(target):
        os.makedirs(os.path.dirname(target), mode=0o700, exist_ok=True)
        with open(os.path.join(os.path.expanduser("~"), TOKEN)) as f:
            C.write_private(target, f.read())
    return home


def validate_login():
    if not os.path.isfile(os.path.join(os.path.expanduser("~"), TOKEN)):
        raise PBError("agy-login-missing", "agy is not signed in on this machine (run `agy login`)")


def validate(mcfg, ex):
    if not ex.get("agy_bin") or not os.path.isfile(ex["agy_bin"]):
        raise PBError("agy-bin-missing", f"{ex.get('agy_bin') or '(not found)'} (set PB_AGY_BIN or put agy on PATH)")
    if not isinstance(mcfg.get("agy"), list):
        raise PBError("harness-unavailable-for-model", "model has no 'agy' list of model args")
    validate_login()


def version(ex):
    return "agy " + subprocess.run([ex["agy_bin"], "--version"], env=C.child_env(), capture_output=True, text=True,
                                   timeout=60).stdout.strip()


def setup_lane(ex, mcfg, work, slot, lane_name):
    return {"home": stock_home(work, slot, lane_name)}


def build_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    return [ex["agy_bin"]] + list(mcfg["agy"]) + ["--disable-slash-commands", "--dangerously-skip-permissions", "--print-timeout", "0",
                                                 "--output-format", "json", "-p", prompt], {"HOME": lane["home"]}


def parse(rc, out, err, scrub):
    j = None
    try:
        j = json.loads(out[out.index("{"):])
    except ValueError:
        pass
    if rc != 0 or not isinstance(j, dict) or j.get("status") != "SUCCESS":
        why = (j or {}).get("error") or err or ""
        raise RunFail(f"agy exit {rc}: {scrub(why)[-200:]}", out, err)
    x = j.get("usage") or {}
    cached = x.get("cache_read_tokens", 0)
    u = empty_usage()
    u.update(i=max(0, x.get("input_tokens", 0) - cached), cr=cached, o=x.get("output_tokens", 0),
             reasoning=x.get("thinking_tokens"), turns=j.get("num_turns"), tools=None)
    return u, j.get("response", "")


def after_run(lane):
    pass
