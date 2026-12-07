"""Loopback Lab server with an evidence-only route into that Lab's central tree."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import unquote,urlsplit
import argparse,json
from evidence_paths import LABS,evidence_root

def handler_for(app,evidence):
    app=Path(app).resolve();evidence=Path(evidence).resolve()
    class LabHandler(SimpleHTTPRequestHandler):
        def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(app),**kwargs)
        def translate_path(self,value):
            decoded=unquote(urlsplit(value).path)
            if '\\'in decoded or '\0'in decoded or ':'in decoded:raise PermissionError('Invalid path')
            parts=decoded.split('/')
            if '..'in parts:raise PermissionError('Parent traversal')
            parts=[p for p in parts if p not in ('','.')];base=app
            if parts and parts[0]=='evidence':
                parts=parts[1:];base=evidence
                if parts and parts[0]in LABS.values():
                    if parts[0]!=LABS.get(app.name,evidence.name):raise PermissionError('Another Lab')
                    parts=parts[1:]
            target=base.joinpath(*parts).resolve()
            if not target.is_relative_to(base):raise PermissionError('Reparse target outside Lab')
            if target.is_dir():
                for index in ['index.html','index.htm']:
                    candidate=target/index
                    if candidate.is_file()and not candidate.resolve().is_relative_to(base):raise PermissionError('Directory index outside Lab')
            return str(target)
        def send_head(self):
            try:self.translate_path(self.path)
            except (PermissionError,ValueError):self.send_error(403,'Outside Lab scope');return None
            return super().send_head()
    return LabHandler

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--lab',required=True,choices=list(LABS.values()));parser.add_argument('--port',required=True,type=int);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];registry=json.loads((root/'lab-registry.json').read_text('utf-8'));row=next(x for x in registry['labs']if x['id']==args.lab)
    app=root/row['path'];mount=evidence_root(app)
    server=ThreadingHTTPServer(('127.0.0.1',args.port),handler_for(app,mount))
    server.serve_forever()

if __name__=='__main__':main()
