import http.server, urllib.parse, os, sys
OUT = sys.argv[1]
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Methods','POST, OPTIONS'); self.send_header('Access-Control-Allow-Headers','*')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        name = os.path.basename(q.get('name',['unnamed.txt'])[0])
        n = int(self.headers.get('Content-Length',0)); body = self.rfile.read(n)
        with open(os.path.join(OUT,name),'wb') as f: f.write(body)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(f"saved {name} {n}".encode())
    def log_message(self,*a): pass
http.server.HTTPServer(('127.0.0.1',8765),H).serve_forever()
