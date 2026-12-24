import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import types
import unittest

from paretobench import config as C
from paretobench import runner as RUN

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FAKE_SCRIPT = """\
import sys
with open(sys.argv[1], "a") as f:
    f.write("call\\n")
print("ok")
"""

FAIL_SCRIPT = """\
import sys
sys.stderr.write("boom: fake harness cannot run\\n")
sys.exit(1)
"""

SLOW_SCRIPT = """\
import os, sys, time
with open(sys.argv[1], "w") as f:
    f.write(str(os.getpid()))
time.sleep(300)
"""

MODELS = {"fm": {"harnesses": ["pi", "steak-pi"], "pi": ["--model", "x"],
                 "rates": {"i": 0, "cr": 0, "cw": 0, "o": 0}}}


def fake_adapter(script_path, count_file, fail=False):
    a = types.SimpleNamespace()
    a.name = "pi"
    a.family = "fake"
    a.validate = lambda m, ex: None
    a.version = lambda ex: "fake-1.0"
    a.setup_lane = lambda ex, m, work, slot, lane_name: {}
    a.build_command = lambda ex, m, prompt, lane, model_patch=None, extra_patches=(): (
        [sys.executable, script_path, count_file], {})
    a.after_run = lambda lane: None

    def parse(rc, out, err, scrub):
        if rc != 0:
            from paretobench.harnesses import RunFail
            raise RunFail(f"fake exit {rc}: {scrub(err)[-200:]}", out, err)
        return dict(i=1, cr=0, cw=0, o=1, reasoning=0, turns=1, tools=0), out.strip()

    a.parse = parse
    return a


class RunnerTestBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = self.tmp.name
        self.count_file = os.path.join(self.d, "calls.txt")
        self.script = os.path.join(self.d, "fake_harness.py")
        with open(self.script, "w") as f:
            f.write(FAKE_SCRIPT)
        self.ex = {"pi_bin": "", "dsh_bin": "", "claude_bin": "", "steak_pi_package": "",
                   "steak_dsh_patch": "", "pi_agent_dir": self.d}
        self.out = os.path.join(self.d, "results")

    def calls(self):
        if not os.path.exists(self.count_file):
            return 0
        with open(self.count_file) as f:
            return len(f.read().splitlines())

    def run_fake(self, reps, harness_names=("pi",), registry_name="pi", adapter=None):
        adapter = adapter or fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("harness", MODELS, self.ex, model="fm",
                                    harness_names=list(harness_names),
                                    registry={registry_name: adapter})
        return RUN.run_bench("harness", entries, reps, 1, self.out,
                             task_names=["t3"], timeout=60, ex=self.ex)

    def rows(self):
        with open(os.path.join(self.out, "rows.jsonl")) as f:
            return [json.loads(l) for l in f if l.strip()]


class TestResume(RunnerTestBase):
    def test_existing_rows_skipped(self):
        os.makedirs(self.out)
        existing = dict(arm="pi", harness="pi", bench="harness", model="fm", task="t3", rep=0,
                        ok=True, sec=1.0, i=1, cr=0, cw=0, o=1, err="", chk_err="", retries=0,
                        harness_version="fake-1.0", ts=1)
        with open(os.path.join(self.out, "rows.jsonl"), "w") as f:
            f.write(json.dumps(existing) + "\n")
        self.run_fake(reps=2)
        rows = self.rows()
        self.assertEqual(len(rows), 2)
        self.assertEqual(sorted(r["rep"] for r in rows), [0, 1])
        # one warm-up plus exactly one new run: rep 0 was not run again
        self.assertEqual(self.calls(), 2)
        r = rows[1]
        for field in ("bench", "harness", "model", "harness_version", "pb_version", "task_set"):
            self.assertIn(field, r)
        self.assertEqual(r["bench"], "harness")
        self.assertEqual(r["task_set"], C.task_set_hash())

    def test_nothing_to_do(self):
        os.makedirs(self.out)
        existing = dict(arm="pi", harness="pi", model="fm", task="t3", rep=0, ok=True, sec=1.0)
        with open(os.path.join(self.out, "rows.jsonl"), "w") as f:
            f.write(json.dumps(existing) + "\n")
        self.run_fake(reps=1)
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.calls(), 0)  # no warm-up when there is nothing to do

    def test_legacy_arm_rows_resume(self):
        os.makedirs(self.out)
        existing = dict(arm="sp", model="fm", task="t3", rep=0, ok=True, sec=1.0)
        with open(os.path.join(self.out, "rows.jsonl"), "w") as f:
            f.write(json.dumps(existing) + "\n")
        self.run_fake(reps=1, harness_names=("steak-pi",), registry_name="steak-pi")
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.calls(), 0)


ENV_SCRIPT = """\
import os, sys
with open(sys.argv[1], "a") as f:
    f.write(("set" if os.environ.get("TEST_API_KEY") else "unset") + "\\n")
print("ok")
"""


FAKE_GAUSS = """\
#!{python}
import json, os, sys
with open({log!r}, "a") as f:
    f.write(json.dumps({{"argv": sys.argv[1:], "key": os.environ.get("TEST_API_KEY")}}) + "\\n")
if "--version" in sys.argv:
    print("gauss 2.0.0")
elif "--mode" in sys.argv or "--bare" in sys.argv:
    sys.exit("unknown flag")
else:
    print(json.dumps({{"text": "ok", "stopReason": "stop", "turns": 2,
                      "usage": {{"input": 7, "output": 5, "cacheRead": 3, "cacheWrite": 1}}}}))
"""


class TestGaussRun(RunnerTestBase):
    """The real gauss adapter through the runner, with a fake gauss executable."""

    def test_usage_is_recorded_and_the_key_stays_out_of_argv(self):
        secret = "sk-gauss-test"
        with open(os.path.join(self.d, "auth.json"), "w") as f:
            json.dump({"test": {"type": "api_key", "key": secret}}, f)
        gauss = os.path.join(self.d, "gauss")
        with open(gauss, "w") as f:
            f.write(FAKE_GAUSS.format(python=sys.executable, log=self.count_file))
        os.chmod(gauss, 0o755)
        models = {"fm": {"harnesses": ["gauss"], "gauss": ["--api-key-env", "TEST_API_KEY", "--model", "m"],
                         "key": {"auth": "test", "env": "TEST_API_KEY"},
                         "rates": {"i": 0, "cr": 0, "cw": 0, "o": 0}}}
        ex = dict(self.ex, gauss_bin=gauss)
        entries = RUN.build_entries("harness", models, ex, model="fm", harness_names=["gauss"])
        RUN.run_bench("harness", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=ex)
        with open(self.count_file) as f:
            calls = [json.loads(l) for l in f]
        runs = [c for c in calls if "--version" not in c["argv"]]
        self.assertEqual(len(runs), 2)  # one warm-up, one measured run
        self.assertEqual({c["key"] for c in runs}, {secret})
        for c in calls:
            self.assertNotIn(secret, " ".join(c["argv"]))
        row, = self.rows()
        self.assertEqual((row["i"], row["cr"], row["cw"], row["o"], row["turns"], row["err"]), (7, 3, 1, 5, 2, ""))
        self.assertEqual(row["harness_version"], "gauss 2.0.0")
        self.assertNotIn(secret, json.dumps(row))


class TestKeyInjection(RunnerTestBase):
    """The runner injects the key by the adapter's needs_key attribute, not by the family name."""
    MODELS = {"fm": {"harnesses": ["pi"], "pi": ["--model", "x"], "key": {"auth": "test", "env": "TEST_API_KEY"},
                     "dsh": {"provider": "gw", "model": "m", "route": {"baseURL": "https://x"}},
                     "rates": {"i": 0, "cr": 0, "cw": 0, "o": 0}}}

    def injected(self, **attrs):
        with open(os.path.join(self.d, "auth.json"), "w") as f:
            json.dump({"test": {"type": "api_key", "key": "sk-injected-test"}}, f)
        with open(self.script, "w") as f:
            f.write(ENV_SCRIPT)
        os.environ.pop("TEST_API_KEY", None)
        adapter = fake_adapter(self.script, self.count_file)
        for k, v in attrs.items():
            setattr(adapter, k, v)
        entries = RUN.build_entries("harness", self.MODELS, self.ex, model="fm",
                                    harness_names=["pi"], registry={"pi": adapter})
        RUN.run_bench("harness", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        with open(self.count_file) as f:
            seen = set(f.read().split())
        with open(os.path.join(self.out, "rows.jsonl")) as f:
            self.assertNotIn("sk-injected-test", f.read())
        return seen

    def test_needs_key_true_injects_whatever_the_family(self):
        self.assertEqual(self.injected(needs_key=True, family="codex"), {"set"})
        self.assertEqual(self.injected_again(needs_key=True, family="fake"), {"set"})

    def injected_again(self, **attrs):
        import shutil
        shutil.rmtree(self.out, ignore_errors=True)
        os.remove(self.count_file)
        return self.injected(**attrs)

    def test_family_dsh_alone_does_not_inject(self):
        self.assertEqual(self.injected(family="dsh"), {"unset"})

    def test_pi_family_gets_no_key(self):
        self.assertEqual(self.injected(family="pi"), {"unset"})
        import shutil
        shutil.rmtree(self.out, ignore_errors=True)
        os.remove(self.count_file)
        from paretobench import harnesses as H
        self.assertEqual(self.injected(family="pi", needs_key=getattr(H.get_adapter("steak-pi"), "needs_key", False)),
                         {"unset"})


class TestModelBenchRows(RunnerTestBase):
    def test_row_carries_harness_not_model_key(self):
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", MODELS, self.ex, harness="steak-pi",
                                    model_keys=["fm"], registry={"steak-pi": adapter})
        RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        r = self.rows()[0]
        self.assertEqual(r["bench"], "model")
        self.assertEqual(r["arm"], "fm")
        self.assertEqual(r["harness"], "steak-pi")
        self.assertEqual(r["model"], "fm")
        self.assertNotIn("variant_of", r)
        # resume: the same row is skipped on a second call
        RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        self.assertEqual(len(self.rows()), 1)


class TestWarmupAbort(RunnerTestBase):
    def test_all_warmups_fail_aborts(self):
        script = os.path.join(self.d, "fail_harness.py")
        with open(script, "w") as f:
            f.write(FAIL_SCRIPT)
        adapter = fake_adapter(script, self.count_file)
        with self.assertRaises(C.PBError) as cm:
            self.run_fake(reps=1, adapter=adapter)
        self.assertEqual(cm.exception.name, "arm-cannot-run")
        self.assertFalse(os.path.exists(os.path.join(self.out, "rows.jsonl")))


HANG_SCRIPT = """\
import os, sys, time
calls = 0
if os.path.exists(sys.argv[1]):
    with open(sys.argv[1]) as f:
        calls = len(f.read().splitlines())
with open(sys.argv[1], "a") as f:
    f.write("call\\n")
if calls == 0:
    print("ok")  # the warm-up answers
    sys.exit(0)
print('{"type": "session", "note": "started"}', flush=True)
sys.stderr.write("still waiting\\n"); sys.stderr.flush()
time.sleep(300)
"""


class TestTimeoutKeepsLog(RunnerTestBase):
    """A run killed at the hard timeout keeps what it wrote: that event stream is the only evidence of a hang."""

    def test_timed_out_run_writes_its_log(self):
        hang = os.path.join(self.d, "hang_harness.py")
        with open(hang, "w") as f:
            f.write(HANG_SCRIPT)
        logs = os.path.join(self.d, "logs")
        adapter = fake_adapter(hang, self.count_file)
        entries = RUN.build_entries("harness", MODELS, self.ex, model="fm", harness_names=["pi"],
                                    registry={"pi": adapter})
        old = os.environ.get("PB_LOG_DIR")
        os.environ["PB_LOG_DIR"] = logs
        try:
            RUN.run_bench("harness", entries, 1, 1, self.out, task_names=["t3"], timeout=2, ex=self.ex)
        finally:
            if old is None:
                os.environ.pop("PB_LOG_DIR", None)
            else:
                os.environ["PB_LOG_DIR"] = old
        row = self.rows()[0]
        self.assertFalse(row["ok"])
        self.assertIn("timeout after 2s", row["err"])
        with open(os.path.join(logs, "pi-t3-0.jsonl")) as f:
            kept = f.read()
        self.assertIn('"note": "started"', kept)
        self.assertIn("still waiting", kept)


class TestStopCleanup(unittest.TestCase):
    def test_sigterm_kills_child_and_removes_workdir(self):
        with tempfile.TemporaryDirectory() as d:
            tmpdir = os.path.join(d, "tmp")
            os.makedirs(tmpdir)
            pidfile = os.path.join(d, "child.pid")
            slow = os.path.join(d, "slow_harness.py")
            with open(slow, "w") as f:
                f.write(SLOW_SCRIPT)
            out = os.path.join(d, "results")
            runner_script = os.path.join(d, "run_fake.py")
            with open(runner_script, "w") as f:
                f.write(f"""\
import sys, types
sys.path.insert(0, {REPO!r})
from paretobench import runner as RUN
a = types.SimpleNamespace()
a.name = "pi"; a.family = "fake"
a.validate = lambda m, ex: None
a.version = lambda ex: "fake-1.0"
a.setup_lane = lambda ex, m, work, slot, lane_name: {{}}
a.build_command = lambda ex, m, prompt, lane, model_patch=None, extra_patches=(): (
    [sys.executable, {slow!r}, {pidfile!r}], {{}})
a.after_run = lambda lane: None
a.parse = lambda rc, out, err, scrub: ({{}}, "")
models = {MODELS!r}
ex = {{"pi_bin": "", "dsh_bin": "", "claude_bin": "", "steak_pi_package": "",
       "steak_dsh_patch": "", "pi_agent_dir": {d!r}}}
entries = RUN.build_entries("harness", models, ex, model="fm", harness_names=["pi"],
                            registry={{"pi": a}})
RUN.run_bench("harness", entries, 1, 1, {out!r}, task_names=["t3"], timeout=300, ex=ex)
""")
            env = {**os.environ, "TMPDIR": tmpdir}
            proc = subprocess.Popen([sys.executable, runner_script], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            child_pid = None
            try:
                deadline = time.time() + 60
                while time.time() < deadline:
                    if os.path.exists(pidfile):
                        with open(pidfile) as f:
                            txt = f.read().strip()
                        if txt:
                            child_pid = int(txt)
                            break
                    if proc.poll() is not None:
                        self.fail(f"runner exited early: {proc.stderr.read()[-500:]}")
                    time.sleep(0.2)
                self.assertIsNotNone(child_pid, "fake slow harness never started")
                os.kill(child_pid, 0)  # alive before the stop
                proc.send_signal(signal.SIGTERM)
                proc.wait(timeout=30)
                self.assertEqual(proc.returncode, 128 + signal.SIGTERM)
                # no child left
                deadline = time.time() + 10
                gone = False
                while time.time() < deadline:
                    try:
                        os.kill(child_pid, 0)
                        time.sleep(0.2)
                    except ProcessLookupError:
                        gone = True
                        break
                self.assertTrue(gone, f"child {child_pid} still alive after stop")
                # work dir removed
                base = os.path.join(tmpdir, "paretobench")
                self.assertTrue(not os.path.exists(base) or not os.listdir(base),
                                f"work dirs left behind: {os.listdir(base)}")
                # a stopped run wrote no result row
                rows_file = os.path.join(out, "rows.jsonl")
                self.assertTrue(not os.path.exists(rows_file) or os.path.getsize(rows_file) == 0)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=10)
                proc.stdout.close()
                proc.stderr.close()
                if child_pid:
                    try:
                        os.killpg(child_pid, signal.SIGKILL)
                    except (ProcessLookupError, PermissionError):
                        pass


class TestKillTree(unittest.TestCase):
    """A shell command of an agent has a process group of its own; it must not outlive the run."""

    def gone(self, pid):
        deadline = time.time() + 10
        while time.time() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            time.sleep(0.05)
        os.kill(pid, signal.SIGKILL)
        return False

    def test_ends_a_command_in_its_own_group(self):
        agent = subprocess.Popen([sys.executable, "-c", "import subprocess,time\n"
                                  "print(subprocess.Popen(['sleep','300'],start_new_session=True).pid,flush=True); time.sleep(300)"],
                                 stdout=subprocess.PIPE, text=True, start_new_session=True)
        self.addCleanup(agent.stdout.close)
        command = int(agent.stdout.readline())
        RUN.kill_tree(agent.pid)
        agent.wait(timeout=10)
        self.assertTrue(self.gone(command), "the command outlived the agent")

    def test_ends_what_names_the_folder_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as folder:
            named, other = (subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)", arg]) for arg in (folder + "/x", "elsewhere"))
            try:
                RUN.kill_tree(naming=folder)
                self.assertEqual(named.wait(timeout=10), -signal.SIGKILL)
                self.assertIsNone(other.poll())
            finally:
                for p in (named, other):
                    p.kill()
                    p.wait()


class TestServe(RunnerTestBase):
    """A model with a serve block (a local model server) is started before its rows and stopped after them."""

    def serve_models(self, start, stop=None):
        m = dict(MODELS["fm"])
        m["serve"] = {"start": start, **({"stop": stop} if stop else {})}
        return {"fm": m, "fm2": dict(m, serve={"start": [sys.executable, "-c", f"open({self.log!r},'a').write('start2\\n')"],
                                               "stop": [sys.executable, "-c", f"open({self.log!r},'a').write('stop2\\n')"]})}

    def setUp(self):
        super().setUp()
        self.log = os.path.join(self.d, "serve.log")

    def mark(self, word):
        return [sys.executable, "-c", f"open({self.log!r},'a').write({word!r} + '\\n')"]

    def test_server_starts_before_its_rows_and_stops_after(self):
        models = self.serve_models(self.mark("start"), self.mark("stop"))
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", models, self.ex, harness="pi", model_keys=["fm", "fm2"], registry={"pi": adapter})
        RUN.run_bench("model", entries, 2, 1, self.out, task_names=["t3", "t2"], timeout=60, ex=self.ex)
        with open(self.log) as f:
            events = f.read().split()
        self.assertEqual(events, ["start", "stop", "start2", "stop2"])
        rows = self.rows()
        self.assertEqual(len(rows), 8)
        # each model's rows are one block: fm's four, then fm2's four
        self.assertEqual([r["model"] for r in rows], ["fm"] * 4 + ["fm2"] * 4)

    def test_a_failed_start_stops_the_bench_by_name(self):
        models = self.serve_models([sys.executable, "-c", "import sys; sys.stderr.write('no memory'); sys.exit(2)"])
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", {"fm": models["fm"]}, self.ex, harness="pi", model_keys=["fm"], registry={"pi": adapter})
        with self.assertRaises(C.PBError) as caught:
            RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        self.assertEqual(caught.exception.name, "serve-failed")
        self.assertIn("no memory", str(caught.exception))
        self.assertEqual(self.calls(), 0)

    def test_a_failing_stop_halts_before_the_next_server_and_a_missing_stop_is_refused(self):
        models = self.serve_models(self.mark("start"), [sys.executable, "-c", "import sys; sys.stderr.write('stuck'); sys.exit(3)"])
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", models, self.ex, harness="pi", model_keys=["fm", "fm2"], registry={"pi": adapter})
        with self.assertRaises(C.PBError) as caught:
            RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        self.assertEqual(caught.exception.name, "serve-failed")
        self.assertIn("stuck", str(caught.exception))
        with open(self.log) as f:
            self.assertNotIn("start2", f.read())
        no_stop = {"fm": dict(MODELS["fm"], serve={"start": self.mark("a")}), "fm2": dict(MODELS["fm"], serve={"start": self.mark("b")})}
        entries = RUN.build_entries("model", no_stop, self.ex, harness="pi", model_keys=["fm", "fm2"], registry={"pi": adapter})
        with self.assertRaises(C.PBError) as caught:
            RUN.run_bench("model", entries, 1, 1, os.path.join(self.d, "r2"), task_names=["t3"], timeout=60, ex=self.ex)
        self.assertEqual(caught.exception.name, "serve-stop-missing")

    def test_a_failed_start_still_runs_stop(self):
        m = dict(MODELS["fm"], serve={"start": [sys.executable, "-c", "import sys; sys.exit(1)"], "stop": self.mark("stop")})
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", {"fm": m}, self.ex, harness="pi", model_keys=["fm"], registry={"pi": adapter})
        with self.assertRaises(C.PBError):
            RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        with open(self.log) as f:
            self.assertEqual(f.read().split(), ["stop"])

    def test_resume_runs_only_missing_rows_and_rows_are_marked_served(self):
        models = {"fm": dict(MODELS["fm"], serve={"start": self.mark("start"), "stop": self.mark("stop")})}
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", models, self.ex, harness="pi", model_keys=["fm"], registry={"pi": adapter})
        RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3", "t2"], timeout=60, ex=self.ex)
        self.assertTrue(all(r.get("served") for r in self.rows()))
        RUN.run_bench("model", entries, 2, 1, self.out, task_names=["t3", "t2"], timeout=60, ex=self.ex)
        rows = self.rows()
        self.assertEqual(len(rows), 4)
        self.assertEqual([r["task"] for r in rows if r["rep"] == 1], ["t2", "t3"], "the second repeat runs the tasks in reverse")
        RUN.run_bench("model", entries, 2, 1, self.out, task_names=["t3", "t2"], timeout=60, ex=self.ex)
        with open(self.log) as f:
            self.assertEqual(f.read().split(), ["start", "stop", "start", "stop"], "a finished block starts no server")

    def test_a_signal_during_a_block_stops_the_server(self):
        stopper = os.path.join(self.d, "stopped")
        runner = os.path.join(self.d, "run_signal.py")
        with open(runner, "w") as f:
            f.write(f"""import os, sys, types
sys.path.insert(0, {REPO!r})
from paretobench import runner as RUN
SLOW = {SLOW_SCRIPT!r}
open({self.d!r} + '/slow.py', 'w').write(SLOW)
a = types.SimpleNamespace(name='pi', family='fake', validate=lambda m, ex: None, version=lambda ex: 'v',
    setup_lane=lambda *x: {{}}, after_run=lambda lane: None,
    build_command=lambda ex, m, prompt, lane, model_patch=None, extra_patches=(): ([sys.executable, {self.d!r} + '/slow.py', {self.d!r} + '/pid'], {{}}),
    parse=lambda rc, out, err, scrub: (dict(i=1, cr=0, cw=0, o=1, reasoning=0, turns=1, tools=0), 'ok'))
models = {{'fm': {{'harnesses': ['pi'], 'pi': ['--model', 'x'], 'rates': {{'i': 0, 'cr': 0, 'cw': 0, 'o': 0}},
           'serve': {{'start': [sys.executable, '-c', 'pass'], 'stop': [sys.executable, '-c', "open({stopper!r}, 'w').write('x')"]}}}}}}
ex = {{'pi_bin': '', 'dsh_bin': '', 'claude_bin': '', 'steak_pi_package': '', 'steak_dsh_patch': '', 'pi_agent_dir': {self.d!r}}}
entries = RUN.build_entries('model', models, ex, harness='pi', model_keys=['fm'], registry={{'pi': a}})
RUN.run_bench('model', entries, 1, 1, {self.out!r}, task_names=['t3'], timeout=60, ex=ex)
""")
        p = subprocess.Popen([sys.executable, runner])
        pid_file = os.path.join(self.d, "pid")
        for _ in range(200):
            if os.path.exists(pid_file):
                break
            time.sleep(0.1)
        self.assertTrue(os.path.exists(pid_file), "the warm-up reached the slow harness")
        p.send_signal(signal.SIGTERM)
        p.wait(timeout=60)
        self.assertTrue(os.path.exists(stopper), "SIGTERM ran the active server's stop command")

    def test_block_order_alternates_between_runs_and_a_missing_stop_is_refused_before_anything_runs(self):
        models = self.serve_models(self.mark("start"), self.mark("stop"))
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", models, self.ex, harness="pi", model_keys=["fm", "fm2"], registry={"pi": adapter})
        RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        RUN.run_bench("model", entries, 2, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        with open(self.log) as f:
            self.assertEqual(f.read().split(), ["start", "stop", "start2", "stop2", "start2", "stop2", "start", "stop"])
        no_stop = {"fm": dict(MODELS["fm"], serve={"start": self.mark("a")}), "fm2": dict(MODELS["fm"], serve={"start": self.mark("b")})}
        mixed = dict(no_stop, hosted=dict(MODELS["fm"]))
        entries = RUN.build_entries("model", mixed, self.ex, harness="pi", model_keys=["hosted", "fm", "fm2"], registry={"pi": adapter})
        before = self.calls()
        with self.assertRaises(C.PBError) as caught:
            RUN.run_bench("model", entries, 1, 1, os.path.join(self.d, "r3"), task_names=["t3"], timeout=60, ex=self.ex)
        self.assertEqual(caught.exception.name, "serve-stop-missing")
        self.assertEqual(self.calls(), before, "refused before the hosted rows ran")

    def test_when_start_and_stop_both_fail_both_causes_are_named(self):
        m = dict(MODELS["fm"], serve={"start": [sys.executable, "-c", "import sys; sys.stderr.write('no memory'); sys.exit(1)"],
                                      "stop": [sys.executable, "-c", "import sys; sys.stderr.write('port held'); sys.exit(1)"]})
        adapter = fake_adapter(self.script, self.count_file)
        entries = RUN.build_entries("model", {"fm": m}, self.ex, harness="pi", model_keys=["fm"], registry={"pi": adapter})
        with self.assertRaises(C.PBError) as caught:
            RUN.run_bench("model", entries, 1, 1, self.out, task_names=["t3"], timeout=60, ex=self.ex)
        self.assertIn("no memory", str(caught.exception))
        self.assertIn("port held", str(caught.exception))

    def test_serve_block_is_validated(self):
        bad = dict(MODELS["fm"], serve={"start": "not a list"})
        with self.assertRaises(C.PBError):
            C.validate_models({"fm": bad})
        with self.assertRaises(C.PBError):
            C.validate_models({"fm": dict(MODELS["fm"], serve={"start": ["x"], "extra": 1})})
        for bad_serve in ({"start": [""]}, {"start": ["x"], "stop": []}, {"start": ["x"], "timeout": float("inf")}, {"start": ["x"], "timeout": True}):
            with self.assertRaises(C.PBError):
                C.validate_models({"fm": dict(MODELS["fm"], serve=bad_serve)})
        self.assertTrue(C.validate_models({"fm": dict(MODELS["fm"], serve={"start": ["x"], "stop": ["y"], "timeout": 30})}))

if __name__ == "__main__":
    unittest.main()
