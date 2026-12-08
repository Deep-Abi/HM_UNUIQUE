#!/usr/bin/env python3
"""Local preview that behaves like Cloudflare Pages "pretty URLs" (Batch 37).

The site now links to /pages/about (no .html), exactly like the live site. python -m http.server and many
editor preview servers do not resolve that, so use this instead:   python3 scripts/dev_server.py [port]
  /x       -> serves x.html          /x.html -> 308 /x        /index.html -> 308 /
  unknown  -> 404.html with status 404
"""
import http.server, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def _redirect(self, to):
        self.send_response(308)
        self.send_header("Location", to)
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path.endswith("/index.html"):
            return self._redirect(path[: -len("index.html")])
        if path.endswith(".html"):
            return self._redirect(path[:-5])
        fs = self.translate_path(path)
        if not os.path.exists(fs) and os.path.isfile(fs + ".html"):
            self.path = path + ".html"
        elif not os.path.exists(fs):
            self.path = "/404.html"
            self.send_response(404)
            data = open(os.path.join(ROOT, "404.html"), "rb").read()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return super().do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8811
    print(f"Serving {ROOT} on http://127.0.0.1:{port} (Cloudflare Pages-style clean URLs)")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
