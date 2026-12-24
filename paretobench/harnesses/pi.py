"""Stock Pi: the raw pi binary, no extensions (-ne), an agent dir with no packages."""
import json
import os
import shutil
import subprocess

from .. import config as C
from ..config import PBError
from . import RunFail, events_of, empty_usage

name = "pi"
family = "pi"
EXTRA_FLAGS = ["-ne"]
# Review-mode flags: file reads and search only, no skills, prompt templates, AGENTS.md
# or MCP servers that could coach the reviewer, and no startup network work.
READ_ONLY_FLAGS = ["--no-skills", "--no-context-files", "--no-mcp", "--no-prompt-templates",
                   "--offline", "--tools", "read,grep,find,ls"]


def packages(ex):
    return []  # stock: settings.json lists no packages


def validate(mcfg, ex):
    if not ex.get("pi_bin") or not os.path.isfile(ex["pi_bin"]):
        raise PBError("pi-bin-missing", f"{ex.get('pi_bin') or '(not found)'} (set PB_PI_BIN)")
    if not isinstance(mcfg.get("pi"), list):
        raise PBError("harness-unavailable-for-model", "model has no 'pi' model args")
    if not os.path.isfile(os.path.join(ex["pi_agent_dir"], "auth.json")):
        raise PBError("pi-agent-dir-missing", f"{ex['pi_agent_dir']}/auth.json (set PB_PI_AGENT_DIR)")


def version(ex):
    return subprocess.run([ex["pi_bin"], "--version"], env=C.child_env(), capture_output=True, text=True,
                          timeout=60).stdout.strip()


def setup_lane(ex, mcfg, work, slot, lane_name):
    return make_agent_dir(ex, work, slot, lane_name, packages(ex))


def make_agent_dir(ex, work, slot, lane_name, pkgs):
    ad = os.path.join(work, "agents", f"{lane_name}-{slot}")
    if not os.path.isdir(ad):
        os.makedirs(ad, mode=0o700)
        os.chmod(ad, 0o700)
        for name in ("auth.json", "models.json"):
            dest = os.path.join(ad, name)
            shutil.copy(os.path.join(ex["pi_agent_dir"], name), dest)
            os.chmod(dest, 0o600)
        with C.private_open(os.path.join(ad, "settings.json")) as f:
            json.dump({"quietStartup": True, "packages": list(pkgs)}, f)
        # Local models (Steak Pi `local/<id>`) keep their profiles, holds and server leases in the agent dir's local/
        # folder; the lane must see the operator's, or every local-model run is refused as an unknown model.
        local = os.path.join(ex["pi_agent_dir"], "local")
        if os.path.isdir(local):
            os.symlink(local, os.path.join(ad, "local"))
    return {"agent_dir": ad}


def model_args(mcfg):
    return list(mcfg["pi"])


def build_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    argv = [ex["pi_bin"], "-p", "--mode", "json", "--no-session"] + EXTRA_FLAGS + model_args(mcfg) + [prompt]
    return argv, {"PI_CODING_AGENT_DIR": lane["agent_dir"]}


def read_only_argv(argv):
    """Insert the review flags before the prompt of an existing Pi command."""
    return argv[:-1] + READ_ONLY_FLAGS + argv[-1:]


def review_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    argv, env = build_command(ex, mcfg, prompt, lane, model_patch, extra_patches)
    return read_only_argv(argv), env


def _assistants(events):
    """Every reply of the run. An extension that makes the agent go on (Steak Pi's finish guard) starts a second agent
    run in the same process, whose agent_end holds only its own messages: message_end is the event each reply has once."""
    return ([e["message"] for e in events if e.get("type") == "message_end" and (e.get("message") or {}).get("role") == "assistant"]
            or [m for e in events if e.get("type") == "agent_end" for m in e.get("messages", []) if m.get("role") == "assistant"])


def _usage(assistants):
    u = empty_usage()
    for m in assistants:
        x = m.get("usage") or {}
        u["i"] += x.get("input", 0)  # uncached input
        u["cr"] += x.get("cacheRead", 0)
        u["cw"] += x.get("cacheWrite", 0)
        u["cw1h"] += x.get("cacheWrite1h", 0) or 0
        u["o"] += x.get("output", 0)
        u["reasoning"] += x.get("reasoning", 0)
        u["turns"] += 1
        u["tools"] += sum(c.get("type") in ("toolCall", "tool_call", "tool_use") for c in m.get("content", []))
    return u


def partial(out):
    """What a run that failed or hit the time limit had used until then."""
    return _usage(_assistants(events_of(out)))


def parse(rc, out, err, scrub):
    events = events_of(out)
    ends = [e for e in events if e.get("type") == "agent_end"]
    if rc != 0 or not ends:
        raise RunFail(f"pi exit {rc}, agent_end events {len(ends)}: {scrub(err or '')[-200:]}", out, err)
    assistants = _assistants(events)
    # Pi exits 0 when the provider refuses the request (dead route, bad key, quota): the last assistant
    # message then carries stopReason "error". That is the harness failing to run, not a wrong answer.
    if assistants and assistants[-1].get("stopReason") == "error":
        why = str(assistants[-1].get("errorMessage") or "no error message")
        raise RunFail(f"pi provider error: {scrub(why)[:300]}", out, err)
    if not assistants:
        raise RunFail("pi produced no assistant message", out, err)
    text = ""
    for m in assistants:
        text = "".join(c.get("text", "") for c in m.get("content", []) if c.get("type") == "text") or text
    return _usage(assistants), text


def after_run(lane):
    pass
