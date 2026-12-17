"""Start the downloaded pinned core locally in CPU/offline mode; never submit a graph."""
from pathlib import Path
import json
import socket
import subprocess

LAB = Path(__file__).resolve().parents[1]


def main():
    source = LAB / 'runtime/ComfyUI'
    python = LAB / 'runtime/venv/Scripts/python.exe'
    expected = json.loads((LAB / 'research/initialization/COMFY-INIT-20261217/download.json').read_bytes())
    actual = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if actual != expected['git_commit']:
        raise ValueError('ComfyUI version changed; capture a new environment before launching')
    with socket.socket() as probe:
        if probe.connect_ex(('127.0.0.1', 8188)) == 0:
            raise SystemExit('Port 8188 is occupied; inspect the existing service instead of replacing it')
    command = [str(python), str(source / 'main.py'), '--cpu', '--listen', '127.0.0.1', '--port', '8188',
               '--offline', '--disable-all-custom-nodes']
    with (LAB / 'runtime/comfy-stdout.log').open('ab') as out, (LAB / 'runtime/comfy-stderr.log').open('ab') as err:
        process = subprocess.Popen(command, cwd=source, stdout=out, stderr=err,
                                   creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    record = {'pid': process.pid, 'url': 'http://127.0.0.1:8188', 'command': command,
              'comfyui_commit': actual, 'mode': 'CPU_OFFLINE_NO_CUSTOM_NODES', 'graph_submitted': False}
    (LAB / 'runtime/comfy-server.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, ensure_ascii=False))


if __name__ == '__main__': main()
