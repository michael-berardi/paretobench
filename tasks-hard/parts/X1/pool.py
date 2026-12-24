"""A small thread pool. The contract is in README.md."""
import threading
from collections import deque


class Job:
    def __init__(self, fn, args):
        self.fn, self.args = fn, args
        self.value = self.error = None
        self.finished = threading.Event()

    def result(self, timeout=None):
        self.finished.wait(timeout)
        if self.error:
            raise self.error
        return self.value


class Pool:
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
            if self.closed:
                raise RuntimeError("pool is closed")
            while len(self.queue) >= self.limit:
                self.changed.wait()
            self.queue.append(job)
            self.changed.notify()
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
                self.changed.notify()
            try:
                job.value = job.fn(*job.args)
            except Exception as e:
                job.error = e
            with self.lock:
                self.running -= 1
                self.done += 1
                if self.callback:
                    self.callback(job)
                job.finished.set()

    def stats(self):
        with self.lock:
            return {"waiting": len(self.queue), "running": self.running, "done": self.done}

    def close(self):
        with self.lock:
            self.closed = True
            self.changed.notify()
            for t in self.threads:
                t.join()
