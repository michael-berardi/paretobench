# pool

`Pool(workers, limit)` runs functions on threads.

- `submit(fn, *args)` returns a `Job`. When `limit` jobs are waiting, it blocks until there is room.
- `Job.result(timeout=None)` returns the value of the function or raises the exception it raised. `TimeoutError` when it is not done in time.
- A function that raises, whatever it raises, never costs the pool a worker.
- `close()` refuses new jobs, lets every job already accepted finish, and returns when all workers have ended.
  It may be called more than once, from several threads, and from inside a job. Called from inside a job it returns
  at once; the pool then ends when the accepted jobs are done.
- `submit` after or during `close()` raises `RuntimeError("pool is closed")`. A `submit` that is blocked on a full pool
  when `close()` is called raises it too.
- `on_done(fn)`: `fn(job)` is called once for every finished job, from the worker. It may call `submit`, `stats` or `close`.
  An exception in it is ignored.
- `stats()` returns `{"waiting": n, "running": n, "done": n}`.

Test: `python3 run_tests.py`
