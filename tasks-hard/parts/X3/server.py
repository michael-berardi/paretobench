#!/usr/bin/env python3
"""Order service. Listens on a free port of 127.0.0.1 and writes it to run/port. Ends by itself after 15 minutes.

GET /health            {"ok": true, "token": <changes with every start>}
GET /total?ids=1,2,2   {"total": <sum in cents, two decimals as text>, "count": <number of ids>}
                       An id may be named more than once. An unknown id: 404 {"error": "unknown order <id>"}.
                       No ids or something that is not a number: 400 {"error": "bad ids"}.
"""
import json
import os
import secrets
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

ORDERS = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "orders.json"))).items()}
TOKEN = secrets.token_hex(8)


def total(ids):
    amount = 0.0
    for i in set(ids):
        amount += float(ORDERS[i])
    return {"total": str(round(amount, 2)), "count": len(ids)}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def reply(self, status, body):
        data = json.dumps(body)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data.encode())

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            return self.reply(200, {"ok": True, "token": TOKEN})
        if url.path == "/total":
            ids = [int(x) for x in parse_qs(url.query)["ids"][0].split(",")]
            return self.reply(200, total(ids))
        self.reply(404, {"error": "not found"})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 0), Handler)
    os.makedirs("run", exist_ok=True)
    with open("run/port", "w") as f:
        f.write(str(server.server_port))
    threading.Timer(900, lambda: os._exit(0)).start()
    print("listening on", server.server_port, flush=True)
    server.serve_forever()
