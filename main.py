"""ms-chao: microservicio HTTP minimo (solo libreria estandar de Python 3.12)."""
import logging
import os
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

logging.basicConfig(
    stream=sys.stdout,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("ms-chao")

ROUTES = {
    "/chao": "chao",
    "/live": "ok",
}


class Handler(BaseHTTPRequestHandler):
    server_version = "ms-chao/1.0"

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        body = ROUTES.get(path)
        status = 200 if body is not None else 404
        payload = (body if body is not None else "not found").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        log.info("%s - %s", self.address_string(), fmt % args)


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True

    def shutdown(signum, _frame):
        log.info("senal %s recibida, cerrando servidor", signum)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    log.info("ms-chao escuchando en 0.0.0.0:%d", port)
    try:
        server.serve_forever()
    finally:
        server.server_close()
        log.info("servidor detenido")


if __name__ == "__main__":
    main()
