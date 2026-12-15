#!/usr/bin/env python3
"""Serve a directory like `python3 -m http.server`, but tell the browser to ask again for every file.
Without it the browser keeps old stylesheets and scripts of the preview for a while after a rebuild.

    serve.py <port> <directory>
"""
import functools
import http.server
import sys


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


port, directory = int(sys.argv[1]), sys.argv[2]
handler = functools.partial(NoCache, directory=directory)
http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
