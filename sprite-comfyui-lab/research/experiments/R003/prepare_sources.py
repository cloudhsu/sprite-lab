"""Read public model metadata/cards only; no weights or inference."""
from pathlib import Path
import hashlib
import json
import urllib.request

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream: stream.write(data)
    return hashlib.sha256(data).hexdigest()

rows = []
for repo in ('IDKiro/sdxs-512-dreamshaper', 'segmind/tiny-sd', 'stabilityai/sd-turbo'):
    url = 'https://huggingface.co/api/models/' + repo + '?blobs=true'
    raw = urllib.request.urlopen(url, timeout=30).read()
    model = json.loads(raw)
    name = repo.split('/')[-1]
    digest = save(HERE / 'sources' / (name + '-metadata.json'), raw)
    revision = model['sha']
    card = urllib.request.urlopen('https://huggingface.co/' + repo + '/raw/' + revision + '/README.md', timeout=30).read()
    card_digest = save(HERE / 'sources' / (name + '-README.md.snapshot'), card)
    files = [{'path': x['rfilename'], 'bytes': x.get('size'), 'sha256': x.get('lfs', {}).get('sha256')}
             for x in model['siblings']]
    rows.append({'repo': repo, 'revision': revision, 'metadata_sha256': digest, 'card_sha256': card_digest,
                 'declared_license': model.get('cardData', {}).get('license', 'UNKNOWN'), 'files': files})
save(HERE/'candidate-sources.json', (json.dumps(rows, ensure_ascii=False, indent=2)+'\n').encode())
for row in rows:
    print(json.dumps({'repo': row['repo'], 'revision': row['revision'], 'license': row['declared_license'],
                      'weights': [x for x in row['files'] if x['path'].endswith(('.safetensors', '.bin', '.pth'))]}, ensure_ascii=False))
