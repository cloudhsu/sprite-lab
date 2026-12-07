"""Start the user-requested local-only viewer; never expose the parent workspace."""
from pathlib import Path
import subprocess, sys, json, socket
root=Path(__file__).resolve().parent
runtime=root/'runtime'
runtime.mkdir(exist_ok=True)
port=8765
with socket.socket() as probe:
    if probe.connect_ex(('127.0.0.1',port))==0:
        raise SystemExit('Port 8765 is already occupied; inspect and reuse the existing viewer instead of replacing it.')
with (runtime/'http-stdout.log').open('ab') as out, (runtime/'http-stderr.log').open('ab') as err:
    proc=subprocess.Popen([sys.executable,str(root.parent/'tools/lab_http_server.py'),'--lab','layer','--port',str(port)],stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
record={'pid':proc.pid,'url':f'http://127.0.0.1:{port}/viewer/','root':str(root),'purpose':'user-requested persistent local experiment viewer'}
(runtime/'server.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
