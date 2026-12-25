import ctypes as c
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from models import DEFAULT, MODELS, ensure_model, installed

os.chdir(Path(__file__).resolve().parent)
address = "127.0.0.1:8765"
engine = c.CDLL("./speech.dylib")
engine.setup.restype = c.c_bool
engine.load_model.argtypes = [c.c_char_p]
engine.load_model.restype = c.c_bool
engine.caption.restype = c.c_char_p
lock = threading.Lock()
switch_lock = threading.Lock()
current_model = None


def select_model(key, progress=None):
    global current_model
    with switch_lock:
        if current_model == key:
            return
        path = ensure_model(key, progress)
        # A download does not block the current user's captions.
        with lock:
            if not engine.load_model(os.fsencode(path)):
                raise RuntimeError("Whisper")
            current_model = key


def recognize(data, key):
    n = len(data) // 4
    with lock:
        if key != current_model:
            return {"model": current_model}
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
        elif self.path == "/models":
            catalog = [{"key": key, "bytes": meta[0], "installed": installed(key)}
                       for key, meta in MODELS.items()]
            self.reply(json.dumps({"models": catalog, "default": DEFAULT,
                                   "active": current_model}).encode(), "application/json")
        else:
            self.send_error(404)

    def switch(self, key):
        # HTTP/1.0 closes the stream after the terminal ready/error message.
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def send(**event):
            self.wfile.write((json.dumps(event) + "\n").encode())

        try:
            try:
                select_model(key, lambda size: send(bytes=size))
            except (BrokenPipeError, ConnectionResetError):
                raise
            except (OSError, ValueError):
                send(error="Kunde inte hämta modellen. Kontrollera nätverk och ledigt utrymme.")
            except RuntimeError:
                send(error="Kunde inte starta modellen. Prova en mindre modell.")
            else:
                send(ready=True)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        if (self.headers.get("Host") != address
                or self.headers.get("Origin") != "http://" + address
                or self.headers.get("Content-Type") != "application/octet-stream"):
            return self.send_error(403)
        size = self.headers.get("Content-Length", "")
        key = self.headers.get("X-Caption-Model", DEFAULT)
        if key not in MODELS:
            return self.send_error(400)
        if self.path == "/model" and size == "0":
            return self.switch(key)
        if self.path != "/caption":
            return self.send_error(404)
        if not size.isdecimal() or not 2048 <= int(size) <= 640000 or int(size) % 4:
            return self.send_error(400)
        data = self.rfile.read(int(size))
        if len(data) != int(size):
            return self.send_error(400)
        try:
            self.reply(json.dumps(recognize(data, key)).encode(), "application/json")
        except RuntimeError:
            self.send_error(500)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if not engine.setup():
        raise SystemExit("Kunde inte läsa in talmodellerna.")
    select_model(DEFAULT)
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("http://" + address, flush=True)
        server.serve_forever()
