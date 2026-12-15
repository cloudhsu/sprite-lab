"""Serve this Lab on loopback; never expose the parent project or credentials."""
from pathlib import Path
import argparse
import json
import socket
import subprocess
import sys
APP=Path(__file__).resolve().parent
sys.path.insert(0,str(APP.parent/'tools'))
from lab_http_server import handler_for
from http.server import ThreadingHTTPServer

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--foreground',action='store_true');args=p.parse_args()
    if args.foreground:
        ThreadingHTTPServer(('127.0.0.1',8769),handler_for(APP,APP/'research')).serve_forever()
    else:
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1',8769))==0:
                raise SystemExit('Port 8769 already occupied; reuse after checking server identity.')
        runtime=APP/'runtime';runtime.mkdir(exist_ok=True)
        with (runtime/'http-stdout.log').open('ab') as out,(runtime/'http-stderr.log').open('ab') as err:
            proc=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--foreground'],
                stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
        state={'pid':proc.pid,'url':'http://127.0.0.1:8769/viewer/','root':str(APP)}
        (runtime/'server.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
        print(json.dumps(state))
