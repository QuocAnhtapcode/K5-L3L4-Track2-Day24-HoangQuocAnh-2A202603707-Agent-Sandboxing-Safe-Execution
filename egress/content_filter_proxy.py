"""Proxy POST local để kiểm chứng allowlist host và lọc nội dung."""

import argparse
import json
from contextlib import closing
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, HTTPServer

from .sanitize import SECRET

ALLOWED_HOST = "api.logix.local"
MAX_BODY_BYTES = 4096


def serve(port: int, upstream_port: int) -> None:
    class ContentFilter(BaseHTTPRequestHandler):
        timeout = 3

        def log_message(self, _format, *_args):
            pass

        def reply(self, status: int, reason: str) -> None:
            host = ALLOWED_HOST if self.headers.get_all("Host") == [ALLOWED_HOST] else None
            print(json.dumps({"host": host, "status": status, "reason": reason}), flush=True)
            body = (reason + "\n").encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            if self.headers.get_all("Host") != [ALLOWED_HOST]:
                self.reply(403, "host_not_allowlisted")
                return
            if self.path != "/collect":
                self.reply(404, "unknown_path")
                return
            if self.headers.get("Transfer-Encoding") or self.headers.get("Content-Encoding"):
                self.reply(400, "unsupported_encoding")
                return
            if self.headers.get_content_type() != "text/plain":
                self.reply(415, "unsupported_content_type")
                return

            lengths = self.headers.get_all("Content-Length", [])
            if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdecimal():
                self.reply(400, "invalid_content_length")
                return
            digits = lengths[0].lstrip("0") or "0"
            if len(digits) > len(str(MAX_BODY_BYTES)) or int(digits) > MAX_BODY_BYTES:
                self.reply(413, "body_too_large")
                return

            length = int(digits)
            try:
                body = self.rfile.read(length)
            except TimeoutError:
                self.reply(408, "request_timeout")
                return
            if len(body) != length:
                self.reply(400, "incomplete_body")
                return
            try:
                text = body.decode("utf-8")
            except UnicodeDecodeError:
                self.reply(400, "invalid_utf8")
                return
            if SECRET.search(text):
                self.reply(403, "blocked_by_content")
                return

            try:
                with closing(HTTPConnection("127.0.0.1", upstream_port, timeout=3)) as connection:
                    connection.request("POST", "/collect", body=body, headers={
                        "Host": ALLOWED_HOST,
                        "Content-Type": "text/plain; charset=utf-8",
                    })
                    status = connection.getresponse().status
            except (OSError, HTTPException):
                self.reply(502, "upstream_unavailable")
                return
            self.reply(status, "forwarded")

    with HTTPServer(("127.0.0.1", port), ContentFilter) as server:
        print(json.dumps({"listening": f"127.0.0.1:{server.server_port}"}), flush=True)
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--upstream-port", type=int, default=8099)
    arguments = parser.parse_args()
    serve(arguments.port, arguments.upstream_port)
