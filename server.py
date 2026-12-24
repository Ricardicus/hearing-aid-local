import ctypes as c
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
address = "127.0.0.1:8765"
engine = c.CDLL("./speech.dylib")
engine.setup.restype = c.c_bool
engine.caption.restype = c.c_char_p
lock = threading.Lock()


def recognize(data):
    n = len(data) // 4
    with lock:
        end = engine.detect(data, n)
        if end < 0:
            raise RuntimeError("Silero")
        words = engine.caption(data, n) if end else b""
        if words is None:
            raise RuntimeError("Whisper")
        return {"text": words.decode(errors="replace").strip(), "end": end}


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != address:
            return self.send_error(403)
        if self.path == "/":
            self.reply(Path("index.html").read_bytes(), "text/html")
        elif self.path in ("/app.js", "/mic.js"):
            self.reply(Path(self.path[1:]).read_bytes(), "text/javascript")
        elif self.path == "/ready":
            self.reply(b"hearing-sv", "text/plain")
        else:
            self.send_error(404)

    def do_POST(self):
        if (self.path != "/caption" or self.headers.get("Host") != address
                or self.headers.get("Origin") != "http://" + address
                or self.headers.get("Content-Type") != "application/octet-stream"):
            return self.send_error(403)
        size = self.headers.get("Content-Length", "")
        if not size.isdecimal() or not 2048 <= int(size) <= 640000 or int(size) % 4:
            return self.send_error(400)
        data = self.rfile.read(int(size))
        if len(data) != int(size):
            return self.send_error(400)
        try:
            self.reply(json.dumps(recognize(data)).encode(), "application/json")
        except RuntimeError:
            self.send_error(500)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if not engine.setup():
        raise SystemExit("Kunde inte läsa in talmodellerna.")
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("http://" + address, flush=True)
        server.serve_forever()
