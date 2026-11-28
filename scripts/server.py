#!/usr/bin/env python3
"""
Honeypot-Guarded Export Server for BOCHUANG Cutlery (bochuangcutlery.com)
Provides local development HTTP preview & honeypot-protected /api/inquiry endpoint.
"""
import http.server
import json
import os
import socketserver
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "8035"))
DIST_DIR = Path(os.environ.get("DIST_DIR", str(Path(__file__).resolve().parent.parent / "site" / "dist")))
INQUIRIES_LOG = DIST_DIR.parent / "data" / "inquiries.json"

class BochuangHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST_DIR), **kwargs)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/inquiry":
            length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(length).decode("utf-8")
            data = parse_qs(post_data)

            # Honeypot spam check
            hp_val = data.get("website_url", [""])[0]
            if hp_val:
                # Bot trapped
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success", "msg": "Inquiry received"}).encode())
                return

            inquiry = {
                "name": data.get("name", [""])[0],
                "email": data.get("email", [""])[0],
                "company": data.get("company", [""])[0],
                "product_ref": data.get("product_ref", [""])[0],
                "quantity": data.get("quantity", [""])[0],
                "message": data.get("message", [""])[0],
                "ip": self.client_address[0]
            }

            INQUIRIES_LOG.parent.mkdir(parents=True, exist_ok=True)
            existing = []
            if INQUIRIES_LOG.exists():
                try:
                    existing = json.loads(INQUIRIES_LOG.read_text(encoding="utf-8"))
                except Exception:
                    pass
            existing.append(inquiry)
            INQUIRIES_LOG.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "msg": "Thank you! Our factory sales desk will contact you within 12 hours."}).encode())
        else:
            self.send_error(404, "Endpoint Not Found")

def run():
    print(f"Starting Bochuang Export Server on http://localhost:{PORT}")
    print(f"Serving files from: {DIST_DIR}")
    with socketserver.TCPServer(("", PORT), BochuangHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")

if __name__ == "__main__":
    run()
