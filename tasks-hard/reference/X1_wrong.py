s = open("pool.py").read()
s = s.replace("threading.Lock()", "threading.RLock()").replace("            for t in self.threads:\n                t.join()", "        for t in self.threads:\n            t.join()").replace("            self.changed.notify()\n        for", "            self.changed.notify_all()\n        for")
open("pool.py", "w").write(s)
