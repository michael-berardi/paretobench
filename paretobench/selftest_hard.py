"""Selftest of hard-v1, no model needed. For every task: the checker refuses the untouched files, accepts the reference
solution, refuses the obvious wrong one where there is one, and two generations of the files are the same."""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import time

from . import config as C
from .selftest_long import tree_digest

NEEDS = {"X8": ("node",), "X11": ("git",), "X12": ("git",)}


def missing_tools(tasks):
    """Programs the chosen tasks need and this machine lacks."""
    return sorted({t for task in tasks for t in NEEDS.get(task, ()) if not shutil.which(t)})


def run(task_set="hard-v1", out=print):
    td, t0, failures = C.tasks_dir(task_set), time.time(), 0
    tasks = C.validate_tasks(td)
    missing = missing_tools(tasks)
    if missing:
        raise C.PBError("tool-missing", f"task set {task_set} needs {', '.join(missing)} on PATH")
    spec = importlib.util.spec_from_file_location("pb_gen_fixture_hard", os.path.join(td, "gen_fixture.py"))
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)

    def trial(task, script=None):
        d = tempfile.mkdtemp(prefix="pb-selftest-hard-")
        try:
            gen.prepare(d, task)
            with open(os.path.join(d, "ans.txt"), "w"):
                pass
            if script:
                r = subprocess.run([sys.executable, "-B", os.path.join(td, "reference", script)], env=C.child_env(), cwd=d,
                                   capture_output=True, text=True, timeout=300)
                if r.returncode != 0:
                    return False, f"{script} failed: {r.stderr.strip()[-300:]}"
            r = subprocess.run([sys.executable, "-B", os.path.join(td, "checks", "check.py"), task, "ans.txt"], env=C.child_env(),
                               cwd=d, capture_output=True, text=True, timeout=900)
            return r.stdout.strip() == "true", r.stderr.strip()[:300]
        finally:
            shutil.rmtree(d, ignore_errors=True)

    for task in tasks:
        problems = []
        a, b = tempfile.mkdtemp(prefix="pb-det-a-"), tempfile.mkdtemp(prefix="pb-det-b-")
        try:
            gen.prepare(a, task)
            gen.prepare(b, task)
            for d in (a, b):  # git writes the time of the checkout into its index; the commits are what counts
                shutil.rmtree(os.path.join(d, ".git"), ignore_errors=True)
            if tree_digest(a) != tree_digest(b):
                problems.append("two generations differ")
        finally:
            shutil.rmtree(a, ignore_errors=True)
            shutil.rmtree(b, ignore_errors=True)
        if trial(task)[0]:
            problems.append("check passes on the untouched files")
        ok, why = trial(task, task + ".py")
        if not ok:
            problems.append(f"check fails after the reference: {why}")
        if os.path.isfile(os.path.join(td, "reference", task + "_wrong.py")) and trial(task, task + "_wrong.py")[0]:
            problems.append("check passes after the obvious wrong solution")
        failures += bool(problems)
        out(f"FAIL {task}: " + "; ".join(problems) if problems else f"PASS {task}")
    out(f"selftest [{task_set}]: {len(tasks) - failures}/{len(tasks)} passed in {time.time() - t0:.1f}s")
    return 1 if failures else 0
