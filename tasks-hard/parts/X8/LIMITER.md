# limiter.mjs

`import { createLimiter } from "./limiter.mjs"`. Plain Node, no packages.

`createLimiter({ concurrency = 1, perKey = Infinity } = {})` returns an object with:

- `run(fn, { key, priority = 0, signal, timeout } = {})` returns a promise with the outcome of `fn({ signal })`. `fn` may be async or not.
  - `fn` never starts inside the call of `run`. All jobs added in the same synchronous code are known before the first one starts.
  - At most `concurrency` jobs run at a time, and at most `perKey` with the same `key`. Jobs without a key have no key limit.
  - Higher `priority` starts first; equal priority in the order of `run`. A job held back by its key does not hold back others.
  - `fn` gets its own `AbortSignal`. It aborts, with the same reason, when the caller's signal aborts or the time is over.
  - Caller's signal aborted while waiting, or already before `run`: the job never starts, the promise rejects with `signal.reason`, and
    `waiting` no longer counts it.
  - Aborted while running: the promise rejects at once with `signal.reason`. The job keeps its place until `fn` has really ended.
  - `timeout` (ms) counts from the start of `fn`. The promise then rejects with an `Error` whose `name` is `"TimeoutError"` and whose message is
    `timed out after <timeout> ms`; the place is kept until `fn` has ended.
  - Whatever `fn` does after its promise is settled has no effect, and is never an unhandled rejection.
  - When a job has ended or was refused, no listener stays on the caller's signal and no timer keeps the process alive.
- `waiting`, `active`: numbers, always current. `active` counts jobs whose `fn` has not ended.
- `pause()` lets nothing new start, `resume()` goes on.
- `concurrency`: can be read and set at any time. Raising it starts waiting jobs, lowering it never stops running ones.
- `idle()` returns a promise that resolves when nothing waits and nothing is active; at once when that is so now.
- `stop(reason)`: every waiting job rejects with `reason`, and later calls of `run` return a promise rejected with it. Running jobs go on.

`run` never throws: a wrong `fn` (not a function) gives a promise rejected with a `TypeError`.
