"""Gauss (gauss-harness): the zero-dependency coding agent, stock config, run with --bare so no workspace
context file coaches it. Same pi-json event stream as Pi, so usage is parsed the same way."""
import os
import subprocess

from .. import config as C
from ..config import PBError
from . import pi as _pi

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
    argv = [ex["gauss_bin"]] + list(mcfg["gauss"]) + ["--mode", "json", "--no-session", "--bare", "-p", prompt]
    return argv, {}


parse = _pi.parse


def after_run(lane):
    pass
