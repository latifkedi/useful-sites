# -*- coding: utf-8 -*-
"""The static server the browser tests run against.

    python e2e/serve.py [port]

`python -m http.server` keeps a queue of five waiting connections. A page here
asks for a dozen files at once and two workers open pages side by side, so on a
busy machine connections were refused (ERR_CONNECTION_REFUSED) and tests failed
for a reason that had nothing to do with the site. Same handler, same files, a
longer queue; it listens on this machine only and prints nothing per request.
"""
import functools
import http.server
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True

    def handle_error(self, request, client_address):
        # A tab closed mid-download is ordinary in a test run; anything else is
        # worth reading.
        if not isinstance(sys.exc_info()[1], ConnectionError):
            super().handle_error(request, client_address)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def make(port=0, root=ROOT):
    return Server(('127.0.0.1', port), functools.partial(Handler, directory=root))


if __name__ == '__main__':
    with make(int(sys.argv[1]) if len(sys.argv) > 1 else 8733) as srv:
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
