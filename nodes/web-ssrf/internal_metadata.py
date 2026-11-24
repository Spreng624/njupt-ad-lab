#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


FLAG_FILE = Path("/run/lab/ssrf.flag")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metadata":
            self.send_error(404)
            return
        flag = FLAG_FILE.read_text(encoding="utf-8").strip()
        body = f"service=internal-metadata\nFLAG_SSRF={flag}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("internal-metadata", fmt % args, flush=True)


HTTPServer(("127.0.0.1", 8081), Handler).serve_forever()
