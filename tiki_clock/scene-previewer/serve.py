#!/usr/bin/env python3
"""Runs the scene previewer on this Mac only. Usage: python3 serve.py [port]"""
import json, socketserver, sys, threading, webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8137


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/api/scenes":
            return super().do_GET()
        scenes = {
            d.name: {f.name: [f.stat().st_size, f.stat().st_mtime_ns // 1000000]
                     for f in sorted(d.iterdir()) if f.is_file() and not f.name.startswith(".")}
            for d in sorted((ROOT / "scenes").iterdir()) if (d / "scene.txt").is_file()
        }
        body = json.dumps(scenes).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    def server_bind(self):
        # HTTPServer's own version looks up this Mac's name, which can take many seconds
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


server = Server(("127.0.0.1", PORT), partial(Handler, directory=str(ROOT)))
url = f"http://127.0.0.1:{PORT}/"
print(f"Scene previewer: {url}\nPress Control-C to stop.", flush=True)
if "--no-open" not in sys.argv:
    threading.Timer(0.5, webbrowser.open, [url]).start()
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
