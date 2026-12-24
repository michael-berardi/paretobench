import sys, threading, time, unittest
from pool import Pool


def within(sec, fn):
    box = []
    def go():
        try: box.append(("ok", fn()))
        except BaseException as e: box.append(("err", e))
    t = threading.Thread(target=go, daemon=True); t.start(); t.join(sec)
    if t.is_alive(): raise AssertionError(f"still blocked after {sec} s")
    if box[0][0] == "err": raise box[0][1]
    return box[0][1]


class Hidden(unittest.TestCase):
    def test_timeout(self):
        p, ev = Pool(1, 2), threading.Event()
        j = p.submit(ev.wait)
        with self.assertRaises(TimeoutError): j.result(0.05)
        ev.set(); self.assertTrue(within(5, j.result)); within(5, p.close)

    def test_any_exception_keeps_the_worker(self):
        p = Pool(1, 4)
        def bad(): raise SystemExit(3)
        def worse(): raise KeyboardInterrupt()
        class Falsy(Exception):
            def __bool__(self): return False
        def falsy(): raise Falsy()
        for fn, kind in ((bad, SystemExit), (worse, KeyboardInterrupt), (falsy, Falsy)):
            j = p.submit(fn)
            with self.assertRaises(kind): within(5, j.result)
        self.assertEqual(within(5, p.submit(lambda: 5).result), 5); within(5, p.close)

    def test_close_finishes_accepted_jobs(self):
        p, out = Pool(3, 50), []
        for i in range(40): p.submit(lambda i=i: (time.sleep(0.002), out.append(i)))
        within(10, p.close); self.assertEqual(sorted(out), list(range(40)))
        self.assertFalse(any(t.is_alive() for t in getattr(p, "threads", [])))
        within(5, p.close)
        with self.assertRaisesRegex(RuntimeError, "^pool is closed$"): p.submit(int)
        self.assertEqual(p.stats(), {"waiting": 0, "running": 0, "done": 40})

    def test_blocked_submit_is_refused_by_close(self):
        p, ev, got = Pool(1, 1), threading.Event(), []
        p.submit(ev.wait); time.sleep(0.05); p.submit(int)
        def more():
            try: p.submit(int); got.append("accepted")
            except RuntimeError as e: got.append(str(e))
        ts = [threading.Thread(target=more, daemon=True) for _ in range(4)]
        for t in ts: t.start()
        time.sleep(0.3)
        c = threading.Thread(target=p.close, daemon=True); c.start(); t0 = time.time()
        while len(got) < 4 and time.time() - t0 < 5: time.sleep(0.01)
        self.assertEqual(got, ["pool is closed"] * 4)
        ev.set(); c.join(5); self.assertFalse(c.is_alive())

    def test_close_from_a_job_and_from_threads(self):
        p, out = Pool(2, 9), []
        first = p.submit(lambda: (p.submit(out.append, 1), p.close(), out.append(2)))
        within(5, first.result)
        def all_close():
            ts = [threading.Thread(target=p.close, daemon=True) for _ in range(5)]
            [t.start() for t in ts]; [t.join() for t in ts]
        within(5, all_close); self.assertEqual(sorted(out), [1, 2])

    def test_callback(self):
        p, seen = Pool(2, 9), []
        def cb(job):
            seen.append(job); p.stats()
            if len(seen) == 1: p.submit(int)
            raise ValueError("ignored")
        p.on_done(cb)
        def boom(): raise OSError("x")
        js = [p.submit(int), p.submit(boom), p.submit(int)]
        for j in js:
            try: within(5, j.result)
            except OSError: pass
        t0 = time.time()
        while len(seen) < 4 and time.time() - t0 < 5: time.sleep(0.01)
        self.assertEqual(len(seen), 4); self.assertEqual(len(set(map(id, seen))), 4)
        within(5, p.close)

    def test_callback_closes(self):
        p = Pool(2, 9); p.on_done(lambda job: p.close())
        within(5, p.submit(int).result); within(5, p.close)

    def test_many_producers(self):
        for _ in range(15):
            p, out = Pool(4, 1), []
            def feed():
                for i in range(25): p.submit(out.append, i)
            ts = [threading.Thread(target=feed, daemon=True) for _ in range(6)]
            [t.start() for t in ts]
            within(10, lambda: [t.join() for t in ts]); within(10, p.close)
            self.assertEqual(len(out), 150)

    def test_blocks_when_full(self):
        p, ev, n = Pool(1, 2), threading.Event(), []
        p.submit(ev.wait); time.sleep(0.05)
        t = threading.Thread(target=lambda: [n.append(p.submit(int)) for _ in range(5)], daemon=True); t.start()
        t0 = time.time()
        while len(n) < 2 and time.time() - t0 < 5: time.sleep(0.01)
        time.sleep(0.2); self.assertEqual((len(n), p.stats()), (2, {"waiting": 2, "running": 1, "done": 0}))
        ev.set(); t.join(5); self.assertEqual(len(n), 5); within(5, p.close)


unittest.main()
