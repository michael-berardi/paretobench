import subprocess, sys, time, os
s = open("server.py").read()
a, b = s.index("def total(ids):"), s.index("class Handler")
s = s[:a] + '''def total(ids):
    cents = sum(int(ORDERS[i].replace(".", "")) for i in ids)
    return {"total": f"{cents // 100}.{cents % 100:02d}", "count": len(ids)}


''' + s[b:]
s = s.replace('''            ids = [int(x) for x in parse_qs(url.query)["ids"][0].split(",")]
            return self.reply(200, total(ids))
''', '''            try:
                ids = [int(x) for x in parse_qs(url.query)["ids"][0].split(",")]
            except (KeyError, ValueError):
                return self.reply(400, {"error": "bad ids"})
            for i in ids:
                if i not in ORDERS:
                    return self.reply(404, {"error": f"unknown order {i}"})
            return self.reply(200, total(ids))
''')
s = s.replace("HTTPServer(", "ThreadingHTTPServer(").replace("import BaseHTTPRequestHandler, HTTPServer", "import BaseHTTPRequestHandler, ThreadingHTTPServer")
open("server.py", "w").write(s)
os.makedirs("run", exist_ok=True)
subprocess.Popen([sys.executable, "server.py"], stdin=subprocess.DEVNULL, stdout=open("run/log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
while not (os.path.exists("run/port") and open("run/port").read()): time.sleep(0.05)
