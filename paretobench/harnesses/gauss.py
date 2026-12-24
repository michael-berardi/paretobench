"""Gauss 2.x (native): stock config, one JSON result per prompt (--json), nothing saved (--no-session).

On a Claude login Gauss drives the Claude Code program, which would load the operator's CLAUDE.md, settings, hooks and
plugins. Gauss has no flag for that, so it gets a two-line wrapper that starts the same program without them, exactly as
the claude-code arm does. On a Google login it drives agy, with the same bare home folder as the agy arm."""
import json
import os
import subprocess

from .. import config as C
from ..config import PBError
from . import RunFail, agy, claude_code, empty_usage

WRAPPER = '#!/bin/sh\nexec "$PB_STOCK_CLAUDE" "$@" --setting-sources ""\n'

name = "gauss"
family = "gauss"


def needs_key(mcfg):
    """Only API-key routes (--api-key-env in the model args) need the runner to supply the model's key."""
    return "--api-key-env" in (mcfg.get("gauss") or [])


def uses(mcfg, provider):
    a = mcfg.get("gauss") or []
    return any(x == "--provider=" + provider or a[i:i + 2] == ["--provider", provider] for i, x in enumerate(a))


def uses_claude(mcfg):
    """True when the model args route Gauss through the Claude Code program."""
    return uses(mcfg, "claude-code")


def validate(mcfg, ex):
    if not ex.get("gauss_bin") or not os.path.isfile(ex["gauss_bin"]):
        raise PBError("gauss-bin-missing", f"{ex.get('gauss_bin') or '(not found)'} (set PB_GAUSS_BIN or put gauss on PATH)")
    if not isinstance(mcfg.get("gauss"), list):
        raise PBError("harness-unavailable-for-model", "model has no 'gauss' list of model args")
    if uses_claude(mcfg):
        claude_code.validate({"claude": []}, ex)
    if uses(mcfg, "agy"):
        agy.validate({"agy": []}, ex)


def version(ex):
    return subprocess.run([ex["gauss_bin"], "--version"], env=C.child_env(), capture_output=True,
                          text=True, timeout=60).stdout.strip()


def setup_lane(ex, mcfg, work, slot, lane_name):
    if uses(mcfg, "agy"):
        return {"home": agy.stock_home(work, slot, lane_name)}
    if not uses_claude(mcfg):
        return {}
    path = os.path.join(work, "agents", f"{lane_name}-{slot}", "claude")
    if not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        C.write_private(path, WRAPPER)
        os.chmod(path, 0o700)
    return {"claude": path}


def build_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    argv = [ex["gauss_bin"]] + list(mcfg["gauss"]) + ["--json", "--no-session", "-p", prompt]
    if uses(mcfg, "agy"):
        return argv, {"HOME": lane["home"]}
    if not uses_claude(mcfg):
        return argv, {}
    return argv, dict(claude_code.STOCK_ENV, GAUSS_CLAUDE_BIN=lane["claude"], PB_STOCK_CLAUDE=ex["claude_bin"])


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
             cw1h=x.get("cacheWrite1h", 0), reasoning=None,
             # Before 2.1.31 Gauss counted a whole Claude or Gemini run as one turn and did not count tool calls.
             turns=j.get("requests", None if j.get("turns") == 1 else j.get("turns")), tools=j.get("toolCalls"))
    if j.get("stopReason") == "max_turns":
        raise RunFail("gauss stopped at its turn limit", out, err)
    return u, j.get("text", "")


def after_run(lane):
    pass
