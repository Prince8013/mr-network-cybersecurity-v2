import http.server, socketserver, os, sys, threading
ROOT = os.environ.get('MN_SITE') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESULT = '/tmp/result.json'
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a):
        pass
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(n)
        with open(RESULT, 'wb') as f:
            f.write(data)
        self.send_response(204); self.end_headers()
class S(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
if os.path.exists(RESULT): os.remove(RESULT)
with S(('127.0.0.1', 8899), H) as s:
    s.serve_forever()
