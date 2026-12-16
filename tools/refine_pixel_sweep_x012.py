"""X012 A02: replace two missing comparison glyphs on card6, preserve old drafts."""
from pathlib import Path
import json
import shutil
import build_followup_devlogs_20261215 as b
from prepare_pixel_sweep_local_devlogs import workflow

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / 'sprite-pixel-lab'
POST = APP / 'research/publications/PIXEL-SERIES/posts/X012'
OLD = POST / 'SWEEP-A01'
NEW = POST / 'SWEEP-A02'


def row(path): return {'path': path.relative_to(ROOT).as_posix(), 'sha256': b.sha(path)}


story = json.loads((OLD / 'story.json').read_bytes())
receipt = json.loads((OLD / 'build-receipt.json').read_bytes())
for artifact in receipt['artifacts']:
    if b.sha(ROOT / artifact['path']) != artifact['sha256']:
        raise ValueError('Preserve author edits')
NEW.mkdir()
(NEW / 'before').mkdir()
for artifact in receipt['artifacts']:
    source = (ROOT / artifact['path']).resolve()
    target = (NEW / 'before' / (source.name + '.snapshot')).resolve()
    if not source.is_relative_to(APP / 'devlogs') or not target.is_relative_to(NEW):
        raise ValueError('Unexpected archive path')
    if not source.name.startswith('06_'):
        shutil.copyfile(source, target)
shutil.copyfile(POST / 'post.json', NEW / 'before/post.json.snapshot')
parents = [APP / 'research/experiments' / rid / 'statistics.json' for rid in ('R016', 'R018')]
media, provenance = workflow(NEW, 'palette-flow', ['一輪：縮後對P1 對照 縮前＋縮後同P1',
    '另一輪：同BOX後固定P1 對照 每圖自適應32色', '幾何與alpha固定 → 原尺寸比較，作者再選擇'], parents)
amendment = {'reason': 'Original Astra visually found two unsupported comparison glyphs; replace with the word 對照',
    'old_story': row(OLD / 'story.json'), 'requested_revision': row(OLD / 'astra-review.json'),
    'new_media': provenance, 'changed_public_scope': ['06_這次心得.png'], 'TXT_changes': 0,
    'raw_or_final_image_changes': 0, 'owner_review': 'NOT_REVIEWED', 'new_image_calls': 0}
b.preserve(NEW / 'amendment.json', (json.dumps(amendment, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
story['cards'][5]['images'] = [media]
story['sources'] += [row(NEW / 'amendment.json')]
b.preserve(NEW / 'story.json', (json.dumps(story, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
old_card = next(ROOT / a['path'] for a in receipt['artifacts'] if Path(a['path']).name.startswith('06_'))
archive = (NEW / 'before' / (old_card.name + '.snapshot')).resolve()
if not old_card.resolve().is_relative_to(APP / 'devlogs') or not archive.is_relative_to(NEW):
    raise ValueError('Unsafe card move')
old_card.rename(archive)
b.build(NEW / 'story.json')
changed = [a['path'] for a in receipt['artifacts'] if b.sha(ROOT / a['path']) != a['sha256']]
if changed != [old_card.relative_to(ROOT).as_posix()]:
    raise ValueError('Unexpected public sibling change: ' + str(changed))
metadata_path = POST / 'post.json'
metadata = json.loads(metadata_path.read_bytes())
metadata['source_record'] = (NEW / 'story.json').relative_to(ROOT).as_posix()
metadata['sources'] = story['sources']
metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
b.preserve(NEW / 'public-readback.json', (json.dumps({'status': 'PASS', 'changed': changed,
    'unchanged_siblings': 6, 'TXT_unchanged': True, 'new_image_calls': 0}, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
print('X012 SWEEP-A02: only card6 changed; six public siblings unchanged.')
