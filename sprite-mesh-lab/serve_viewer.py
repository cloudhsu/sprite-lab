"""Serve only this Lab on loopback, preserving an existing process on port 8771."""
from pathlib import Path
import json
import socket
import subprocess
import sys

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'tools'))
from lab_http_server import handler_for
from http.server import ThreadingHTTPServer

PORT = 8771


def main():
    if '--foreground' in sys.argv:
        ThreadingHTTPServer(('127.0.0.1', PORT), handler_for(LAB, LAB / 'research')).serve_forever()
        return
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1', PORT)) == 0:
            raise SystemExit(f'Port {PORT} is occupied; inspect existing service before reuse')
    runtime = LAB / 'runtime'
    runtime.mkdir(exist_ok=True)
    with (runtime / 'http-stdout.log').open('ab') as out, (runtime / 'http-stderr.log').open('ab') as err:
        process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--foreground'], cwd=LAB,
            stdout=out, stderr=err, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    record = {'pid': process.pid, 'url': f'http://127.0.0.1:{PORT}/viewer/', 'root': str(LAB)}
    (runtime / 'server.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
