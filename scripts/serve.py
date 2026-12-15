#!/usr/bin/env python3
"""Local preview server with clean URLs, like Vercel and GitHub Pages: /shop serves shop.html,
and unknown paths get 404.html.  Usage: python3 scripts/serve.py [port]   (default 5140)"""
import http.server
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5140


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_head(self):
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        target = ROOT / path.lstrip("/")
        if path != "/" and not target.exists() and (ROOT / (path.lstrip("/") + ".html")).is_file():
            self.path = path + ".html"
        elif path != "/" and not target.exists():
            self.send_response(404)
            body = (ROOT / "404.html").read_bytes()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            from io import BytesIO
            return BytesIO(body)
        return super().send_head()


os.chdir(ROOT)
with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"Serving {ROOT} at http://127.0.0.1:{PORT}/")
    httpd.serve_forever()
