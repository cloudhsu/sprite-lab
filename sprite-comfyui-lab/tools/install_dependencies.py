"""Install core dependencies in the lab-owned environment; never download models."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess

LAB = Path(__file__).resolve().parents[1]
PYTHON = LAB / 'runtime/venv/Scripts/python.exe'
SOURCE = LAB / 'runtime/ComfyUI'
RECORD = LAB / 'research/initialization/COMFY-INIT-20261217/dependencies-01'


def main():
    if RECORD.exists(): raise ValueError('Attempt already recorded; inspect it before another attempt')
    RECORD.mkdir(parents=True)
    steps = [
        ('cpu-torch', [str(PYTHON), '-m', 'pip', '--isolated', '--disable-pip-version-check', 'install',
                       '--only-binary=:all:', '--index-url', 'https://download.pytorch.org/whl/cpu', 'torch', 'torchvision']),
        ('comfy-core', [str(PYTHON), '-m', 'pip', '--isolated', '--disable-pip-version-check', 'install',
                        '--only-binary=:all:', '--index-url', 'https://pypi.org/simple', '-r', str(SOURCE / 'requirements.txt')]),
    ]
    rows = []
    for name, command in steps:
        print('Starting ' + name, flush=True)
        started = datetime.now(timezone.utc).isoformat()
        log = RECORD / (name + '.log')
        with log.open('xb') as stream:
            result = subprocess.run(command, cwd=SOURCE, stdout=stream, stderr=subprocess.STDOUT)
        row = {'step': name, 'command': command, 'started_at_utc': started,
               'finished_at_utc': datetime.now(timezone.utc).isoformat(), 'exit_code': result.returncode,
               'log': log.relative_to(LAB).as_posix(), 'log_sha256': hashlib.sha256(log.read_bytes()).hexdigest()}
        rows.append(row)
        with (RECORD / (name + '.json')).open('x', encoding='utf-8', newline='\n') as stream:
            json.dump(row, stream, ensure_ascii=False, indent=2); stream.write('\n')
        print('Finished ' + name + ', exit=' + str(result.returncode), flush=True)
        if result.returncode:
            print('Stopped; inspect ' + str(log), flush=True)
            raise SystemExit(result.returncode)
    result = subprocess.run([str(PYTHON), '-m', 'pip', '--isolated', 'freeze'], capture_output=True, text=True, encoding='utf-8', check=True)
    with (RECORD / 'requirements.freeze.txt').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(result.stdout)
    data = {'status': 'DEPENDENCIES_INSTALLED', 'backend': 'CPU', 'steps': rows,
            'comfyui_commit': subprocess.check_output(['git', '-C', str(SOURCE), 'rev-parse', 'HEAD'], text=True).strip(),
            'requirements_sha256': hashlib.sha256((SOURCE / 'requirements.txt').read_bytes()).hexdigest(),
            'freeze_sha256': hashlib.sha256((RECORD / 'requirements.freeze.txt').read_bytes()).hexdigest(),
            'generation_calls': 0, 'models_downloaded': []}
    with (RECORD / 'result.json').open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2); stream.write('\n')
    print('Isolated CPU dependencies installed; no models or generation.', flush=True)


if __name__ == '__main__': main()
