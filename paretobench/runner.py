"""Shared runner for both benches. Ported from the steak-dsh bench run.py with the
same behaviour: fresh fixture per run, private per-process work dir removed on exit,
stop flag and child process-group kill, hard timeout, balanced order, warm-up per lane,
an arm whose every warm-up fails aborts with a named error, resume from existing rows,
rate-limit retries, raw event logs via PB_LOG_DIR with keys scrubbed, failures kept as
incorrect runs. One rate table per model is applied to every harness (cost is computed
by report, never by a harness). Keys are passed only via the child env.
"""
import atexit
import importlib.util
import json
import os
import queue
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
from concurrent.futures import ThreadPoolExecutor

from . import __version__
from . import config as C
from . import harnesses as H

WARM_PROMPT = "Reply with the single word ok."


def _die(name, msg):
    raise C.PBError(name, msg)


def build_entries(bench, models, ex, model=None, harness_names=None, harness=None,
                  model_keys=None, variants=None, registry=None):
    """Validate everything before anything runs. Returns a list of entry dicts."""
    get = (registry or {}).get if registry else H.get_adapter

    def adapter_for(name):
        a = get(name)
        if a is None:
            _die("unknown-harness", f"'{name}' (harnesses: {', '.join(H.ARM_MAP.values())})")
        return a

    variants = variants or {}
    entries = []
    if bench == "harness":
        if model not in models:
            _die("unknown-model", f"'{model}' not in models config (have: {', '.join(models)})")
        mcfg = models[model]
        names = list(harness_names)
        for vname, (base, _patch) in variants.items():
            if vname in names:
                _die("bad-variant", f"variant name '{vname}' collides with an existing harness")
            names.append(vname)
        for n in names:
            if n in variants:
                base, patch = variants[n]
                if base not in ("dsh", "steak-dsh"):
                    _die("bad-variant", f"variant '{n}': patches are only supported on dsh and steak-dsh, not '{base}'")
                if not os.path.isfile(patch):
                    _die("variant-patch-missing", f"variant '{n}': {patch}")
                a = adapter_for(base)
                entries.append(dict(name=n, harness=n, base=base, model=model, mcfg=mcfg,
                                    adapter=a, extra_patches=(patch,)))
            else:
                if n not in mcfg.get("harnesses", []):
                    _die("harness-unavailable-for-model",
                         f"model '{model}' does not list harness '{n}' (has: {', '.join(mcfg.get('harnesses', []))})")
                a = adapter_for(n)
                entries.append(dict(name=n, harness=n, base=n, model=model, mcfg=mcfg,
                                    adapter=a, extra_patches=()))
    elif bench == "model":
        names = list(model_keys)
        for mk in names:
            if mk not in models:
                _die("unknown-model", f"'{mk}' not in models config (have: {', '.join(models)})")
            mcfg = models[mk]
            if harness not in mcfg.get("harnesses", []):
                _die("harness-unavailable-for-model",
                     f"model '{mk}' does not list harness '{harness}' (has: {', '.join(mcfg.get('harnesses', []))})")
            entries.append(dict(name=mk, harness=harness, base=harness, model=mk, mcfg=mcfg,
                                adapter=adapter_for(harness), extra_patches=()))
    else:
        _die("unknown-bench", f"'{bench}' (benches: harness, model)")
    if len(set(e["name"] for e in entries)) != len(entries):
        _die("duplicate-entry", "entry names must be unique")
    for e in entries:
        e["adapter"].validate(e["mcfg"], ex)
    return entries


def run_bench(bench, entries, reps, par, out_dir, task_names=None, timeout=None, ex=None, task_set=None,
              max_dollars=None):
    """Run the bench. entries come from build_entries. Rows go to <out_dir>/rows.jsonl.
    timeout: hard per-run seconds for every task; None means the task set's budgets.json, else 600."""
    ex = ex or C.resolve_executables()
    td = C.tasks_dir(task_set)
    if task_set == "hard-v1":
        from .selftest_hard import missing_tools
        missing = missing_tools(task_names or C.validate_tasks(td))
        if missing:
            _die("tool-missing", f"task set {task_set} needs {', '.join(missing)} on PATH")
    budgets = C.task_budgets(td)

    def budget(task):
        if timeout is not None:
            return timeout
        return budgets.get(task, budgets.get("default", C.DEFAULT_TIMEOUT))
    tasks = C.validate_tasks(td)
    tset = C.task_set_hash(td)
    names = list(task_names) if task_names else list(tasks)
    for t in names:
        if t not in tasks:
            _die("unknown-task", f"'{t}' not in {td}/tasks.json")

    # --- keys: read once, passed only via child env, scrubbed from every output ---
    key_vals = []
    for e in entries:
        e["key_env"] = e["key_val"] = None
        nk = getattr(e["adapter"], "needs_key", False)
        if callable(nk):  # an adapter that only sometimes needs the key (gauss: only with --api-key-env)
            nk = nk(e["mcfg"])
        if nk and not C.is_subscription(e["mcfg"]):
            ks = e["mcfg"]["key"]
            e["key_env"] = ks["env"]
            e["key_val"] = C.load_auth_key(ex["pi_agent_dir"], ks["auth"])
            key_vals.append(e["key_val"])

    def scrub(s):
        for v in key_vals:
            if v:
                s = s.replace(v, "***")
        return s

    # --- one private work dir per runner process, removed on exit (Steak Pi lanes
    # hold a copy of the auth store). Two concurrent runs never share fixtures. ---
    base = os.path.join(tempfile.gettempdir(), "paretobench")
    C.private_dir(base)
    work = tempfile.mkdtemp(prefix=f"run-{os.getpid()}-", dir=base)
    os.chmod(work, 0o700)
    live = set()
    lane_dirs = {}
    live_lock = threading.Lock()
    stopping = threading.Event()  # set first on a stop: no new child, no new fixture, no result row after it

    def cleanup():
        with live_lock:
            pids = list(live)
        for pid in pids:
            kill_tree(pid)
        if os.path.isdir(work):
            kill_tree(naming=work)
        shutil.rmtree(work, ignore_errors=True)

    # The stop command of the local model server that is up right now, if any: a signal or exit must not leave it running.
    active_stop = {"argv": None, "what": ""}

    def stop_active_server():
        argv, active_stop["argv"] = active_stop["argv"], None
        if argv:
            try:
                serve_command(argv, 120, active_stop["what"])
            except C.PBError as err:
                print(f"warning: {err}", file=sys.stderr, flush=True)

    def on_signal(signum, _frame):
        stopping.set()
        print(f"stopped by signal {signum}: killing {len(live)} child process group(s)", file=sys.stderr, flush=True)
        cleanup()
        stop_active_server()
        time.sleep(0.3)  # let worker threads observe the stop before the last sweep
        shutil.rmtree(work, ignore_errors=True)
        os._exit(128 + signum)

    atexit.register(cleanup)
    atexit.register(stop_active_server)
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)

    spec = importlib.util.spec_from_file_location("pb_gen_fixture", os.path.join(td, "gen_fixture.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    prepare = mod.prepare
    checker = os.path.join(td, "checks", "check.py")
    # a task set whose generator takes (dest, task) builds a per-task fixture (the long set does)
    import inspect
    per_task_fixture = len(inspect.signature(prepare).parameters) >= 2

    def fresh(entry_name, slot, task=None):
        if stopping.is_set():
            raise H.RunFail("runner stopped", "", "")
        # Each lane has its own parent folder: `ls ..` must not lead to the work of another agent on the same task.
        with live_lock:
            lane = lane_dirs.setdefault((entry_name, slot), os.path.join(work, "w" + secrets.token_hex(6)))
        if os.path.isdir(lane):
            kill_tree(naming=lane)  # what the last agent left running here, now that its work is checked
        shutil.rmtree(lane, ignore_errors=True)
        d = os.path.join(lane, "project")
        if per_task_fixture:
            prepare(d, task)
        else:
            prepare(d)
        return d

    # --- generated dsh model patch per model (two rows) ---
    patch_files = {}
    for e in entries:
        if e["adapter"].family == "dsh" and e["model"] not in patch_files:
            dsh_cfg = e["mcfg"]["dsh"]
            pf = os.path.join(work, "patches", f"model-{e['model']}.yml")
            os.makedirs(os.path.dirname(pf), exist_ok=True)
            sel = {"provider": dsh_cfg["provider"], "model": dsh_cfg["model"]}
            if dsh_cfg.get("reasoningEffort"):
                sel["reasoningEffort"] = dsh_cfg["reasoningEffort"]
            patch = [] if C.is_subscription(e["mcfg"]) else [
                {"id": "llm-pi-ai", "name": "@deepseek-ai/dsh-llm-pi-ai",
                 "config": {"providers": {dsh_cfg["provider"]: dsh_cfg["route"]}}}]
            patch.append({"id": "agent-default-model", "name": "@deepseek-ai/dsh-agent-default-model", "config": sel})
            with open(pf, "w") as f:
                f.write(C.to_yaml(patch))
            patch_files[e["model"]] = pf

    # --- harness versions (no model calls) ---
    versions = {}
    for e in entries:
        if e["base"] not in versions:
            try:
                versions[e["base"]] = e["adapter"].version(ex)
            except C.PBError:
                raise
            except Exception as err:
                _die("harness-version-failed", f"harness '{e['base']}': {err!r}")

    # --- child process helper: the hard timeout ends the agent and everything it started ---
    def child(cmd, cwd, env, tmo):
        with live_lock:  # spawn and register under one lock, so a stop sees every child that exists
            if stopping.is_set():
                raise H.RunFail("runner stopped", "", "")
            p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 text=True, start_new_session=True)
            live.add(p.pid)
        try:
            try:
                out, err = p.communicate(timeout=tmo)
            except subprocess.TimeoutExpired:
                kill_tree(p.pid)
                out, err = p.communicate()
                raise H.RunFail(f"timeout after {tmo}s", out or "", err or "")
        finally:
            with live_lock:
                live.discard(p.pid)
        return p.returncode, out, err

    # PB_LOG_DIR=<dir> keeps each run's raw event stream (keys scrubbed) as
    # <entry>-<task>-<rep>.jsonl for analysis, and the files of a failed run in failed/.
    log_dir = os.environ.get("PB_LOG_DIR")
    if log_dir:
        C.log_keep()  # refuse a bad retention bound before any model call
    last_log = {}

    def keep_log(entry_name, slot, out, err):
        if log_dir:
            last_log[(entry_name, slot)] = scrub(out or "") + (
                "\n#stderr\n" + scrub(err or "")[-4000:] if err else "")

    def run_entry(e, slot, cwd, prompt, tmo):
        a = e["adapter"]
        lane = a.setup_lane(ex, e["mcfg"], work, slot, e["name"])
        cmd, env_extra = a.build_command(ex, e["mcfg"], prompt, lane,
                                         model_patch=patch_files.get(e["model"]),
                                         extra_patches=e["extra_patches"])
        env = C.child_env(env_extra)
        if e["key_env"]:
            env[e["key_env"]] = e["key_val"]
        try:
            rc, out, err = child(cmd, cwd, env, tmo)
        except H.RunFail as fail:
            # A run killed at the hard timeout is the one whose event stream matters most: keep what it wrote.
            keep_log(e["name"], slot, getattr(fail, "out", ""), getattr(fail, "err", "") or str(fail))
            raise
        finally:
            a.after_run(lane)
        keep_log(e["name"], slot, out, err)
        return a.parse(rc, out, err, scrub)

    def rate_limited(blob):
        return bool(re.search(r"(?<!\d)429(?!\d)", blob)) or "RATE_LIMIT" in blob

    def invoke(e, slot, prompt, task=None, tmo=C.DEFAULT_TIMEOUT):
        """One attempt per fresh fixture, with rate-limit retries (30 s, then 90 s; at most 2).
        Returns (u, text, err, retries, cwd)."""
        retries = 0
        while True:
            cwd = fresh(e["name"], slot, task)
            try:
                u, text = run_entry(e, slot, cwd, prompt, tmo)
                return u, text, "", retries, cwd
            except Exception as err:
                blob = scrub(str(err) + getattr(err, "out", "")[-4000:] + getattr(err, "err", "")[-4000:])
                if retries < 2 and rate_limited(blob):
                    time.sleep(30 if retries == 0 else 90)
                    retries += 1
                    continue
                partial = getattr(e["adapter"], "partial", None)
                u = partial(getattr(err, "out", "") or "") if partial else {}
                return u, "", scrub(repr(err))[:200], retries, cwd

    out_dir = os.path.abspath(os.path.expanduser(out_dir))
    C.private_dir(out_dir)
    out_path = os.path.join(out_dir, "rows.jsonl")
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                aname = r.get("arm")
                ename = H.ARM_MAP.get(aname, aname) if aname else r.get("harness")
                done.add((ename, r.get("model"), r["task"], r["rep"]))

    entry_list = list(entries)
    # A model with a "serve" block (a local model server) is brought up before its rows and stopped after them, and
    # models that need different servers cannot interleave: one machine holds one model server at a time. Its rows run
    # as a block, still in a balanced order of tasks within the block; entries with no serve block keep the
    # interleaved order (a hosted route is always up).
    served = [e for e in entry_list if e["mcfg"].get("serve")]
    unserved = [e for e in entry_list if not e["mcfg"].get("serve")]
    jobs = []
    for rep in range(reps):
        for ti, t in enumerate(names):
            order = unserved[(rep + ti) % len(unserved):] + unserved[:(rep + ti) % len(unserved)] if unserved else []
            for e in order:
                if (e["name"], e["model"], t, rep) not in done:
                    jobs.append((rep, t, e))
    # One block per served model (every harness on that model shares its server), in which the model's entries
    # interleave as hosted ones do and the task order alternates between repeats.
    by_model = {}
    for e in served:
        by_model.setdefault(e["model"], []).append(e)
    served_blocks = []
    for model_key, group in by_model.items():
        block = []
        for rep in range(reps):
            for ti, t in enumerate(names if rep % 2 == 0 else list(reversed(names))):
                order = group[(rep + ti) % len(group):] + group[:(rep + ti) % len(group)]
                block += [(rep, t, e) for e in order if (e["name"], e["model"], t, rep) not in done]
        if block:
            served_blocks.append((model_key, group, block))
    # Refused before anything runs: two served models where one cannot be stopped would hold the machine together.
    if len(served_blocks) > 1 and not all(group[0]["mcfg"]["serve"].get("stop") for _, group, _ in served_blocks):
        _die("serve-stop-missing", "more than one served model in this run, and at least one has no serve.stop: "
                                   "its server would still hold the machine when the next one starts")
    # The order of the served blocks alternates between runs of this results dir (a counter kept beside rows.jsonl),
    # so no served model is always first or always last.
    if len(served_blocks) > 1:
        counter = os.path.join(out_dir, "served-runs")
        try:
            with open(counter) as f:
                runs = int(f.read().strip() or 0)
        except (OSError, ValueError):
            runs = 0
        if runs % 2:
            served_blocks.reverse()
        with open(counter, "w") as f:
            f.write(f"{runs + 1}\n")
        print(f"served model order (run {runs + 1}): {', '.join(m for m, _, _ in served_blocks)}", flush=True)
    if not jobs and not served_blocks:
        print(f"nothing to do: all {len(done)} requested rows already in {out_path}", flush=True)
        return out_path

    lock = threading.Lock()
    spent = {"dollars": 0.0, "told": False}
    if max_dollars is not None and os.path.exists(out_path):  # the cap counts what this results dir has already cost
        rates_of = {e["model"]: e["mcfg"]["rates"] for e in entry_list}
        with open(out_path) as f:
            spent["dollars"] = sum(C.cost(r, rates_of[r["model"]]) for r in map(json.loads, filter(str.strip, f)) if r.get("model") in rates_of)
    chk_timeout = 120 if (task_set or C.DEFAULT_TASK_SET) == C.DEFAULT_TASK_SET else 900  # long checkers run suites and mutants

    def one(rep, task, e, slot):
        if stopping.is_set():
            return
        if max_dollars is not None and spent["dollars"] >= max_dollars:
            with lock:
                if not spent["told"]:
                    print(f"budget reached: ${spent['dollars']:.4f} of ${max_dollars:g}; the remaining runs are left out", file=sys.stderr, flush=True)
                spent["told"] = True
            return
        t0 = time.time()
        u, text, err, retries, d = invoke(e, slot, tasks[task], task, budget(task))
        if stopping.is_set():
            return  # a run cut short by a stop is not a result: it is run again on resume
        with open(os.path.join(d, "ans.txt"), "w") as f:
            f.write(text)
        if log_dir and (e["name"], slot) in last_log:
            C.private_dir(log_dir)
            C.write_private(os.path.join(log_dir, f"{e['name']}-{task}-{rep}.jsonl"),
                            last_log.pop((e["name"], slot)))
            C.prune_logs(log_dir)
        chk_err, chk = "", False
        try:
            c = subprocess.run([sys.executable, checker, task, "ans.txt"], env=C.child_env(), cwd=d,
                               capture_output=True, text=True, timeout=chk_timeout)
            chk = c.stdout.strip() == "true"
            if not chk:
                chk_err = scrub(c.stderr.strip())[:200]
        except Exception as err:
            chk_err = scrub(repr(err))[:200]
        if log_dir and not (chk and not err):
            # What a failed run left behind says more than its reason. Kept for the newest run of the same name only.
            kept = os.path.join(log_dir, "failed", f"{e['name']}-{task}-{rep}")
            shutil.rmtree(kept, ignore_errors=True)
            C.private_dir(os.path.dirname(kept))
            try:
                shutil.copytree(d, kept, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
            except (OSError, shutil.Error):
                pass  # sockets and the like
        row = dict(arm=e["name"], bench=bench, harness=e["harness"], model=e["model"],
                   task=task, rep=rep, ok=(not err and chk),
                   sec=round(time.time() - t0, 1),
                   i=u.get("i", 0), cr=u.get("cr", 0), cw=u.get("cw", 0), cw1h=u.get("cw1h", 0), o=u.get("o", 0),
                   reasoning=u.get("reasoning", 0), turns=u.get("turns", 0), tools=u.get("tools", 0),
                   err=err, chk_err=chk_err, retries=retries,
                   harness_version=versions.get(e["base"], ""), pb_version=__version__,
                   task_set=tset, ts=round(time.time()))
        if bench == "harness" and e["base"] != e["name"]:
            row["variant_of"] = e["base"]
        if err and not row["o"]:
            row["no_usage"] = True  # the harness ended without telling what it had used: this run is no free one
        if e["mcfg"].get("serve"):
            row["served"] = True  # ran in a local-server block: its time is not interleaved with other arms
        with lock:
            if stopping.is_set():
                return
            with C.private_open(out_path, append=True) as f:
                f.write(json.dumps(row) + "\n")
                f.flush()
            spent["dollars"] += C.cost(row, e["mcfg"]["rates"])
            print(json.dumps(row), flush=True)

    slots = {e["name"]: queue.Queue() for e in entry_list}
    for e in entry_list:
        for k in range(par):
            slots[e["name"]].put(k)

    def job(x):
        rep, task, e = x
        k = slots[e["name"]].get()
        try:
            one(rep, task, e, k)
        finally:
            slots[e["name"]].put(k)

    locks = os.path.join(base, "task-locks") if task_set == "hard-v1" else None

    def run_jobs(todo, workers):
        """Runs the jobs in their order. In the hard set no task runs twice at the same time, in this process or another one: the text of
        the task is on the command line of every agent, so `pkill -f server.py` in one run would end the agents of the others."""
        if not locks:
            with ThreadPoolExecutor(workers) as pool:
                list(pool.map(job, todo))
            return
        C.private_dir(locks)
        todo, free, failed = list(todo), {n: q.qsize() for n, q in slots.items()}, []
        ready = threading.Condition()

        def take():
            """The first job that has a free lane and whose task nobody runs, with the lock on that task."""
            tried = set()
            for x in todo:
                if free[x[2]["name"]] and x[1] not in tried:
                    tried.add(x[1])
                    held = task_lock(os.path.join(locks, x[1]))
                    if held is not None:
                        todo.remove(x)
                        free[x[2]["name"]] -= 1
                        return x, held
            return None

        def work_off():
            while True:
                with ready:
                    while True:
                        if not todo or failed or stopping.is_set():
                            return
                        got = take()
                        if got:
                            break
                        ready.wait(1)  # another process may give a task back without telling
                x, held = got
                try:
                    job(x)
                except BaseException as err:
                    failed.append(err)
                    raise
                finally:
                    held.close()
                    with ready:
                        free[x[2]["name"]] += 1
                        ready.notify_all()

        with ThreadPoolExecutor(workers) as pool:
            for f in [pool.submit(work_off) for _ in range(workers)]:
                f.result()

    def warm(x):
        e, k = x
        _, _, err, _, _ = invoke(e, k, WARM_PROMPT)
        if err:
            print(f"warm-up failed for {e['name']} lane {k}: {err}", file=sys.stderr, flush=True)
        return e["name"], err

    def warm_and_check(group):
        with ThreadPoolExecutor(par * len(group)) as pool:
            warmed = list(pool.map(warm, [(e, k) for e in group for k in range(par)]))
        # An arm that cannot answer one trivial request is misconfigured: stop before it
        # fills the results with failures.
        for e in group:
            errs = [err for n, err in warmed if n == e["name"]]
            if errs and all(errs):
                _die("arm-cannot-run", f"every warm-up of arm '{e['name']}' failed: {errs[0]}")

    if jobs:
        group = [e for e in unserved if any(j[2] is e for j in jobs)]
        warm_and_check(group)
        run_jobs(jobs, par * len(group))
    for model_key, group, block in served_blocks:
        sv = group[0]["mcfg"]["serve"]
        what = f"the server for model '{model_key}'"
        if sv.get("stop"):
            active_stop.update(argv=sv["stop"], what=f"stop {what}")
        failure = None
        try:
            serve_command(sv["start"], sv.get("timeout", 600), f"start {what}", live=live, live_lock=live_lock)
            warm_and_check(group)
            run_jobs(block, par * len(group))
        except C.PBError as err:
            failure = err
            raise
        finally:
            argv = active_stop["argv"]
            active_stop["argv"] = None
            if argv:
                # A server that will not stop must not have the next one started on top of it. When the block had
                # already failed, both causes are named.
                try:
                    serve_command(argv, 120, f"stop {what}")
                except C.PBError as stop_err:
                    if failure is None:
                        raise
                    raise C.PBError(failure.name, f"{failure}; then {stop_err}") from failure
    return out_path


def task_lock(path):
    """An open file that holds the lock on this task, or None while another run has it. The system frees it with the process."""
    f = open(path, "a")
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def kill_tree(root=None, naming=None):
    """End what an agent started: every process below `root`, and every process whose command line names the folder `naming`.
    Agents give each shell command a process group of its own, so ending the agent's group leaves a hung command running."""
    try:
        listing = subprocess.run(["ps", "-axo", "pid=,ppid=,command="], capture_output=True, text=True, errors="replace", timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        listing = ""
    below, names = {}, []
    for line in listing.splitlines():
        part = line.split(None, 2)
        if len(part) < 2:
            continue
        below.setdefault(int(part[1]), []).append(int(part[0]))
        if naming and len(part) > 2 and naming in part[2]:
            names.append(int(part[0]))
    found, queue = [], ([root] if root else []) + names
    while queue:
        pid = queue.pop()
        if pid not in found and pid not in (0, 1, os.getpid()):
            found.append(pid)
            queue += below.get(pid, [])
    if root:
        try:
            os.killpg(root, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    for pid in found:
        try:
            os.kill(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass


def serve_command(argv, timeout, what, live=None, live_lock=None):
    """Run a model's serve start/stop command; a failure stops the bench with a named error (its last output kept).
    With `live`, the command's process group is registered there while it runs, so a signal kills it too."""
    try:
        p = subprocess.Popen(argv, env=C.child_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        if live is not None:
            with live_lock:
                live.add(p.pid)
        try:
            out, err = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.communicate()
            raise
        finally:
            if live is not None:
                with live_lock:
                    live.discard(p.pid)
        p = types.SimpleNamespace(returncode=p.returncode, stdout=out, stderr=err)
    except FileNotFoundError:
        _die("serve-failed", f"{what}: command not found: {argv[0]}")
    except OSError as err:
        _die("serve-failed", f"{what}: cannot run {argv[0]!r}: {err}")
    except subprocess.TimeoutExpired:
        _die("serve-failed", f"{what}: did not finish within {timeout}s")
    if p.returncode != 0:
        tail = (p.stderr or p.stdout or "").strip().splitlines()[-3:]
        _die("serve-failed", f"{what}: exit {p.returncode}: {' | '.join(tail) or 'no output'}")
    print(f"{what}: ok", flush=True)
