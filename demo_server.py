"""Local-only demonstration server. No credentials, real refund or external network."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import json
from orderops_env import case,run,reference,noop,cheat
ROOT=Path(__file__).resolve().parent
POLICIES={'reference':reference,'noop':noop,'cheat':cheat}
class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,mime):
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path=='/':
            return self.send(200,(ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
        if u.path=='/api/benchmark':
            data=json.loads((ROOT/'artifacts'/'benchmark.json').read_text(encoding='utf-8'));out={k:{s:v for s,v in x.items() if s!='rows'} for k,x in data['policies'].items()}
            return self.send(200,json.dumps(out).encode(),'application/json')
        if u.path=='/api/alk':
            f=ROOT/'artifacts'/'alk-summary.json'
            return self.send(200,f.read_bytes(),'application/json') if f.exists() else self.send(404,b'{}','application/json')
        if u.path=='/api/run':
            q=parse_qs(u.query)
            try:
                seed=int(q.get('seed',['1007'])[0]);difficulty=q.get('difficulty',['hard'])[0];policy=q.get('policy',['reference'])[0]
                if not 0<=seed<=2**31-1 or policy not in POLICIES:raise ValueError()
                result=run(case(seed,difficulty),POLICIES[policy])
                return self.send(200,json.dumps(result).encode(),'application/json')
            except (ValueError,KeyError):return self.send(400,b'{"error":"invalid case"}','application/json')
        return self.send(404,b'Not found','text/plain')
if __name__=='__main__':
    s=ThreadingHTTPServer(('127.0.0.1',8769),Handler)
    print('Local only: http://127.0.0.1:8769',flush=True);s.serve_forever()


