#!/usr/bin/env python3
"""Serve the project folder over HTTP (simple, single-file server).

Use this instead of opening `index.html` via file:// so relative links resolve
and downloads work correctly from a browser.
"""
import http.server
import os
import socketserver
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = int(os.environ.get('REPORT_SERVER_PORT', '8000'))

class CWDHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

def main():
    print(f"Serving {ROOT} on http://localhost:{PORT}")
    with socketserver.TCPServer(("", PORT), CWDHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped server")

if __name__ == '__main__':
    main()
