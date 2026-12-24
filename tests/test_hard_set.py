import contextlib
import io
import json
import os
import random
import tempfile
import unittest
from unittest import mock

from paretobench import cli
from paretobench import config as C
from paretobench import harnesses as H
from paretobench import report as R
from paretobench import runner as RUN
from paretobench import selftest_hard as SH
from paretobench import stats as ST

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAID = {"key": {"auth": "x", "env": "X"}, "rates": {"i": 1e-6, "cr": 0, "cw": 0, "o": 0}}


def row(task, rep, ok, i=100, err=""):
    return dict(task=task, rep=rep, ok=ok, i=i, cr=0, cw=0, o=0, sec=1.0, turns=1, err=err)


class TestHardSet(unittest.TestCase):
    def test_found_beside_the_short_set(self):
        d = C.tasks_dir("hard-v1")
        self.assertEqual(d, os.path.join(REPO, "tasks-hard"))
        self.assertEqual(list(C.validate_tasks(d)), [f"X{i}" for i in range(1, 16)])

    def test_hash_covers_the_parts(self):
        d = C.tasks_dir("hard-v1")
        before = C.task_set_hash(d)
        real = open

        def changed(path, *a, **k):
            if str(path).endswith(os.path.join("parts", "X9", "match.py")):
                return io.BytesIO(b"other")
            return real(path, *a, **k)
        with mock.patch("builtins.open", changed):
            self.assertNotEqual(C.task_set_hash(d), before)

    def test_quick_selftest(self):
        quick = {k: v for k, v in C.validate_tasks(C.tasks_dir("hard-v1")).items() if k in ("X2", "X4", "X6", "X10", "X13", "X14", "X15")}
        out = []
        with mock.patch.object(C, "validate_tasks", return_value=quick):
            self.assertEqual(SH.run(out=out.append), 0, out)

    def test_missing_program_is_named(self):
        with mock.patch.object(SH.shutil, "which", return_value=None):
            with self.assertRaises(C.PBError) as e:
                SH.run()
        self.assertEqual(e.exception.name, "tool-missing")
        self.assertIn("node", str(e.exception))


class Overlap:
    """A harness whose runs note when each task starts and ends."""
    name = family = "pi"

    def __init__(self, log):
        self.log = log

    def validate(self, *a): pass
    def version(self, ex): return "fake"
    def setup_lane(self, *a): return {}
    def after_run(self, lane): pass

    def build_command(self, ex, mcfg, prompt, lane, model_patch=None, extra_patches=()):
        task = prompt[:14].encode().hex()
        return ["/bin/sh", "-c", f"echo + {task} >> {self.log}; sleep 0.3; echo - {task} >> {self.log}"], {}

    def parse(self, rc, out, err, scrub):
        return H.empty_usage(), ""


class TestOneRunPerTask(unittest.TestCase):
    def test_a_task_never_runs_twice_at_once(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "log")
            m = {"harnesses": ["pi"], "pi": [], "rates": dict.fromkeys(C.TOKEN_KEYS, 0)}
            entries = [dict(name=n, harness="pi", base="pi", model="m", mcfg=m, adapter=Overlap(log), patches=(), extra_patches=()) for n in ("a", "b", "c")]
            with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(tempfile, "tempdir", d):  # not the locks of a real run
                RUN.run_bench("harness", entries, 2, 1, os.path.join(d, "out"), task_names=["X4", "X5", "X13"], ex={}, task_set="hard-v1")
            running, most = set(), 0
            warm = b"Reply with the".hex()
            with open(log) as f:
                lines = f.readlines()
            for line in lines:
                what, task = line.split()
                if task == warm:
                    continue
                if what == "+":
                    self.assertNotIn(task, running)
                    running.add(task)
                else:
                    running.discard(task)
                most = max(most, len(running))
            self.assertGreater(most, 1, "different tasks still run side by side")
            with open(os.path.join(d, "out", "rows.jsonl")) as f:
                self.assertEqual(len(f.readlines()), 18)

    def test_another_process_holds_the_task(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "X3")
            first = RUN.task_lock(path)
            self.assertIsNone(RUN.task_lock(path))
            first.close()
            RUN.task_lock(path).close()


class TestPaidRoutes(unittest.TestCase):
    def run_cli(self, *args, models):
        err = io.StringIO()
        with mock.patch.object(C, "load_models", return_value=models), mock.patch.object(cli.RUN, "build_entries", return_value=[]), \
                mock.patch.object(cli.RUN, "run_bench") as run, contextlib.redirect_stderr(err):
            return cli.main(list(args)), err.getvalue(), run

    def test_refused_without_a_cap(self):
        rc, err, run = self.run_cli("harness", "--model", "m", "--out", "x", models={"m": PAID})
        self.assertEqual(rc, 2)
        self.assertIn("paid-route", err)
        run.assert_not_called()
        self.assertEqual(self.run_cli("model", "--models", "a,m", "--out", "x", models={"a": {}, "m": PAID})[0], 2)

    def test_cap_and_plans(self):
        rc, _, run = self.run_cli("harness", "--model", "m", "--out", "x", "--max-dollars", "0.5", models={"m": PAID})
        self.assertEqual((rc, run.call_args.kwargs["max_dollars"]), (0, 0.5))
        login = {"rates": PAID["rates"]}
        flat = {"key": PAID["key"], "rates": dict.fromkeys(C.TOKEN_KEYS, 0)}
        for m in (login, flat):
            self.assertEqual(self.run_cli("harness", "--model", "m", "--out", "x", models={"m": m})[0], 0)
        self.assertEqual(self.run_cli("harness", "--model", "m", "--out", "x", "--max-dollars", "0", models={"m": login})[0], 2)


class TestChildEnvironment(unittest.TestCase):
    def test_an_agent_is_not_told_where_the_checkers_are(self):
        with mock.patch.dict(os.environ, {"PWD": REPO, "OLDPWD": REPO, "PB_LOG_DIR": REPO, "PARETOBENCH_TASKS": REPO, "KEEP": "1"}):
            env = C.child_env()
        self.assertEqual(env["KEEP"], "1")
        self.assertFalse({"PWD", "OLDPWD", "PB_LOG_DIR", "PARETOBENCH_TASKS"} & set(env))


class TestStatisticsPerTask(unittest.TestCase):
    def test_repeats_are_not_independent_evidence(self):
        """Ten repeats of three tasks must not give a narrower interval than one repeat."""
        def pairs(reps):
            return {(t, r): (row(t, r, True, a), row(t, r, True, 100)) for t, a in (("a", 50), ("b", 100), ("c", 190)) for r in range(reps)}
        f = C.total_input
        self.assertEqual(ST.boot_ratio(pairs(1), f, f, random.Random(1)), ST.boot_ratio(pairs(10), f, f, random.Random(1)))

    def test_flip_test(self):
        def pairs(diffs):
            return {(t, r): (row(t, r, r < a), row(t, r, r < b)) for t, (a, b) in enumerate(diffs) for r in range(3)}
        self.assertIsNone(ST.flip_test(pairs([(3, 3), (0, 0)])))
        self.assertEqual(ST.flip_test(pairs([(3, 0)])), 1.0)  # one task, however often repeated, proves nothing
        self.assertEqual(ST.flip_test(pairs([(3, 0)] * 6)), 2 / 64)
        self.assertEqual(ST.flip_test(pairs([(3, 0), (0, 3)])), 1.0)
        one = {(t, 0): (row(t, 0, t < 6), row(t, 0, t >= 6)) for t in range(7)}
        self.assertAlmostEqual(ST.flip_test(one), ST.sign_test(6, 1))

    def test_kinds_of_failure_and_separating_tasks(self):
        a = [row("x", 0, True), row("y", 0, False), row("z", 0, False, err="RunFail('timeout after 9s')")]
        b = [row("x", 0, True), row("y", 0, True), row("z", 0, False, err="RunFail('exit 1')")]
        self.assertEqual(ST.failure_kinds(a), {"wrong": 1, "error": 0, "timeout": 1})
        self.assertEqual(ST.failure_kinds(b), {"wrong": 0, "error": 1, "timeout": 0})
        self.assertEqual(ST.separating_tasks({"a": a, "b": b}), ["y"])

    def test_report_says_when_it_cannot_judge_ability(self):
        rows = [dict(row("t", 0, True), arm=a, model="m") for a in ("claude-code", "gauss")]
        text = R.render(R.summarize(rows, {"m": {"rates": PAID["rates"]}}), md=True)
        self.assertIn("it says nothing about ability", text)

    def test_model_gone_from_the_config_keeps_its_rates(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "summary.json"), "w") as f:
                json.dump({"groups": {"old": {"rates": dict.fromkeys(C.TOKEN_KEYS, 1), "note": "n"}}}, f)
            rows = [{"model": "old"}, {"model": "new"}]
            self.assertEqual(set(R.with_recorded_models(rows, {"new": {}}, d)), {"old", "new"})
            self.assertEqual(R.with_recorded_models(rows, {"new": {}}, os.path.join(d, "none")), {"new": {}})


class TestAdapters(unittest.TestCase):
    def test_claude_stream_counts_tools(self):
        a = H.get_adapter("claude-code")
        use = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1"}, {"type": "text"}]}}
        end = {"type": "result", "result": "hi", "num_turns": 2, "usage": {"input_tokens": 3, "output_tokens": 4}}
        out = "\n".join(json.dumps(x, separators=(",", ":")) for x in (use, use, end))
        u, text = a.parse(0, out, "", str)
        self.assertEqual((u["tools"], u["turns"], u["i"], text), (1, 2, 3, "hi"))
        with self.assertRaises(H.RunFail):
            a.parse(0, json.dumps({**end, "is_error": True}), "", str)

    def test_gauss_counts(self):
        g = H.get_adapter("gauss")
        u, _ = g.parse(0, json.dumps({"text": "x", "turns": 1, "requests": 4, "toolCalls": 3, "usage": {"input": 1, "cacheWrite1h": 7}}), "", str)
        self.assertEqual((u["turns"], u["tools"], u["cw1h"]), (4, 3, 7))
        u, _ = g.parse(0, json.dumps({"text": "x", "turns": 1, "usage": {}}), "", str)
        self.assertEqual((u["turns"], u["tools"]), (None, None))
        with self.assertRaises(H.RunFail):
            g.parse(0, json.dumps({"text": "", "stopReason": "max_turns", "usage": {}}), "", str)

    def test_agy_has_a_bare_home_and_reports_errors(self):
        a, g = H.get_adapter("agy"), H.get_adapter("gauss")
        with tempfile.TemporaryDirectory() as d:
            home, work = os.path.join(d, "me"), os.path.join(d, "work")
            token = os.path.join(home, a.TOKEN)
            os.makedirs(os.path.dirname(token))
            with open(token, "w") as f:
                f.write("t")
            with open(os.path.join(home, ".gemini", "GEMINI.md"), "w") as f:
                f.write("personal")
            m = {"agy": ["--model", "x"], "gauss": ["--provider", "agy", "--model", "x"]}
            with mock.patch.dict(os.environ, {"HOME": home}):
                lane = a.setup_lane({}, m, work, 0, "agy")
                argv, env = a.build_command({"agy_bin": "agy"}, m, "do", lane)
                glane = g.setup_lane({}, m, work, 0, "gauss")
            self.assertEqual(g.build_command({"gauss_bin": "g"}, m, "do", glane)[1], {"HOME": glane["home"]})
            self.assertEqual(env["HOME"], lane["home"])
            self.assertEqual([n for _, _, fs in os.walk(lane["home"]) for n in fs], ["antigravity-oauth-token"])
            self.assertEqual(argv[-2:], ["-p", "do"])
        u, text = a.parse(0, json.dumps({"status": "SUCCESS", "response": "ok", "num_turns": 2,
                                         "usage": {"input_tokens": 10, "cache_read_tokens": 4, "output_tokens": 5, "thinking_tokens": 2}}), "", str)
        self.assertEqual((u["i"], u["cr"], u["o"], text), (6, 4, 5, "ok"))
        with self.assertRaisesRegex(H.RunFail, "limit"):
            a.parse(0, json.dumps({"status": "ERROR", "error": "limit reached"}), "", str)


if __name__ == "__main__":
    unittest.main()
