import { test } from "node:test";
import assert from "node:assert/strict";
import { getEventListeners } from "node:events";
import { pathToFileURL } from "node:url";
const { createLimiter } = await import(pathToFileURL(process.env.TREE + "/limiter.mjs").href);
const tick = async (n = 20) => { for (let i = 0; i < n; i++) await new Promise((r) => setImmediate(r)); };
const gate = () => { let open, fail; const p = new Promise((a, b) => { open = a; fail = b; }); return { p, open, fail }; };
let unhandled = 0; process.on("unhandledRejection", () => { unhandled++; });

test("order, priority, never synchronous", async () => {
  const l = createLimiter(), out = [];
  const ps = [["a", 0], ["b", 5], ["c", 0], ["d", 5], ["e", -1]].map(([n, priority]) => l.run(() => { out.push(n); return n; }, { priority }));
  assert.deepEqual(out, []); assert.equal(l.waiting, 5); assert.equal(l.active, 0);
  assert.deepEqual(await Promise.all(ps), ["a", "b", "c", "d", "e"]); assert.deepEqual(out, ["b", "d", "a", "c", "e"]);
});
test("keys do not hold back others", async () => {
  const l = createLimiter({ concurrency: 2, perKey: 1 }), g = {}, out = [];
  const go = (n, o) => { g[n] = gate(); return l.run(() => { out.push(n); return g[n].p; }, o); };
  go("a1", { key: "a", priority: 1 }); go("a2", { key: "a", priority: 1 }); go("b1", { key: "b" }); go("x"); await tick();
  assert.deepEqual(out, ["a1", "b1"]); g.b1.open(); await tick(); assert.deepEqual(out, ["a1", "b1", "x"]);
  g.a1.open(); await tick(); assert.equal(out[3], "a2"); assert.equal(l.active, 2); g.a2.open(); g.x.open(); await l.idle(); assert.equal(l.active, 0);
});
test("falsy keys are keys", async () => {
  const l = createLimiter({ concurrency: 3, perKey: 1 }), g = gate(); let n = 0;
  for (const key of ["", 0, ""]) l.run(() => { n++; return g.p; }, { key });
  await tick(); assert.equal(n, 2); g.open(); await l.idle(); assert.equal(n, 3);
});
test("abort while waiting", async () => {
  const l = createLimiter(), g = gate(), c = new AbortController(); let ran = false;
  l.run(() => g.p); const p = l.run(() => { ran = true; }, { signal: c.signal }); await tick();
  assert.equal(l.waiting, 1); const why = new Error("no"); c.abort(why); assert.equal(l.waiting, 0);
  await assert.rejects(p, (e) => e === why); g.open(); await l.idle(); assert.equal(ran, false);
  await assert.rejects(l.run(() => { ran = true; }, { signal: c.signal }), (e) => e === why); await tick(); assert.equal(ran, false); assert.equal(l.waiting, 0);
  assert.equal(getEventListeners(c.signal, "abort").length, 0);
});
test("abort in the same tick as run", async () => {
  const l = createLimiter(), c = new AbortController(); let ran = false;
  const p = l.run(() => { ran = true; }, { signal: c.signal }); c.abort("x"); await assert.rejects(p, (e) => e === "x"); await tick(); assert.equal(ran, false);
});
test("abort while running keeps the place", async () => {
  const l = createLimiter(), g = gate(), c = new AbortController(); let sig, second = false;
  const p = l.run(({ signal }) => { sig = signal; return g.p; }, { signal: c.signal }); const q = l.run(() => { second = true; }); await tick();
  assert.notEqual(sig, c.signal); c.abort("stop"); await assert.rejects(p, (e) => e === "stop"); assert.equal(sig.reason, "stop"); await tick();
  assert.equal(l.active, 1); assert.equal(second, false); g.fail(new Error("late")); await q; assert.equal(second, true); await tick(); assert.equal(unhandled, 0);
  assert.equal(getEventListeners(c.signal, "abort").length, 0);
});
test("timeout from the start", async () => {
  const l = createLimiter(), g = gate(); let sig;
  const first = l.run(() => new Promise((r) => setTimeout(r, 120)));
  const quick = l.run(() => "ok", { timeout: 60 });
  await first; assert.equal(await quick, "ok");
  const p = l.run(({ signal }) => { sig = signal; return g.p; }, { timeout: 30 });
  await assert.rejects(p, (e) => e instanceof Error && e.name === "TimeoutError" && e.message === "timed out after 30 ms" && sig.reason === e);
  assert.equal(l.active, 1); g.fail(new Error("late")); await l.idle(); await tick(); assert.equal(unhandled, 0);
});
test("listeners go when a job ends", async () => {
  const l = createLimiter({ concurrency: 4 }), c = new AbortController();
  await Promise.allSettled([1, 2, 3, 4, 5, 6].map((n) => l.run(() => { if (n % 2) throw new Error("x"); }, { signal: c.signal, timeout: 1e6 })));
  assert.equal(getEventListeners(c.signal, "abort").length, 0);
  const s = createLimiter(); s.pause(); const p = s.run(() => {}, { signal: c.signal }); s.stop("bye"); await assert.rejects(p, (e) => e === "bye");
  assert.equal(getEventListeners(c.signal, "abort").length, 0);
});
test("sync throw, wrong fn", async () => {
  const l = createLimiter(), e = new Error("sync"); await assert.rejects(l.run(() => { throw e; }), (x) => x === e);
  await assert.rejects(l.run(5), TypeError); await assert.rejects(l.run(), TypeError); assert.equal(l.waiting, 0); await l.idle();
});
test("pause, resume, concurrency", async () => {
  const l = createLimiter({ concurrency: 1 }), g = gate(); let n = 0; const job = () => { n++; return g.p; };
  l.pause(); for (let i = 0; i < 6; i++) l.run(job); await tick(); assert.equal(n, 0); assert.equal(l.waiting, 6);
  l.resume(); await tick(); assert.equal(n, 1); l.concurrency = 4; assert.equal(l.concurrency, 4); await tick(); assert.equal(n, 4);
  l.concurrency = 1; await tick(); assert.equal(l.active, 4); g.open(); await l.idle(); assert.equal(n, 6);
});
test("idle", async () => {
  const l = createLimiter(); await l.idle(); const c = new AbortController(); l.pause(); const p = l.run(() => {}, { signal: c.signal });
  let done = false; const i = l.idle().then(() => { done = true; }); await tick(); assert.equal(done, false); c.abort("x"); await assert.rejects(p); await i;
  l.resume(); const q = l.run(() => {}); await l.idle(); await q; assert.equal(l.active, 0);
});
test("stop", async () => {
  const l = createLimiter(), g = gate(); const a = l.run(() => g.p); const b = l.run(() => 1), c = l.run(() => 2); await tick();
  l.stop(undefined); const r = await Promise.allSettled([b, c, l.run(() => 3)]);
  assert.deepEqual(r.map((x) => [x.status, x.reason]), Array(3).fill(["rejected", undefined])); assert.equal(l.active, 1); g.open(7); assert.equal(await a, 7);
});
test("a job adds jobs", async () => {
  const l = createLimiter(), out = []; await l.run(async () => { out.push(1); l.run(() => out.push(3)); l.run(() => out.push(2), { priority: 1 }); }); await l.idle(); assert.deepEqual(out, [1, 2, 3]);
});
test("no unhandled rejections", async () => { await tick(); assert.equal(unhandled, 0); });
