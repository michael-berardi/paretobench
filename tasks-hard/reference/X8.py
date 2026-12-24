open("limiter.mjs", "w").write('''export function createLimiter({ concurrency = 1, perKey = Infinity } = {}) {
  let queue = [], active = 0, paused = false, stopped = null, order = 0, planned = false, waiters = [];
  const keys = new Map();
  const settle = () => { if (!queue.length && !active) { const w = waiters; waiters = []; w.forEach((r) => r()); } };
  const plan = () => { if (!planned) { planned = true; queueMicrotask(() => { planned = false; pump(); }); } };
  function pump() {
    while (!paused && active < concurrency) {
      const i = queue.findIndex((j) => j.key === undefined || (keys.get(j.key) ?? 0) < perKey);
      if (i < 0) break;
      start(queue.splice(i, 1)[0]);
    }
    settle();
  }
  function start(job) {
    active++;
    if (job.key !== undefined) keys.set(job.key, (keys.get(job.key) ?? 0) + 1);
    const ctl = new AbortController();
    let timer;
    const cancel = (reason) => { clearTimeout(timer); job.off(); job.reject(reason); ctl.abort(reason); };
    job.abort = () => cancel(job.signal.reason);
    if (job.timeout !== undefined && job.timeout !== Infinity) timer = setTimeout(() => {
      const e = new Error(`timed out after ${job.timeout} ms`); e.name = "TimeoutError"; cancel(e);
    }, job.timeout);
    const end = (how) => (v) => {
      clearTimeout(timer); job.off(); how(v); active--;
      if (job.key !== undefined) { const n = keys.get(job.key) - 1; n ? keys.set(job.key, n) : keys.delete(job.key); }
      plan(); settle();
    };
    let p;
    try { p = Promise.resolve(job.fn({ signal: ctl.signal })); } catch (e) { p = Promise.reject(e); }
    p.then(end(job.resolve), end(job.reject));
  }
  return {
    run(fn, { key, priority = 0, signal, timeout } = {}) {
      if (typeof fn !== "function") return Promise.reject(new TypeError("fn must be a function"));
      if (stopped) return Promise.reject(stopped.reason);
      if (signal?.aborted) return Promise.reject(signal.reason);
      return new Promise((resolve, reject) => {
        const job = { fn, key, priority, signal, timeout, resolve, reject, n: order++ };
        job.abort = () => { queue = queue.filter((j) => j !== job); job.off(); reject(signal.reason); settle(); };
        const heard = () => job.abort();
        job.off = () => signal?.removeEventListener("abort", heard);
        signal?.addEventListener("abort", heard);
        let i = queue.length;
        while (i > 0 && queue[i - 1].priority < priority) i--;
        queue.splice(i, 0, job);
        plan();
      });
    },
    get waiting() { return queue.length; },
    get active() { return active; },
    get concurrency() { return concurrency; },
    set concurrency(n) { concurrency = n; plan(); },
    pause() { paused = true; },
    resume() { paused = false; plan(); },
    idle() { return !queue.length && !active ? Promise.resolve() : new Promise((r) => waiters.push(r)); },
    stop(reason) { stopped = { reason }; const q = queue; queue = []; q.forEach((j) => { j.off(); j.reject(reason); }); settle(); },
  };
}
''')
