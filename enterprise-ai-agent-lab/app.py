"""Local deployable demo, bound to loopback; role selection is illustrative only."""
import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from knowledge_agent.agent import answer
from workflow_agent.agent import execute
from adoption_dashboard.metrics import calculate
class Handler(BaseHTTPRequestHandler):
    def json_response(self,value,status=200):
        body=json.dumps(value).encode()
        self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        if self.path=='/':
            body=Path(__file__).with_name('index.html').read_bytes()
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        elif self.path=='/health':self.json_response({'status':'ok'})
        elif urlparse(self.path).path=='/metrics':
            try:
                args=parse_qs(urlparse(self.path).query)
                self.json_response(calculate(department=args.get('department',[None])[0],week=int(args['week'][0]) if 'week' in args else None))
            except (ValueError,TypeError):self.json_response({'error':'Invalid metric filter'},400)
        else:self.json_response({'error':'Not found'},404)
    def do_POST(self):
        if self.path not in ('/knowledge','/workflow'):return self.json_response({'error':'Not found'},404)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096:raise ValueError()
            body=json.loads(self.rfile.read(length));q=body['question'];role=body.get('role','operations')
            if not isinstance(q,str) or not q.strip() or not isinstance(role,str):raise ValueError()
            self.json_response(answer(q,role) if self.path=='/knowledge' else execute(q,role))
        except (ValueError,TypeError,KeyError):self.json_response({'error':'Invalid request'},400)
if __name__=='__main__':ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
