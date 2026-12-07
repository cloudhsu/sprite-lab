"""Start the pose-only local viewer; refuse to replace an occupied port."""
from pathlib import Path
import json
import socket
import subprocess
import sys


def main():
    root=Path(__file__).resolve().parent
    port=8767
    with socket.socket() as sock:
        if sock.connect_ex(('127.0.0.1',port))==0:
            raise SystemExit('Port 8767 occupied; inspect and reuse the existing pose viewer.')
    runtime=root/'runtime'
    runtime.mkdir(exist_ok=True)
    with (runtime/'http-stdout.log').open('ab') as out,(runtime/'http-stderr.log').open('ab') as err:
        proc=subprocess.Popen([sys.executable,str(root.parent/'tools/lab_http_server.py'),'--lab','pose','--port',str(port)],stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    record={'pid':proc.pid,'root':str(root),'url':f'http://127.0.0.1:{port}/viewer/','purpose':'Pose research single viewer and independent P-series reader'}
    (runtime/'server.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record))


if __name__=='__main__':
    main()
