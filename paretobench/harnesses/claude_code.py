"""Claude Code, stock config. Claude models only. The operator's own CLAUDE.md, settings, hooks and plugins stay out."""
import json
import os
import subprocess

from .. import config as C
from ..config import PBError
from . import RunFail, empty_usage

name = "claude-code"
family = "claude"
# `--setting-sources ""` drops user settings, hooks and plugins, but Claude Code still loads the operator's CLAUDE.md
# files. This documented switch keeps them out, so a run measures the harness and not one person's instructions.
STOCK_ENV = {"CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}


def validate(mcfg, ex):
    if not ex.get("claude_bin") or not os.path.isfile(ex["claude_bin"]):
        raise PBError("claude-bin-missing", f"{ex.get('claude_bin') or '(not found)'} (set PB_CLAUDE_BIN or put claude on PATH)")
    if not isinstance(mcfg.get("claude"), list):
        raise PBError("harness-unavailable-for-model", "model has no 'claude' model args")


def version(ex):
    return subprocess.run([ex["claude_bin"], "--version"], env=C.child_env(), capture_output=True,
                          text=True, timeout=60).stdout.strip()


def setup_lane(ex, mcfg, work, slot, lane_name):
    return {}


def build_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    argv = [ex["claude_bin"], "-p"] + list(mcfg["claude"]) + [
        "--no-session-persistence", "--setting-sources", "", "--disable-slash-commands",
        "--strict-mcp-config", "--no-chrome", "--permission-mode", "acceptEdits",
        "--allowedTools", "Bash,Read,Edit,Write,Glob,Grep", "--output-format", "stream-json", "--verbose", prompt]
    return argv, dict(STOCK_ENV)


def review_command(ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
    """Same binary and model args; only the read tools exist (--tools), so no edit or shell is possible."""
    argv = [ex["claude_bin"], "-p"] + list(mcfg["claude"]) + [
        "--no-session-persistence", "--setting-sources", "", "--disable-slash-commands",
        "--strict-mcp-config", "--no-chrome", "--tools", "Read,Glob,Grep",
        "--allowedTools", "Read,Glob,Grep", "--output-format", "json", prompt]
    return argv, dict(STOCK_ENV)


def parse(rc, out, err, scrub):
    """The last result event has the totals. A review run prints that object alone (--output-format json)."""
    j, tools = None, set()
    for line in (out or "").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict):
            continue
        if e.get("type") == "assistant":
            for part in (e.get("message") or {}).get("content") or []:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    tools.add(part.get("id"))
        elif "usage" in e and "result" in e or e.get("type") == "result":
            j = e
    if rc != 0 or not isinstance(j, dict) or "usage" not in j:
        raise RunFail(f"claude exit {rc}: {scrub(err or '')[-200:]}", out, err)
    if j.get("is_error"):
        raise RunFail(f"claude error: {scrub(str(j.get('result') or j.get('subtype') or ''))[-200:]}", out, err)
    x = j["usage"]
    u = empty_usage()
    u.update(i=x.get("input_tokens", 0), cr=x.get("cache_read_input_tokens", 0),
             cw=x.get("cache_creation_input_tokens", 0),
             cw1h=(x.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0), o=x.get("output_tokens", 0),
             reasoning=None, turns=j.get("num_turns"), tools=len(tools) if '"type":"assistant"' in out else None)
    return u, j.get("result", "")


def after_run(lane):
    pass
