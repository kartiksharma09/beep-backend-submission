"""Minimal standard-library HTTP API for the job feed.

Run from the repository root with: python -m jobfeed.api
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self._send(404, {"error": "Not found"})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        role_contains = params.get("q", [None])[0]
        fresher_only = params.get("fresher_only", ["true"])[0].casefold() not in {
            "false", "0", "no"
        }

        try:
            jobs = search(
                load(DATA_PATH),
                city=city,
                role_contains=role_contains,
                fresher_only=fresher_only,
            )
        except (OSError, ValueError, TypeError) as exc:
            self._send(500, {"error": "Unable to load job feed", "detail": str(exc)})
            return
        self._send(200, jobs)

    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Keep request logs concise when running locally.
        super().log_message(fmt, *args)


def main():
    server = HTTPServer(("0.0.0.0", 8000), JobFeedHandler)
    print("Job feed API listening on http://127.0.0.1:8000")
    server.serve_forever()


if __name__ == "__main__":
    main()
