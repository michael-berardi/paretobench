"""Gauss 2.x (native): stock config, one JSON result per prompt (--json), nothing saved (--no-session)."""
import json
import os
import subprocess

from .. import config as C
from ..config import PBError
from . import RunFail, empty_usage

name = "gauss"
family = "gauss"


def needs_key(mcfg):
    """Only API-key routes (--api-key-env in the model args) need the runner to supply the model's key."""
    return "--api-key-env" in (mcfg.get("gauss") or [])


def validate(mcfg, ex):
    if not ex.get("gauss_bin") or not os.path.isfile(ex["gauss_bin"]):
        raise PBError("gauss-bin-missing", f"{ex.get('gauss_bin') or '(not found)'} (set PB_GAUSS_BIN or put gauss on PATH)")
    if not isinstance(mcfg.get("gauss"), list):
        raise PBError("harness-unavailable-for-model", "model has no 'gauss' list of model args")


def version(ex):
    return subprocess.run([ex["gauss_bin"], "--version"], env=C.child_env(), capture_output=True,
                          text=True, timeout=60).stdout.strip()


def setup_lane(ex, mcfg, work, slot, lane_name):
    return {}


def build_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    argv = [ex["gauss_bin"]] + list(mcfg["gauss"]) + ["--json", "--no-session", "-p", prompt]
    return argv, {}


def parse(rc, out, err, scrub):
    j = None
    for line in reversed((out or "").strip().splitlines()):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if isinstance(j, dict) and "usage" in j:
            break
        j = None
    if rc != 0 or j is None or j.get("stopReason") == "error":
        raise RunFail(f"gauss exit {rc}: {scrub(err or '')[-200:]}", out, err)
    x = j["usage"]
    u = empty_usage()
    u.update(i=x.get("input", 0), cr=x.get("cacheRead", 0), cw=x.get("cacheWrite", 0), o=x.get("output", 0),
             reasoning=None, turns=j.get("turns"), tools=None)
    return u, j.get("text", "")


def after_run(lane):
    pass
