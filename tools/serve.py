#!/usr/bin/env python3
"""Dev server for site/ on :8124, sending the same headers as production.

Reads the rules of site/_headers (Cloudflare format: a path pattern, `*` matching
anything, then indented `Name: value` lines) and applies them, so the CSP is
exercised locally. Caching is always off in dev.
  python3 tools/serve.py [port]
"""
import functools, http.server, pathlib, re, socketserver, sys

SITE = pathlib.Path(__file__).resolve().parent.parent / 'site'


def read_rules(text):
    rules = []
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        if line[0] in ' \t':
            key, _, value = line.strip().partition(':')
            rules[-1][1].append({'key': key.strip(), 'value': value.strip()})
        else:
            pattern = '^' + '.*'.join(map(re.escape, line.strip().split('*'))) + '$'
            rules.append((re.compile(pattern), []))
    return rules


RULES = read_rules((SITE / '_headers').read_text())


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        path = self.path.split('?')[0]
        for pattern, headers in RULES:
            if pattern.match(path):
                for h in headers:
                    if h['key'].lower() != 'cache-control':
                        self.send_header(h['key'], h['value'])
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        super().end_headers()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 8124
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(('127.0.0.1', port), functools.partial(Handler, directory=str(SITE))) as httpd:
    httpd.serve_forever()
