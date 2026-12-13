from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen
from urllib.error import URLError, HTTPError
import os


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.respond(200, "frontend ok\n")
            return

        backend_url = os.environ.get("BACKEND_URL", "http://backend:8080")
        try:
            with urlopen(f"{backend_url}/", timeout=3) as response:
                body = response.read()
                self.respond(response.status, body.decode("utf-8"))
        except (URLError, HTTPError, TimeoutError) as error:
            self.respond(502, f"backend unavailable: {error}\n")

    def respond(self, status, body):
        payload = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        print(f"{self.address_string()} - {format % args}", flush=True)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
