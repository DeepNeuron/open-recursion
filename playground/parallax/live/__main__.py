"""Loopback coordinator. Run python -m playground.parallax.live --help."""
import argparse
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .ledger import Conflict, append, provision, snapshot

HERE = Path(__file__).parent
ASSETS = {"/": (HERE / "index.html", "text/html"), "/live.js": (HERE / "live.js", "text/javascript"),
          "/live.css": (HERE / "live.css", "text/css"), "/stars.js": (HERE.parent / "stars.js", "text/javascript")}
DEFAULT = Path.home() / ".parallax" / "council.sqlite3"


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self, *args):
        pass

    def reply(self, code, obj, mime="application/json", tag=None):
        data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        if tag:
            self.send_header("ETag", tag)
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self):
        if self.command == "GET" and self.path in ASSETS:
            path, mime = ASSETS[self.path]
            return self.reply(200, path.read_bytes(), mime)
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return self.reply(401, {"error": "Use a member key."})
        token = auth[7:]
        path = self.server.database
        if self.command == "GET" and self.path == "/v1/state":
            tag, state = snapshot(path, token, self.headers.get("If-None-Match"))
            if state is None:
                self.send_response(304)
                self.end_headers()
                return
            return self.reply(200, state, tag=tag)
        if self.command == "POST" and self.path == "/v1/events":
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 32768 or self.headers.get_content_type() != "application/json":
                return self.reply(400, {"error": "Expected JSON up to 32 KiB."})
            payload = json.loads(self.rfile.read(size).decode())
            return self.reply(200, append(path, token, payload))
        self.reply(404, {"error": "Unknown route."})

    def do_GET(self):
        try:
            self.handle_request()
        except PermissionError as exc:
            self.reply(403, {"error": str(exc)})
        except Conflict as exc:
            self.reply(409, {"error": str(exc)})
        except (RecursionError, UnicodeError, json.JSONDecodeError):
            self.reply(400, {"error": "Malformed JSON."})
        except ValueError as exc:
            self.reply(400, {"error": str(exc)})
        except sqlite3.Error:
            self.reply(503, {"error": "Ledger unavailable. Retry the same request."})

    do_POST = do_GET


def server(database, port=0):
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.database = database
    return httpd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=DEFAULT)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("add", "rotate"):
        member = commands.add_parser(command)
        member.add_argument("name")
        member.add_argument("kind", choices=["human", "ai"])
    serve = commands.add_parser("serve")
    serve.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    os.umask(0o077)
    if args.command != "serve":
        args.db.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            print(provision(args.db, args.name, args.kind, args.command == "rotate"))
        except ValueError as error:
            parser.error(str(error))
        return
    if not args.db.is_file():
        parser.error("Add a member first.")
    with server(args.db, args.port) as httpd:
        print(f"Council at http://127.0.0.1:{httpd.server_port}", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
