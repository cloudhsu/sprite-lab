"""Serve only this Lab on loopback, hiding the downloaded runtime tree."""
from pathlib import Path
import json
import socket
import subprocess
import sys

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / 'tools'))
from lab_http_server import handler_for
from http.server import ThreadingHTTPServer


def lab_handler(app):
    app = Path(app).resolve()
    original = handler_for(app, app / 'research')
    class Handler(original):
        def translate_path(self, value):
            path = Path(super().translate_path(value)).resolve()
            if path.is_relative_to(app / 'runtime'):
                raise PermissionError('Runtime is not part of the public Lab viewer')
            return str(path)
    return Handler


def main():
    if '--foreground' in sys.argv:
        ThreadingHTTPServer(('127.0.0.1', 8770), lab_handler(LAB)).serve_forever()
        return
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1', 8770)) == 0:
            raise SystemExit('Port 8770 is occupied; inspect existing service before reuse')
    runtime = LAB / 'runtime'
    runtime.mkdir(exist_ok=True)
    with (runtime / 'http-stdout.log').open('ab') as out, (runtime / 'http-stderr.log').open('ab') as err:
        process = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), '--foreground'], cwd=LAB,
            stdout=out, stderr=err, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    record = {'pid': process.pid, 'url': 'http://127.0.0.1:8770/viewer/', 'root': str(LAB)}
    (runtime / 'server.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record))


if __name__ == '__main__': main()
