"""Capture actual software and node-schema versions, with read-only local API probes."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import ast
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
import urllib.request
from urllib.parse import urlsplit

LAB = Path(__file__).resolve().parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def service_observations(stats):
    """Derive only what the responding server actually reports."""
    system = stats.get('system', {}) if isinstance(stats, dict) else {}
    devices = stats.get('devices', []) if isinstance(stats, dict) else []
    kinds = sorted({device['type'] for device in devices
                    if isinstance(device, dict) and isinstance(device.get('type'), str)})
    argv = system.get('argv')
    whitelist_override = isinstance(argv, list) and any(
        arg == '--whitelist-custom-nodes' or arg.startswith('--whitelist-custom-nodes=')
        for arg in argv if isinstance(arg, str))
    return {
        'status': 'OBSERVED' if system else 'UNKNOWN',
        'comfyui_version': system.get('comfyui_version', 'UNKNOWN'),
        'python_version': system.get('python_version', 'UNKNOWN'),
        'pytorch_version': system.get('pytorch_version', 'UNKNOWN'),
        'backend': '+'.join(kinds).upper() if kinds else 'UNKNOWN',
        'devices': devices if devices else 'UNKNOWN',
        'argv': argv if isinstance(argv, list) else 'UNKNOWN',
        'custom_nodes_enabled': False if isinstance(argv, list) and '--disable-all-custom-nodes' in argv and not whitelist_override else 'UNKNOWN',
        'custom_whitelist_override': whitelist_override if isinstance(argv, list) else 'UNKNOWN',
        'partner_nodes_enabled': False if isinstance(argv, list) and any(flag in argv for flag in ('--offline', '--disable-partner-nodes', '--disable-api-nodes')) else 'UNKNOWN',
        'policy_scope': 'Explicit disabling flags only; custom whitelist overrides remain UNKNOWN. Absence does not prove enabled or loaded nodes.',
    }


def snapshot(output, server, models):
    output = output.resolve()
    if not output.is_relative_to(LAB / 'research') or output.exists():
        raise ValueError('Use a fresh destination inside this Lab/research')
    parsed = urlsplit(server)
    if parsed.scheme != 'http' or parsed.hostname != '127.0.0.1' or parsed.username or parsed.password:
        raise ValueError('Read-only bootstrap probes are loopback only')
    output.parent.mkdir(parents=True, exist_ok=True)
    source = LAB / 'runtime/ComfyUI'
    version = next(ast.literal_eval(node.value) for node in ast.parse((source / 'comfyui_version.py').read_text('utf-8')).body
                   if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == '__version__' for t in node.targets))
    freeze = subprocess.check_output([sys.executable, '-m', 'pip', '--isolated', 'freeze'])
    lock = output.with_name(output.stem + '-requirements.freeze.txt')
    with lock.open('xb') as stream: stream.write(freeze)
    hardware = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-File', str(LAB / 'tools/inspect_system.ps1')],
                              capture_output=True, text=True, encoding='utf-8')
    hardware_data = json.loads(hardware.stdout) if hardware.returncode == 0 else {'status': 'UNKNOWN', 'error': hardware.stderr}
    import torch
    packages = {}
    for name in ('comfyui-frontend-package', 'comfyui-workflow-templates', 'comfyui-embedded-docs', 'torch', 'torchvision', 'numpy', 'Pillow'):
        try: packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: packages[name] = 'NOT_INSTALLED'
    model_records = []
    for model in models:
        model = model.resolve()
        if model.suffix.lower() not in ('.safetensors', '.ckpt', '.pt', '.pth', '.bin'):
            raise ValueError('Explicit model file expected')
        model_records.append({'path': str(model), 'bytes': model.stat().st_size, 'sha256': sha(model)})
    api = {}
    responses = {}
    for endpoint in ('/system_stats', '/object_info', '/queue', '/history', '/models/checkpoints'):
        try:
            raw = urllib.request.urlopen(server.rstrip('/') + endpoint, timeout=30).read()
            body = json.loads(raw)
            responses[endpoint] = body
            name = endpoint.strip('/').replace('/', '-')
            artifact = output.with_name(output.stem + '-' + name + '.json')
            with artifact.open('xb') as stream: stream.write(raw)
            api[endpoint] = {'status': 'READ_OK', 'path': artifact.relative_to(LAB).as_posix(), 'sha256': sha(artifact),
                              'entry_count': len(body) if isinstance(body, (dict, list)) else None}
        except (OSError, ValueError) as error:
            api[endpoint] = {'status': 'READ_FAILED', 'error': str(error)}
    service = service_observations(responses.get('/system_stats'))
    data = {'schema': 'comfyui-environment-2', 'captured_at_utc': datetime.now(timezone.utc).isoformat(),
        'version_scope': 'Top-level version/packages describe this local checkout and snapshot interpreter; service_readback describes the responding server.',
        'comfyui_version': version, 'git_commit': subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip(),
        'source_dirty': bool(subprocess.check_output(['git', '-C', str(source), 'status', '--porcelain'], text=True).strip()),
        'python_version': sys.version, 'python_executable': sys.executable, 'OS': platform.system(), 'OS_release': platform.release(),
        'machine': platform.machine(), 'packages': packages, 'torch_cuda_available': torch.cuda.is_available(),
        'backend': service['backend'], 'hardware': hardware_data, 'hardware_probe_exit_code': hardware.returncode,
        'dependencies_lock': {'path': lock.relative_to(LAB).as_posix(), 'sha256': sha(lock)},
        'local_launcher_record': {k:v for k,v in json.loads((LAB / 'runtime/comfy-server.json').read_bytes()).items() if k != 'pid'} if (LAB / 'runtime/comfy-server.json').exists() else 'NOT_STARTED',
        'launcher_record_scope': 'Local receipt only; not proof that --server is that process.',
        'server': server, 'service_readback': service, 'API_readback': api,
        'model_files_explicitly_bound': model_records,
        'model_inventory_scope': 'Only explicit --model paths and the separately saved checkpoints API list; other model families and downloads are UNKNOWN.',
        'service_lifetime_usage': {'graph_submissions': 'UNKNOWN', 'image_model_calls': 'UNKNOWN', 'models_downloaded': 'UNKNOWN'},
        'snapshot_operations': {'HTTP_methods': ['GET'], 'graph_submissions': 0, 'image_model_calls': 0, 'models_downloaded': []},
        'method_validation': 'NOT_ASSESSED_BY_SNAPSHOT', 'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'}}
    with output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2); stream.write('\n')
    print(json.dumps({'comfyui_version': version, 'git_commit': data['git_commit'], 'API': {k:v['status'] for k,v in api.items()},
                      'backend': service['backend'], 'snapshot_model_calls': 0, 'service_lifetime_calls': 'UNKNOWN'}, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--server', default='http://127.0.0.1:8188')
    parser.add_argument('--model', type=Path, action='append', default=[])
    args = parser.parse_args()
    snapshot(args.output, args.server, args.model)
