import re
s = open("pool.py").read()
a = s.index("class Pool:")
s = s[:a] + '''class Pool:
    def __init__(self, workers=2, limit=8):
        self.lock = threading.Lock()
        self.changed = threading.Condition(self.lock)
        self.queue = deque()
        self.limit = limit
        self.closed = False
        self.running = self.done = 0
        self.callback = None
        self.threads = [threading.Thread(target=self._work, daemon=True) for _ in range(workers)]
        for t in self.threads:
            t.start()

    def on_done(self, fn):
        self.callback = fn

    def submit(self, fn, *args):
        job = Job(fn, args)
        with self.lock:
            while len(self.queue) >= self.limit and not self.closed and threading.current_thread() not in self.threads:
                self.changed.wait()
            if self.closed:
                raise RuntimeError("pool is closed")
            self.queue.append(job)
            self.changed.notify_all()
        return job

    def _work(self):
        while True:
            with self.lock:
                while not self.queue and not self.closed:
                    self.changed.wait()
                if not self.queue:
                    return
                job = self.queue.popleft()
                self.running += 1
                self.changed.notify_all()
            try:
                job.value = job.fn(*job.args)
            except BaseException as e:
                job.error = e
            with self.lock:
                self.running -= 1
                self.done += 1
            job.finished.set()
            callback = self.callback
            if callback:
                try:
                    callback(job)
                except BaseException:
                    pass

    def stats(self):
        with self.lock:
            return {"waiting": len(self.queue), "running": self.running, "done": self.done}

    def close(self):
        with self.lock:
            self.closed = True
            self.changed.notify_all()
        if threading.current_thread() in self.threads:
            return
        for t in self.threads:
            t.join()
'''
s = s.replace("        self.finished.wait(timeout)\n        if self.error:", "        if not self.finished.wait(timeout):\n            raise TimeoutError(\"job is not done\")\n        if self.error is not None:")
open("pool.py", "w").write(s)
