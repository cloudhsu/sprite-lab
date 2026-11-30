"""Serve only this lab on loopback, preserving an existing process on port 8766."""
from pathlib import Path
import json
import socket
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parent
    port = 8766
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1', port)) == 0:
            raise SystemExit('Port 8766 is occupied; inspect the existing service before reuse.')
    runtime = root / 'runtime'
    runtime.mkdir(exist_ok=True)
    with (runtime / 'http-stdout.log').open('ab') as out, (runtime / 'http-stderr.log').open('ab') as err:
        process = subprocess.Popen(
            [sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', str(root)],
            stdout=out, stderr=err, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    record = {'pid': process.pid, 'url': f'http://127.0.0.1:{port}/viewer/',
              'root': str(root), 'purpose': 'Video lab initialization and future experiment viewer'}
    (runtime / 'server.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
    print(json.dumps(record))


if __name__ == '__main__':
    main()
