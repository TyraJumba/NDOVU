"""
NDOVU web playground (Week 5 add-on).

A small web server that uses only Python's standard library.
    python src/server.py                 -> http://127.0.0.1:8000  (this computer only)
    python src/server.py --host 0.0.0.0  -> other devices on the same network can open it
"""
import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playground import run_pipeline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "web", "index.html")
EXAMPLES = os.path.join(ROOT, "examples")
MAX_BODY = 100_000            # bytes of program text accepted in one request


def load_examples():
    items = []
    for folder in ("valid", "invalid"):
        path = os.path.join(EXAMPLES, folder)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            if name.endswith(".ndovu"):
                with open(os.path.join(path, name), encoding="utf-8") as f:
                    items.append({"name": name[:-6], "kind": folder, "source": f.read()})
    return items


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            try:
                with open(PAGE, "rb") as f:
                    self.send(200, f.read(), "text/html; charset=utf-8")
            except OSError:
                self.send(500, {"error": "web/index.html is missing"})
        elif self.path == "/api/examples":
            self.send(200, load_examples())
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            return self.send(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self.send(400, {"error": "bad Content-Length"})
        if length > MAX_BODY:
            self.close_connection = True
            return self.send(413, {"error": "program is too large"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, UnicodeDecodeError):
            return self.send(400, {"error": "body must be JSON"})
        source = data.get("source") if isinstance(data, dict) else None
        if not isinstance(source, str):
            return self.send(400, {"error": "missing 'source' text"})
        self.send(200, run_pipeline(source))

    def log_message(self, fmt, *args):
        if not getattr(self.server, "quiet", False):
            super().log_message(fmt, *args)


class NDOVUHTTPServer(ThreadingHTTPServer):
    quiet = False


def make_server(host="127.0.0.1", port=8000, quiet=False):
    server = NDOVUHTTPServer((host, port), Handler)
    server.quiet = quiet
    return server


def main():
    ap = argparse.ArgumentParser(description="NDOVU web playground")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    server = make_server(args.host, args.port)
    shown = "127.0.0.1" if args.host in ("0.0.0.0", "") else args.host
    print(f"NDOVU playground is running at http://{shown}:{server.server_address[1]}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
