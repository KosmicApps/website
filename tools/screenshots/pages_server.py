"""Serves the stand-in pages for the KosmicWorkspace screenshots, on this machine only.

It's a web proxy that answers for every address itself. screenshots.sh makes it the app's proxy,
so no real service is ever contacted or shown.

    python3 -I pages_server.py --cert localhost.pem --key localhost-key.pem [--port 1443]
"""
import argparse
import pathlib
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGES = pathlib.Path(__file__).resolve().parent / "pages"
HOSTS = {"app.slack.com": "chat", "mail.google.com": "inbox", "calendar.google.com": "calendar", "meet.google.com": "call", "northlight.atlassian.net": "board"}
UNREAD = {"web.whatsapp.com": 3, "discord.com": 1, "github.com": 5}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_CONNECT(self):
        """The browser asks for an encrypted connection to a site: be that site."""
        self.send_response(200)
        self.end_headers()
        self.wfile.flush()
        self.connection = self.server.tls.wrap_socket(self.connection, server_side=True)
        self.rfile = self.connection.makefile("rb")
        self.wfile = self.connection.makefile("wb", 0)
        self.close_connection = False

    def do_POST(self):
        self.send_error(404)

    def do_GET(self):
        host, path = self.headers.get("Host", "").split(":")[0], self.path.split("?")[0]
        if path == "/base.css":
            body, kind = (PAGES / "base.css").read_bytes(), "text/css"
        elif host == "mail.google.com" and path == "/mail/":
            # Gmail's unread count is only read at an inbox address.
            body, kind = (PAGES / "inbox.html").read_bytes(), "text/html"
        elif path == "/favicon.ico":
            self.send_error(404)
            return
        else:
            body, kind = (PAGES / f"{HOSTS.get(host, 'blank')}.html").read_bytes(), "text/html"
            if host in UNREAD:
                body = body.replace(b"<title>", f"<title>({UNREAD[host]}) ".encode())
        self.send_response(200)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cert", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--port", type=int, default=1443)
    options = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", options.port), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(options.cert, options.key)
    server.tls = context
    print(f"serving {PAGES} as a proxy at 127.0.0.1:{options.port}")
    server.serve_forever()
