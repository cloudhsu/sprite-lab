"""Download an exact official release to ignored runtime; no installation or generation."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request

LAB = Path(__file__).resolve().parents[1]
UPSTREAM = 'https://github.com/Comfy-Org/ComfyUI.git'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def download(tag=None):
    dest = (LAB / 'runtime/ComfyUI').resolve()
    if not dest.is_relative_to(LAB / 'runtime') or dest.exists():
        raise ValueError('Destination already exists or leaves lab runtime; inspect rather than overwrite')
    request = urllib.request.Request('https://api.github.com/repos/Comfy-Org/ComfyUI/releases/' + ('tags/' + tag if tag else 'latest'),
                                     headers={'User-Agent': 'Sprite-Lab-local-setup'})
    release = json.load(urllib.request.urlopen(request, timeout=30))
    tag = release['tag_name']
    if not tag.startswith('v') or any(c not in 'v0123456789.-abcdefghijklmnopqrstuvwxyz' for c in tag):
        raise ValueError('Unexpected release tag')
    record = LAB / 'research/initialization/COMFY-INIT-20261217'
    record.mkdir(parents=True, exist_ok=True)
    if (record / 'download.json').exists():
        raise ValueError('Receipt exists; use a new initialization record for another version')
    dest.parent.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    command = ['git', 'clone', '--depth', '1', '--branch', tag, UPSTREAM, str(dest)]
    result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
    receipt = {'status': 'SOURCE_DOWNLOADED' if result.returncode == 0 else 'DOWNLOAD_FAILED',
        'source_url': UPSTREAM, 'release_api_url': request.full_url, 'release_url': release['html_url'],
        'tag': tag, 'published_at': release['published_at'], 'started_at_utc': started,
        'finished_at_utc': datetime.now(timezone.utc).isoformat(), 'command': command,
        'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr,
        'destination': str(dest), 'Python_launcher': sys.version,
        'dependencies_installed': False, 'models_downloaded': [], 'generation_calls': 0,
        'method_validation': 'NOT_RUN', 'owner_review': {'status': 'NOT_REVIEWED', 'label': '作者尚未驗收'}}
    if result.returncode == 0:
        receipt['git_commit'] = subprocess.check_output(['git', '-C', str(dest), 'rev-parse', 'HEAD'], text=True).strip()
        receipt['working_tree_clean'] = not subprocess.check_output(['git', '-C', str(dest), 'status', '--porcelain'], text=True).strip()
        receipt['version_source'] = {'path': 'comfyui_version.py', 'sha256': sha(dest / 'comfyui_version.py'),
                                     'text': (dest / 'comfyui_version.py').read_text(encoding='utf-8')}
        receipt['requirements_sha256'] = sha(dest / 'requirements.txt')
        receipt['license_sha256'] = sha(dest / 'LICENSE')
        receipt['downloaded_bytes'] = sum(p.stat().st_size for p in dest.rglob('*') if p.is_file())
    with (record / 'download.json').open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(receipt, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print(json.dumps({k: receipt[k] for k in ('status', 'tag', 'destination', 'exit_code')}, ensure_ascii=False))
    if result.returncode:
        raise SystemExit(result.returncode)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tag', help='Official release tag; otherwise resolve the current stable release once')
    download(parser.parse_args().tag)
