#!/usr/bin/env python3
"""Run the local board, collect metadata, or import normalized adapter events."""
import argparse
import json
import sys
import threading
import webbrowser
from contextlib import closing
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "plugins/dashboard-hooks/hooks"))
from feed import append, connect, recent
from adapters.base import AgentAdapter
from adapters.codex import CodexAppServerAdapter

ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/model.js": ("model.js", "text/javascript"),
    "/demo.js": ("demo.js", "text/javascript"),
    "/ui.js": ("ui.js", "text/javascript"),
}


def collect(adapter: AgentAdapter = None):
    # Fetch first so a slow RPC never holds SQLite's writer lock against a hook.
    events = []
    (adapter or CodexAppServerAdapter()).collect(events.append)
    with closing(connect()) as db, db:
        for event in events:
            append(db, event)
        return db.total_changes


def import_file(path):
    with closing(connect()) as db, db, path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                append(db, json.loads(line))
        return db.total_changes


def response(path, host, port, health):
    if host != "127.0.0.1:" + str(port):
        return 403, "text/plain", b"Local host required"
    if path == "/api/feed":
        with closing(connect()) as db:
            body = {"v": 1, "events": recent(db), "collector": health}
        return 200, "application/json", json.dumps(body).encode()
    if path in ASSETS:
        filename, mime = ASSETS[path]
        return 200, mime + "; charset=utf-8", (ROOT / "web" / filename).read_bytes()
    return 404, "text/plain", b"Not found"


def serve(port, codex, open_browser):
    state = {"collector": "off"}
    stop = threading.Event()

    def refresh():
        while not stop.is_set():
            try:
                collect()
                state["collector"] = "ok"
            except Exception:
                state["collector"] = "error"
            stop.wait(60)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            try:
                code, mime, data = response(
                    self.path.split("?", 1)[0],
                    self.headers.get("Host"),
                    self.server.server_port,
                    state["collector"],
                )
            except Exception:
                code, mime, data = 503, "text/plain", b"Local feed unavailable"
            self.send_response(HTTPStatus(code))
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
            )
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        url = "http://127.0.0.1:" + str(server.server_port)
        print(url, flush=True)
        if codex:
            state["collector"] = "starting"
            threading.Thread(target=refresh, daemon=True).start()
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            stop.set()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    run = subs.add_parser("serve")
    run.add_argument("--port", type=int, default=8765)
    run.add_argument(
        "--codex",
        action="store_true",
        help="sync recent Codex workspaces once per minute",
    )
    run.add_argument("--open", action="store_true")
    subs.add_parser("sync")
    load = subs.add_parser("import")
    load.add_argument("file", type=Path)
    args = parser.parse_args()
    if args.command == "serve":
        serve(args.port, args.codex, args.open)
    elif args.command == "sync":
        print(collect(), "new events")
    else:
        print(import_file(args.file), "new events")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(str(exc))
