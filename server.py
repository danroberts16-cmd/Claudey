#!/usr/bin/env python3
"""
Dashboard server.
Serves the Claudey directory as static files and handles /proxy?url= for
CORS-restricted APIs. Listens on all interfaces so LAN devices can reach it.

Usage:
    python3 server.py

Then open http://localhost:8080 (or http://<this-machine-ip>:8080 from LAN).
"""
import http.server
import urllib.request
import urllib.parse
import urllib.error
import os
import sys
import logging

PORT     = 8080
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR  = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "server.log")

# Only proxy these hostnames — prevents this server from being an open relay.
# Add a hostname here if you want to add a new data source.
ALLOWED_HOSTS = {
    "gnews.io",
    "api.nasa.gov",
    "api.twelvedata.com",
    "api.open-meteo.com",
    "ipapi.co",
    "v2.jokeapi.dev",
    "api.wikimedia.org",
    "query1.finance.yahoo.com",
}

os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout),
    ],
)

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js":   "application/javascript",
    ".css":  "text/css",
    ".png":  "image/png",
    ".jpg":  "image/jpeg",
    ".ico":  "image/x-icon",
    ".svg":  "image/svg+xml",
    ".json": "application/json",
}


class DashboardHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, fmt, *args):
        logging.info("%s - %s", self.address_string(), fmt % args)

    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        # ── Proxy route ───────────────────────────────────────────────
        if parsed.path == "/proxy":
            params  = urllib.parse.parse_qs(parsed.query)
            raw_url = params.get("url", [""])[0]
            if not raw_url:
                self._error(400, "Missing url parameter")
                return

            target = urllib.parse.urlparse(raw_url)
            host   = (target.hostname or "").removeprefix("www.")

            if host not in ALLOWED_HOSTS:
                self._error(403, f"Host not in allowlist: {host}")
                return

            try:
                req = urllib.request.Request(
                    raw_url,
                    headers={"User-Agent": "DashboardProxy/1.0"},
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    body         = resp.read()
                    content_type = resp.headers.get_content_type()
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self._send_cors()
                self.end_headers()
                self.wfile.write(body)
            except urllib.error.HTTPError as e:
                self._error(e.code, str(e))
            except Exception as e:
                self._error(502, str(e))
            return

        # ── Static files ──────────────────────────────────────────────
        file_path = parsed.path.lstrip("/") or "index.html"

        # Prevent path traversal
        full_path = os.path.realpath(os.path.join(BASE_DIR, file_path))
        if not full_path.startswith(BASE_DIR):
            self._error(403, "Forbidden")
            return

        if os.path.isfile(full_path):
            ext = os.path.splitext(full_path)[1].lower()
            ct  = CONTENT_TYPES.get(ext, "application/octet-stream")
            with open(full_path, "rb") as f:
                body = f.read()
            self.send_response(200)
            self.send_header("Content-Type", ct)
            self.send_header("Content-Length", str(len(body)))
            self._send_cors()
            self.end_headers()
            self.wfile.write(body)
        else:
            self._error(404, "Not found")

    def _error(self, code, message):
        body = message.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self._send_cors()
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = http.server.HTTPServer(("0.0.0.0", PORT), DashboardHandler)
    logging.info("Dashboard running at http://localhost:%d", PORT)
    logging.info("LAN: find your IP with: ipconfig getifaddr en0")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("Server stopped.")
