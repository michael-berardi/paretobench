import json
import os
import subprocess
import tempfile
import unittest

from paretobench import config as C
from paretobench import harnesses as H

SECRET = "sk-TEST-SECRET-never-in-argv"
PROMPT = "do the task"


def make_ex(d):
    """Fake executables and a fake pi agent dir; nothing is executed here."""
    ex = {}
    for name, key in (("pi", "pi_bin"), ("dsh", "dsh_bin"), ("claude", "claude_bin"), ("codex", "codex_bin")):
        p = os.path.join(d, name)
        with open(p, "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        os.chmod(p, 0o755)
        ex[key] = p
    pkg = os.path.join(d, "steak-pi-package")
    os.makedirs(pkg)
    with open(os.path.join(pkg, "package.json"), "w") as f:
        json.dump({"version": "9.9.9"}, f)
    ex["steak_pi_package"] = pkg
    patch = os.path.join(d, "cordis.patch.yml")
    with open(patch, "w") as f:
        f.write("- id: x\n")
    ex["steak_dsh_patch"] = patch
    ex["codex_bridge"] = ""
    agent = os.path.join(d, "agent")
    os.makedirs(agent)
    with open(os.path.join(agent, "auth.json"), "w") as f:
        json.dump({"test": {"type": "api_key", "key": SECRET}}, f)
    with open(os.path.join(agent, "models.json"), "w") as f:
        json.dump({}, f)
    ex["pi_agent_dir"] = agent
    return ex


def mcfg():
    return {
        "harnesses": list(H._MODULES),
        "pi": ["--model", "gw/model", "--thinking", "medium"],
        "steak_pi_extra": ["--steak-pi-paid-route=gw/model"],
        "claude": ["--model", "claude-x", "--effort", "medium"],
        "gauss": ["--provider", "claude-code", "--model", "claude-x", "--effort", "medium"],
        "agy": ["--model", "gemini-x"],
        "key": {"auth": "test", "env": "TEST_API_KEY"},
        "dsh": {"provider": "gw", "model": "model", "reasoningEffort": "high",
                "route": {"baseURL": "https://x", "apiKeyEnv": "TEST_API_KEY"}},
        "rates": {"i": 0, "cr": 0, "cw": 0, "o": 0},
    }


class TestCommandConstruction(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ex = make_ex(self.tmp.name)
        self.m = mcfg()
        self.work = os.path.join(self.tmp.name, "work")
        os.makedirs(self.work)

    def lane(self, adapter, name):
        return adapter.setup_lane(self.ex, self.m, self.work, 0, name)

    def assert_no_secret(self, argv, env):
        self.assertNotIn(SECRET, argv)
        self.assertTrue(all(SECRET not in str(a) for a in argv))
        self.assertTrue(all(SECRET not in str(v) for v in env.values()))

    def test_pi(self):
        a = H.get_adapter("pi")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "pi")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane)
        self.assertEqual(argv, [self.ex["pi_bin"], "-p", "--mode", "json", "--no-session", "-ne",
                                "--model", "gw/model", "--thinking", "medium", PROMPT])
        self.assertEqual(env, {"PI_CODING_AGENT_DIR": lane["agent_dir"]})
        self.assert_no_secret(argv, env)
        with open(os.path.join(lane["agent_dir"], "settings.json")) as f:
            self.assertEqual(json.load(f), {"quietStartup": True, "packages": []})

    def test_steak_pi(self):
        a = H.get_adapter("steak-pi")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "steak-pi")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane)
        self.assertEqual(argv, [self.ex["pi_bin"], "-p", "--mode", "json", "--no-session",
                                "--model", "gw/model", "--thinking", "medium",
                                "--steak-pi-paid-route=gw/model", PROMPT])
        self.assertNotIn("-ne", argv)
        self.assert_no_secret(argv, env)
        with open(os.path.join(lane["agent_dir"], "settings.json")) as f:
            self.assertEqual(json.load(f), {"quietStartup": True, "packages": [self.ex["steak_pi_package"]]})
        # same raw binary and model args as stock pi, plus the declared steak-pi-only extras
        pi_argv, _ = H.get_adapter("pi").build_command(
            self.ex, self.m, PROMPT, self.lane(H.get_adapter("pi"), "pi"))
        self.assertEqual(argv[:5], pi_argv[:5])  # binary and -p --mode json --no-session
        self.assertEqual(argv[5:9], pi_argv[6:10])  # model args (pi has -ne at index 5)
        self.assertEqual(argv[9:-1], self.m["steak_pi_extra"])

    def test_dsh(self):
        a = H.get_adapter("dsh")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "dsh")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane, model_patch="/tmp/model.yml")
        self.assertEqual(argv, [self.ex["dsh_bin"], "headless", "--patch", "/tmp/model.yml",
                                "--json", "--permission-mode", "workspace-write",
                                "--approval-policy", "never", PROMPT])
        self.assertEqual(env["DSH_HOME"], lane["home"])
        self.assertEqual(env["DSH_TELEMETRY_MODE"], "DISABLED")
        self.assertNotIn("TEST_API_KEY", env)  # the runner adds the key, never the adapter
        self.assert_no_secret(argv, env)

    def test_steak_dsh(self):
        a = H.get_adapter("steak-dsh")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "steak-dsh")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane, model_patch="/tmp/model.yml",
                                    extra_patches=("/tmp/variant.yml",))
        self.assertEqual(argv, [self.ex["dsh_bin"], "headless",
                                "--patch", "/tmp/model.yml",
                                "--patch", self.ex["steak_dsh_patch"],
                                "--patch", "/tmp/variant.yml",
                                "--json", "--permission-mode", "workspace-write",
                                "--approval-policy", "never", PROMPT])
        self.assert_no_secret(argv, env)

    def test_steak_pi_lean(self):
        a = H.get_adapter("steak-pi-lean")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "steak-pi-lean")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane)
        base_argv, base_env = H.get_adapter("steak-pi").build_command(
            self.ex, self.m, PROMPT, self.lane(H.get_adapter("steak-pi"), "steak-pi"))
        self.assertEqual(argv[:-3], base_argv[:-1])  # identical to steak-pi up to the added flags
        self.assertEqual(argv[-3:], ["--exclude-tools", "ultraterm_subagents,ultraterm_hub,todo", PROMPT])  # prompt last
        self.assertNotIn("-ne", argv)
        self.assertEqual(set(env), set(base_env) | {"STEAK_PI_WORK_RULES_BRIEF"})
        self.assertEqual(env["STEAK_PI_WORK_RULES_BRIEF"], "1")
        self.assertNotIn("STEAK_PI_WORK_RULES_BRIEF", base_env)
        self.assert_no_secret(argv, env)
        with open(os.path.join(lane["agent_dir"], "settings.json")) as f:
            self.assertEqual(json.load(f), {"quietStartup": True, "packages": [self.ex["steak_pi_package"]]})
        self.assertTrue(a.version(self.ex).endswith(" lean"))

    def test_steak_dsh_long(self):
        a = H.get_adapter("steak-dsh-long")
        long_patch = os.path.join(os.path.dirname(self.ex["steak_dsh_patch"]), "long.patch.yml")
        with self.assertRaises(C.PBError) as cm:  # a bundle without long.patch.yml: named error
            a.validate(self.m, self.ex)
        self.assertEqual(cm.exception.name, "steak-dsh-long-patch-missing")
        self.assertIn("long.patch.yml", str(cm.exception))
        with open(long_patch, "w") as f:
            f.write("- id: y\n")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "steak-dsh-long")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane, model_patch="/tmp/model.yml",
                                    extra_patches=("/tmp/variant.yml",))
        self.assertEqual(argv, [self.ex["dsh_bin"], "headless",
                                "--patch", "/tmp/model.yml",
                                "--patch", self.ex["steak_dsh_patch"],
                                "--patch", long_patch,
                                "--patch", "/tmp/variant.yml",
                                "--json", "--permission-mode", "workspace-write",
                                "--approval-policy", "never", PROMPT])
        self.assertEqual(env["DSH_HOME"], lane["home"])
        self.assertNotIn("TEST_API_KEY", env)
        self.assert_no_secret(argv, env)

    def test_steak_dsh_long_needs_the_base_patch_first(self):
        ex = dict(self.ex, steak_dsh_patch="")
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("steak-dsh-long").validate(self.m, ex)
        self.assertEqual(cm.exception.name, "steak-dsh-patch-missing")

    def test_new_arms_registered_and_in_config_names(self):
        for n in ("steak-pi-lean", "steak-dsh-long"):
            self.assertIn(n, H._MODULES)
            self.assertIn(n, C.HARNESS_NAMES)
            self.assertEqual(H.get_adapter(n).name, n)
        self.assertEqual(H.get_adapter("steak-pi-lean").family, "pi")
        self.assertEqual(H.get_adapter("steak-dsh-long").family, "dsh")
        C.validate_models({"m": mcfg()})  # a model may list the new arms

    def test_claude_code(self):
        a = H.get_adapter("claude-code")
        a.validate(self.m, self.ex)
        lane = self.lane(a, "claude-code")
        argv, env = a.build_command(self.ex, self.m, PROMPT, lane)
        self.assertEqual(argv[:5], [self.ex["claude_bin"], "-p", "--model", "claude-x", "--effort"])
        self.assertEqual(argv[-1], PROMPT)
        for flag in ("--no-session-persistence", "--setting-sources", "--disable-slash-commands",
                     "--strict-mcp-config", "--permission-mode", "acceptEdits",
                     "--allowedTools", "Bash,Read,Edit,Write,Glob,Grep", "--output-format", "stream-json", "--verbose"):
            self.assertIn(flag, argv)
        self.assert_no_secret(argv, env)
        self.assertEqual(env, {"CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"})  # the operator's CLAUDE.md is not stock
        self.assertEqual(a.review_command(self.ex, self.m, PROMPT, lane)[1], env)

    def test_gauss_on_a_claude_login_starts_claude_without_operator_config(self):
        a = H.get_adapter("gauss")
        ex = dict(self.ex, gauss_bin=self.ex["claude_bin"])
        with open(ex["claude_bin"], "w") as f:  # a fake claude that prints what it was given
            f.write('#!/bin/sh\nfor x in "$@"; do printf "[%s]" "$x"; done\nprintf "%s" "$CLAUDE_CODE_DISABLE_CLAUDE_MDS"\n')
        lane = a.setup_lane(ex, self.m, self.work, 0, "gauss")
        self.assertEqual(lane, a.setup_lane(ex, self.m, self.work, 0, "gauss"))
        _, env = a.build_command(ex, self.m, PROMPT, lane)
        got = subprocess.run([env["GAUSS_CLAUDE_BIN"], "-p", "a b"], env=dict(os.environ, **env),
                             capture_output=True, text=True, timeout=30)
        self.assertEqual((got.returncode, got.stdout), (0, "[-p][a b][--setting-sources][]1"))
        with self.assertRaises(C.PBError) as cm:
            a.validate(self.m, dict(ex, claude_bin=""))
        self.assertEqual(cm.exception.name, "claude-bin-missing")

    def test_gauss_on_an_api_key_needs_no_claude(self):
        a = H.get_adapter("gauss")
        ex = dict(self.ex, gauss_bin=self.ex["dsh_bin"], claude_bin="")
        m = dict(self.m, gauss=["--provider", "openai-chat", "--model", "x", "--api-key-env", "K"])
        a.validate(m, ex)
        lane = a.setup_lane(ex, m, self.work, 0, "gauss")
        self.assertEqual((lane, a.build_command(ex, m, PROMPT, lane)[1]), ({}, {}))

    def test_gauss(self):
        a = H.get_adapter("gauss")
        self.assertEqual((a.name, a.family), ("gauss", "gauss"))
        ex = dict(self.ex, gauss_bin=self.ex["claude_bin"])
        a.validate(self.m, ex)
        argv, env = a.build_command(ex, self.m, PROMPT, a.setup_lane(ex, self.m, self.work, 0, "gauss"))
        self.assertEqual(argv[:3], [ex["gauss_bin"], "--provider", "claude-code"])
        self.assertEqual(argv[-2:], ["-p", PROMPT])
        self.assertEqual(argv[-4:-2], ["--json", "--no-session"])
        for flag in ("--mode", "--bare"):  # Gauss 2.x refuses both
            self.assertNotIn(flag, argv)
        self.assert_no_secret(argv, env)
        self.assertFalse(a.needs_key(self.m))
        self.assertTrue(a.needs_key({"gauss": ["--api-key-env", "K"]}))
        with self.assertRaises(C.PBError) as cm:
            a.validate(self.m, dict(ex, gauss_bin=""))
        self.assertEqual(cm.exception.name, "gauss-bin-missing")

    def test_missing_binaries_named_errors(self):
        ex = dict(self.ex, pi_bin="", dsh_bin="", claude_bin="", steak_pi_package="", steak_dsh_patch="")
        for name, err in (("pi", "pi-bin-missing"), ("steak-pi", "pi-bin-missing"),
                          ("dsh", "dsh-bin-missing"), ("steak-dsh", "dsh-bin-missing"),
                          ("claude-code", "claude-bin-missing")):
            with self.assertRaises(C.PBError) as cm:
                H.get_adapter(name).validate(self.m, ex)
            self.assertEqual(cm.exception.name, err)

    def test_steak_specific_missing(self):
        ex = dict(self.ex, steak_pi_package="")
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("steak-pi").validate(self.m, ex)
        self.assertEqual(cm.exception.name, "steak-pi-package-missing")
        ex = dict(self.ex, steak_dsh_patch="")
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("steak-dsh").validate(self.m, ex)
        self.assertEqual(cm.exception.name, "steak-dsh-patch-missing")


class TestParsing(unittest.TestCase):
    def test_pi_parse(self):
        a = H.get_adapter("pi")
        end = {"type": "agent_end", "messages": [
            {"role": "user", "content": []},
            {"role": "assistant", "usage": {"input": 10, "cacheRead": 5, "cacheWrite": 2, "output": 7,
                                            "reasoning": 3},
             "content": [{"type": "text", "text": "ok"}, {"type": "toolCall"}]},
            {"role": "assistant", "usage": {"input": 1, "output": 1},
             "content": [{"type": "text", "text": "done"}]},
        ]}
        u, text = a.parse(0, json.dumps(end), "", lambda s: s)
        self.assertEqual((u["i"], u["cr"], u["cw"], u["o"], u["reasoning"], u["turns"], u["tools"]),
                         (11, 5, 2, 8, 3, 2, 1))
        self.assertEqual(text, "done")

    def test_pi_counts_every_agent_run_of_the_process(self):
        # The finish guard of Steak Pi makes the agent go on: a second agent_end that holds only the messages after it.
        a = H.get_adapter("steak-pi")
        msg = lambda out, text: {"role": "assistant", "usage": {"input": 1, "output": out}, "content": [{"type": "text", "text": text}]}
        first, second = msg(1000, "first"), msg(5, "second")
        ends = [{"type": "agent_end", "messages": [first]}, {"type": "agent_end", "messages": [second]}]
        with_messages = [{"type": "message_end", "message": m} for m in (first, second)] + ends
        for events in (ends, with_messages):
            u, text = a.parse(0, "\n".join(map(json.dumps, events)), "", lambda s: s)
            self.assertEqual((u["i"], u["o"], u["turns"], text), (2, 1005, 2, "second"))
        self.assertEqual(a.partial(json.dumps(with_messages[0]) + "\ncut off")["o"], 1000)

    def test_pi_parse_failure(self):
        with self.assertRaises(H.RunFail):
            H.get_adapter("pi").parse(1, "", "boom", lambda s: s)

    def test_dsh_parse(self):
        ev = [
            {"type": "status", "phase": "step_start"},
            {"type": "status", "phase": "step_end",
             "usage": {"inputTokens": 10, "cacheReadTokens": 4, "cacheWriteTokens": 1,
                       "outputTokens": 6, "reasoningTokens": 2}},
            {"type": "tool_call"},
            {"type": "final", "reason": {"kind": "completed"}, "text": "answer"},
        ]
        out = "\n".join(json.dumps(e) for e in ev)
        u, text = H.get_adapter("dsh").parse(0, out, "", lambda s: s)
        self.assertEqual((u["i"], u["cr"], u["cw"], u["o"], u["turns"], u["tools"]), (10, 4, 1, 6, 1, 1))
        self.assertEqual(text, "answer")

    def test_dsh_parse_not_completed(self):
        out = json.dumps({"type": "final", "reason": {"kind": "aborted"}, "text": ""})
        with self.assertRaises(H.RunFail):
            H.get_adapter("steak-dsh").parse(0, out, "", lambda s: s)

    def test_claude_parse(self):
        j = {"usage": {"input_tokens": 9, "cache_read_input_tokens": 3,
                       "cache_creation_input_tokens": 2, "output_tokens": 4},
             "num_turns": 3, "result": "hi"}
        u, text = H.get_adapter("claude-code").parse(0, json.dumps(j), "", lambda s: s)
        self.assertEqual((u["i"], u["cr"], u["cw"], u["o"], u["turns"]), (9, 3, 2, 4, 3))
        self.assertEqual(text, "hi")
        with self.assertRaises(H.RunFail):
            H.get_adapter("claude-code").parse(0, "not json", "", lambda s: s)

    GAUSS = {"text": "done", "stopReason": "stop", "turns": 3,
             "usage": {"input": 9, "output": 4, "cacheRead": 3, "cacheWrite": 2}}

    def test_gauss_parse(self):
        a = H.get_adapter("gauss")
        for out in (json.dumps(self.GAUSS), "a notice\n" + json.dumps(self.GAUSS) + "\n"):
            u, text = a.parse(0, out, "", lambda s: s)
            self.assertEqual((u["i"], u["cr"], u["cw"], u["o"], u["turns"]), (9, 3, 2, 4, 3))
            self.assertIsNone(u["tools"])
            self.assertIsNone(u["reasoning"])
            self.assertEqual(text, "done")

    def test_gauss_parse_failures(self):
        a = H.get_adapter("gauss")
        good = json.dumps(self.GAUSS)
        for rc, out in ((1, good), (0, json.dumps(dict(self.GAUSS, stopReason="error"))),
                        (0, "not json"), (0, ""), (0, "[1]\n3")):
            with self.subTest(rc=rc, out=out), self.assertRaises(H.RunFail) as cm:
                a.parse(rc, out, SECRET + " boom", lambda s: s.replace(SECRET, "***"))
            self.assertIn(f"gauss exit {rc}: *** boom", str(cm.exception))
            self.assertNotIn(SECRET, str(cm.exception))

    def test_scrub_applied_to_error(self):
        try:
            H.get_adapter("dsh").parse(1, "", SECRET + " leaked", lambda s: s.replace(SECRET, "***"))
            self.fail("expected RunFail")
        except H.RunFail as e:
            self.assertNotIn(SECRET, str(e))


if __name__ == "__main__":
    unittest.main()


class TestPiProviderError(unittest.TestCase):
    """Pi exits 0 when the provider refuses the request. That must be a named harness failure."""

    def test_error_stop_reason_is_a_run_failure(self):
        import json as _json
        from paretobench.harnesses import pi
        from paretobench.harnesses import RunFail
        out = _json.dumps({"type": "agent_end", "messages": [
            {"role": "user", "content": []},
            {"role": "assistant", "stopReason": "error", "errorMessage": "404: route is gone", "content": [], "usage": {}},
        ]})
        with self.assertRaises(RunFail) as ctx:
            pi.parse(0, out, "", lambda t: t)
        self.assertIn("pi provider error: 404: route is gone", str(ctx.exception))

    def test_no_assistant_message_is_a_run_failure(self):
        import json as _json
        from paretobench.harnesses import pi
        from paretobench.harnesses import RunFail
        out = _json.dumps({"type": "agent_end", "messages": [{"role": "user", "content": []}]})
        with self.assertRaises(RunFail):
            pi.parse(0, out, "", lambda t: t)


def codex_event(**kw):
    return json.dumps(kw)


class TestCodexArm(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ex = make_ex(self.tmp.name)
        self.m = mcfg()
        self.work = os.path.join(self.tmp.name, "work")
        os.makedirs(self.work)
        self.a = H.get_adapter("codex")

    def test_registered(self):
        self.assertIn("codex", H._MODULES)
        self.assertIn("codex", C.HARNESS_NAMES)
        self.assertEqual(self.a.name, "codex")
        self.assertEqual(self.a.family, "codex")
        self.assertTrue(self.a.needs_key)
        self.assertEqual(len(C.HARNESS_NAMES), 10)

    def test_command_and_lane_home(self):
        self.a.validate(self.m, self.ex)
        l0 = self.a.setup_lane(self.ex, self.m, self.work, 0, "codex")
        l1 = self.a.setup_lane(self.ex, self.m, self.work, 1, "codex")
        self.assertNotEqual(l0["codex_home"], l1["codex_home"])
        argv, env = self.a.build_command(self.ex, self.m, PROMPT, l0)
        self.assertEqual(argv, [self.ex["codex_bin"], "exec", "--json", "--skip-git-repo-check",
                                "--ephemeral", PROMPT])
        self.assertEqual(env, {"CODEX_HOME": l0["codex_home"]})
        self.assertNotIn(SECRET, argv)
        self.assertEqual(os.listdir(l0["codex_home"]), ["config.toml"])

    def test_config_toml(self):
        lane = self.a.setup_lane(self.ex, self.m, self.work, 0, "codex")
        with open(os.path.join(lane["codex_home"], "config.toml")) as f:
            text = f.read()
        for line in ('model = "model"', 'model_provider = "bench"', 'model_reasoning_effort = "high"',
                     'approval_policy = "never"', 'sandbox_mode = "workspace-write"',
                     "[model_providers.bench]", 'base_url = "https://x"', 'env_key = "TEST_API_KEY"',
                     'wire_api = "responses"'):
            self.assertIn(line, text)
        self.assertNotIn(SECRET, text)
        self.assertNotIn("api_key", text)
        try:
            import tomllib
        except ImportError:
            return
        t = tomllib.loads(text)
        self.assertEqual(t["model_providers"]["bench"]["env_key"], "TEST_API_KEY")

    def test_default_effort_medium(self):
        del self.m["dsh"]["reasoningEffort"]
        self.assertIn('model_reasoning_effort = "medium"', self.a.config_toml(self.m))

    def test_effort_uses_the_routes_wire_spelling(self):
        # A route may spell a level differently on the wire (off -> none). Codex passes the value through, and the
        # route refused the unmapped word, so the adapter sends the mapped one.
        self.m["dsh"]["reasoningEffort"] = "off"
        self.m["dsh"]["route"]["models"] = [{"id": self.m["dsh"]["model"], "reasoningEfforts": {"off": "none", "high": "high"}}]
        self.assertIn('model_reasoning_effort = "none"', self.a.config_toml(self.m))
        self.m["dsh"]["reasoningEffort"] = "high"
        self.assertIn('model_reasoning_effort = "high"', self.a.config_toml(self.m))
        # No map for this model, or a null mapping: the configured word is sent unchanged.
        self.m["dsh"]["route"]["models"] = [{"id": "another", "reasoningEfforts": {"high": "max"}}]
        self.assertIn('model_reasoning_effort = "high"', self.a.config_toml(self.m))
        self.m["dsh"]["route"]["models"] = [{"id": self.m["dsh"]["model"], "reasoningEfforts": {"high": None}}]
        self.assertIn('model_reasoning_effort = "high"', self.a.config_toml(self.m))

    def test_validate_errors(self):
        with self.assertRaises(C.PBError) as cm:
            self.a.validate(self.m, dict(self.ex, codex_bin=""))
        self.assertEqual(cm.exception.name, "codex-bin-missing")
        m = mcfg()
        del m["dsh"]
        with self.assertRaises(C.PBError) as cm:
            self.a.validate(m, self.ex)
        self.assertEqual(cm.exception.name, "harness-unavailable-for-model")
        m = mcfg()
        del m["key"]
        with self.assertRaises(C.PBError) as cm:
            self.a.validate(m, self.ex)
        self.assertEqual(cm.exception.name, "key-config-missing")
        m = mcfg()
        m["key"]["env"] = "OTHER"
        with self.assertRaises(C.PBError) as cm:
            self.a.validate(m, self.ex)
        self.assertEqual(cm.exception.name, "key-config-mismatch")

    def test_parse_usage_tools_and_text(self):
        out = "\n".join([
            "not json",
            codex_event(type="thread.started", thread_id="t"),
            codex_event(type="item.completed", item={"type": "reasoning", "text": "hm"}),
            codex_event(type="item.completed", item={"type": "command_execution", "command": "ls"}),
            codex_event(type="item.completed", item={"type": "file_change"}),
            codex_event(type="item.completed", item={"type": "todo_list"}),
            codex_event(type="item.completed", item={"type": "error", "message": "x"}),
            codex_event(type="item.completed", item={"type": "agent_message", "text": "done"}),
            codex_event(type="turn.completed", usage={"input_tokens": 1000, "cached_input_tokens": 800,
                                                      "output_tokens": 50, "reasoning_output_tokens": 20}),
            codex_event(type="turn.completed", usage={"input_tokens": 100, "cached_input_tokens": 0,
                                                      "output_tokens": 5}),
        ])
        u, text = self.a.parse(0, out, "", lambda s: s)
        self.assertEqual(text, "done")
        self.assertEqual((u["i"], u["cr"], u["cw"], u["o"], u["reasoning"]), (300, 800, 0, 55, 20))
        self.assertEqual(u["tools"], 2)
        self.assertEqual(u["turns"], 3)  # tools + 1, a lower bound

    def test_parse_cache_writes_are_not_counted_as_uncached_input(self):
        out = codex_event(type="turn.completed", usage={"input_tokens": 1000, "cached_input_tokens": 600,
                                                        "cache_write_input_tokens": 300, "output_tokens": 5})
        u, _ = self.a.parse(0, out, "", lambda s: s)
        self.assertEqual((u["i"], u["cr"], u["cw"]), (100, 600, 300))

    def test_parse_cached_larger_than_input_does_not_go_negative(self):
        out = codex_event(type="turn.completed", usage={"input_tokens": 5, "cached_input_tokens": 9})
        u, _ = self.a.parse(0, out, "", lambda s: s)
        self.assertEqual(u["i"], 0)

    def test_parse_failures(self):
        ok = codex_event(type="turn.completed", usage={"input_tokens": 1})
        with self.assertRaises(H.RunFail) as cm:
            self.a.parse(1, ok, "bad " + SECRET, lambda s: s.replace(SECRET, "***"))
        self.assertNotIn(SECRET, str(cm.exception))
        with self.assertRaises(H.RunFail):
            self.a.parse(0, codex_event(type="turn.failed", error={"message": "no"}), "", lambda s: s)
        with self.assertRaises(H.RunFail):
            self.a.parse(0, "", "", lambda s: s)

    def test_version_runs_fake_executable(self):
        with open(self.ex["codex_bin"], "w") as f:
            f.write("#!/bin/sh\necho codex-cli 9.9.9\n")
        self.assertEqual(self.a.version(self.ex), "codex-cli 9.9.9")

    def test_models_file_validation(self):
        m = mcfg()
        m["harnesses"] = ["codex"]
        self.assertTrue(C.validate_models({"m": m}))
        for drop in ("dsh", "key"):
            bad = dict(m)
            del bad[drop]
            with self.assertRaises(C.PBError):
                C.validate_models({"m": bad})

    def test_resolve_executables_reads_pb_codex_bin(self):
        old = os.environ.get("PB_CODEX_BIN")
        os.environ["PB_CODEX_BIN"] = "/x/codex"
        try:
            self.assertEqual(C.resolve_executables()["codex_bin"], "/x/codex")
        finally:
            if old is None:
                del os.environ["PB_CODEX_BIN"]
            else:
                os.environ["PB_CODEX_BIN"] = old


class TestNeedsKey(unittest.TestCase):
    def test_attribute_per_adapter(self):
        for n in ("dsh", "steak-dsh", "steak-dsh-long", "codex"):
            self.assertTrue(H.get_adapter(n).needs_key, n)
        for n in ("pi", "steak-pi", "steak-pi-lean", "claude-code"):
            self.assertFalse(getattr(H.get_adapter(n), "needs_key", False), n)


def sub_mcfg():
    return {"harnesses": ["pi", "steak-pi", "claude-code", "steak-dsh", "codex"],
            "pi": ["--model", "claude-code/claude-x"], "claude": ["--model", "claude-x"],
            "dsh": {"provider": "claude-code", "model": "claude-x", "reasoningEffort": "medium"},
            "rates": {"i": 0, "cr": 0, "cw": 0, "o": 0}}


class TestSubscriptionRoute(unittest.TestCase):
    """A Claude Code subscription model: no route, no key; steak-dsh and codex run, stock dsh does not."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ex = make_ex(self.tmp.name)
        self.work = os.path.join(self.tmp.name, "work")
        os.makedirs(self.work)
        bridge = os.path.join(self.tmp.name, "codex-bridge")
        os.makedirs(bridge)
        self.bridge = os.path.join(bridge, "bridge.mjs")
        open(self.bridge, "w").close()
        self.ex["codex_bridge"] = self.bridge

    def test_config_accepts_routeless_claude_code_model(self):
        self.assertTrue(C.is_subscription(sub_mcfg()))
        self.assertTrue(C.validate_models({"s": sub_mcfg()}))
        bad = sub_mcfg()
        bad["harnesses"] = ["dsh"]
        with self.assertRaises(C.PBError):
            C.validate_models({"s": bad})

    def test_stock_dsh_refused_steak_dsh_accepted(self):
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("dsh").validate(sub_mcfg(), self.ex)
        self.assertEqual(cm.exception.name, "harness-unavailable-for-model")
        H.get_adapter("steak-dsh").validate(sub_mcfg(), self.ex)

    def test_codex_runs_under_the_bridge(self):
        a = H.get_adapter("codex")
        a.validate(sub_mcfg(), self.ex)
        lane = a.setup_lane(self.ex, sub_mcfg(), self.work, 0, "codex")
        self.assertEqual(os.listdir(lane["codex_home"]), [])  # the bridge writes config.toml
        argv, env = a.build_command(self.ex, sub_mcfg(), PROMPT, lane)
        self.assertEqual(argv[:8], ["node", self.bridge, "exec", "--model", "claude-x", "--effort", "medium", "--"])
        self.assertEqual(argv[8:], [self.ex["codex_bin"], "exec", "--json", "--skip-git-repo-check", "--ephemeral", PROMPT])
        self.assertEqual(env, {"CODEX_HOME": lane["codex_home"]})

    def test_codex_bridge_unset_is_a_named_error(self):
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("codex").validate(sub_mcfg(), dict(self.ex, codex_bridge=""))
        self.assertEqual(cm.exception.name, "codex-bridge-unset")

    def test_codex_bridge_missing(self):
        os.remove(self.bridge)
        with self.assertRaises(C.PBError) as cm:
            H.get_adapter("codex").validate(sub_mcfg(), self.ex)
        self.assertEqual(cm.exception.name, "codex-bridge-missing")

    def test_resolve_executables_reads_pb_codex_bridge(self):
        old = os.environ.get("PB_CODEX_BRIDGE")
        os.environ["PB_CODEX_BRIDGE"] = "/x/bridge.mjs"
        try:
            self.assertEqual(C.resolve_executables()["codex_bridge"], "/x/bridge.mjs")
        finally:
            if old is None:
                del os.environ["PB_CODEX_BRIDGE"]
            else:
                os.environ["PB_CODEX_BRIDGE"] = old
