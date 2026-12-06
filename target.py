"""
target.py - SIS 4 load-test target (modified from the Week 12 practice server).

CHANGES FROM THE PRACTICE VERSION
  1. WORKERS raised from 5 to 10.
  2. Added GET /search, which is deliberately slow (0.3 s of work instead of 0.05 s).
  3. All endpoints share ONE pool of 10 workers, the way a real app shares one
     thread pool or one database connection pool.
  4. Unknown paths return 404 (they used to return 200).

Run it:   python target.py        (or python3 target.py)
It listens on http://127.0.0.1:8000 ONLY - never expose it or point load at anything else.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 10  # requests processed at the same time (the shared "pool")

# seconds of work per endpoint
WORK_SECONDS = {
    "list": 0.05,    # GET /items
    "detail": 0.05,  # GET /items/<id>
    "search": 0.30,  # GET /search   <- the deliberately slow one
}

gate = threading.Semaphore(WORKERS)


def route(path):
    path = path.split("?", 1)[0]
    if path == "/items":
        return "list"
    if path.startswith("/items/"):
        return "detail"
    if path == "/search":
        return "search"
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        kind = route(self.path)
        if kind is None:
            self._send(404, {"ok": False, "error": "not found"})
            return
        with gate:  # only WORKERS requests get past this line at once
            time.sleep(WORK_SECONDS[kind])
            self._send(200, {"ok": True, "endpoint": kind, "path": self.path})

    def log_message(self, *args):
        pass  # keep quiet so the server doesn't use CPU on logging


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8000")
    print(f"workers: {WORKERS}, work seconds: {WORK_SECONDS}")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
