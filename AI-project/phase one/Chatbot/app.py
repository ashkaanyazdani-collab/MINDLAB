"""Run Relay locally using only Python's standard library."""

import argparse
import json
import mimetypes
import secrets
import socket
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from room import Room

WEB = Path(__file__).with_name("web")
ASSETS = {"/" + p.relative_to(WEB).as_posix(): p for p in WEB.rglob("*") if p.is_file()}
ASSETS["/"] = WEB / "index.html"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # Avoid logging the polling traffic or any participant data.

    def respond(self, status, data, mime="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        asset = ASSETS.get(self.path)
        if not asset:
            return self.respond(404, {"error": "Not found"})
        mime = mimetypes.guess_type(asset.name)[0] or "application/octet-stream"
        if asset.suffix == ".js":
            mime = "text/javascript"  # Some Windows registries map .js to plain text.
        self.respond(200, asset.read_bytes(), mime)

    def do_POST(self):
        if self.path != "/chat" or self.headers.get("Content-Type") != "application/json":
            return self.respond(400, {"error": "Invalid request"})
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers.get("Host", ""):
            return self.respond(403, {"error": "Open the local chat link."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError
            request = json.loads(self.rfile.read(size))
            if not isinstance(request, dict) or not all(isinstance(v, str) for v in request.values()):
                raise ValueError
        except ValueError:
            return self.respond(400, {"error": "Invalid message"})
        with self.server.lock:
            room = self.server.room
            key = self.headers.get("X-Session", "")
            role = "guest"
            if room.study:
                if key == self.server.host_key and self.client_address[0] == "127.0.0.1":
                    role = "host"
                elif key != room.guest_key:
                    return self.respond(403, {"error": "This link has expired. Ask for the new participant link."})
            try:
                if action := request.get("action"):
                    room.act(role, action, request.get("text", ""), request.get("guess", ""))
                state = room.state(role)
                if role == "host":
                    state["link"] = self.server.guest_base + "/#" + state.pop("guest")
            except ValueError as exc:
                return self.respond(409, {"error": str(exc)})
            except OSError:
                return self.respond(500, {"error": "Could not save your vote. Ask the host to check results.csv."})
        self.respond(200, state)


def serve():
    parser = argparse.ArgumentParser(description="Relay • MINDLAB messaging experiment")
    parser.add_argument("--study", action="store_true", help="Run the three-minute blind test")
    parser.add_argument("--lan", action="store_true", help="Allow study guests on trusted local Wi-Fi")
    parser.add_argument("--port", type=int, default=8765, help="Local port (default 8765)")
    parser.add_argument("--no-browser", action="store_true", help="Print the link without opening it")
    args = parser.parse_args()
    if args.lan and not args.study:
        parser.error("--lan requires --study")
    host = "127.0.0.1"
    if args.lan:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                probe.connect(("192.0.2.1", 80))  # Inspect the route. No datagrams are sent.
                host = probe.getsockname()[0]
        except OSError:
            parser.error("Connect to a local network or omit --lan.")
    if not 0 <= args.port <= 65535:
        parser.error("Choose a port between 0 and 65535.")
    try:
        server = ThreadingHTTPServer(("" if args.lan else host, args.port), Handler)
    except OSError as exc:
        parser.error(f"{exc}. Try --port 0 to pick a free port.")
    server.room = Room(args.study)
    server.lock = threading.Lock()
    server.host_key = secrets.token_urlsafe(24)
    server.guest_base = f"http://{host}:{server.server_port}"
    url = f"http://127.0.0.1:{server.server_port}/"
    if args.study:
        url += "#" + server.host_key
        print("Private host screen. Share only the participant link inside it.")
    print(f"Relay: {url}\nPress Ctrl+C to stop.", flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    serve()
