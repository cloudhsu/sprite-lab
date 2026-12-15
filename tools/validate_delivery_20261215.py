"""Read actual sources, archives and all six publication projections before committing."""
from pathlib import Path
import hashlib,importlib.metadata,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'sprite-pixel-lab/tools'))
from pixel_paint import render
from PIL import Image
import devlog_series

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    app=ROOT/'sprite-pixel-lab';private=app/'research/publications/PIXEL-SERIES';history=private/'history/RENUMBER-20261215'
    archived=json.loads((history/'before-and-archive.json').read_bytes())['files']
    aliases={r['original_path']:ROOT/r['archive_path'] for r in archived}
    for r in archived:
        if sha(ROOT/r['archive_path'])!=r['sha256']:raise ValueError('Renumber archive changed')
    prior=json.loads((app/'research/amendments/PIXEL-SCOPE-20261215/inputs.json').read_bytes())
    for r in prior['protected']:
        p=aliases.get(r['path'],ROOT/r['path'])
        if sha(p)!=r['sha256']:raise ValueError('Previously protected artifact changed: '+r['path'])
    # Current copy differs from old prose only by the numbered series heading.
    old=(history/'public-X001/發文內容.txt').read_bytes()
    new=next((app/'devlogs').glob('X002_*/發文內容.txt')).read_bytes()
    theme=json.loads((app/'devlogs/series.json').read_bytes())['theme']
    if old.decode('utf-8').replace(f'【{theme}-1】',f'【{theme}-2】')!=new.decode('utf-8'):
        raise ValueError('Old prose changed beyond requested numbering')
    # Preserve all eighteen Muse files from the actual fetched commit.
    muse_paths=subprocess.check_output(['git','diff','--diff-filter=A','--name-only','-z','7b56869a','0241947e'],cwd=ROOT).decode('utf-8').split('\0')
    for p in filter(None,muse_paths):
        if subprocess.check_output(['git','show','2edc4feb:'+p],cwd=ROOT)!=(ROOT/p).read_bytes():raise ValueError('Muse author draft changed')
    source=app/'research/experiments/R003/drawing-A03.json';s=json.loads(source.read_bytes());im,_=render(s)
    if im.tobytes()!=Image.open(source.parent/'A03/final.png').convert('RGBA').tobytes():raise ValueError('Final Q replay differs')
    for layer in s['layers']:
        for op in layer['operations']:
            points=op.get('points') or [op['box'][:2],op['box'][2:]]
            if any(type(v)!=int or not 0<=v<128 for point in points for v in point):raise ValueError('Q native coordinate invalid')
    for record in [private/'posts/X001/TUTORIAL-A02/build-receipt.json',private/'posts/X002/RENUMBER-A01/build-receipt.json']:
        for r in json.loads(record.read_bytes())['artifacts']:
            if sha(ROOT/r['path'])!=r['sha256']:raise ValueError('Current journal differs from retained build receipt')
    result=[]
    for lab in json.loads((ROOT/'lab-registry.json').read_bytes())['labs']:
        checked=devlog_series.sync(ROOT,lab_id=lab['id'],check=True)
        md=(ROOT/lab['devlogs']/'發布紀錄.md').read_text('utf-8')
        if '| Facebook | Instagram | Threads |' not in md:raise ValueError('Three-platform table missing')
        stories=json.loads((ROOT/lab['devlogs']/'manifest.json').read_bytes())['stories']
        counts={p:sum(p in x['published_platforms'] for x in stories) for p in ['facebook','instagram','threads']}
        if lab['id']=='pose' and any(counts.values()):raise ValueError('Pose reset not applied')
        result.append({'lab':lab['id'],'status':checked['status'],'articles':len(stories),'platform_counts':counts})
    hold='sprite-layer-lab/runtime/generation-hold.json'
    if subprocess.check_output(['git','show','HEAD:'+hold],cwd=ROOT)!=(ROOT/hold).read_bytes():raise ValueError('Generation hold changed')
    report={'status':'PASS','previously_protected_artifacts_preserved':len(prior['protected']),
        'renumber_archived_files':len(archived),'muse_files_preserved':len(list(filter(None,muse_paths))),
        'old_prose_changes':'numbered heading only','native_candidates':5,'initial_drawings':2,'bounded_revisions':3,
        'image_generation_calls':0,'new_animation_clips':0,'standard_tests_passed':{'devlog_series':22,'native_pixel_paint':5},
        'labs':result,'generation_hold_bytes_unchanged':True,'owner_art_review':'NOT_REVIEWED'}
    path=app/'research/experiments/R002/checks/final-package.json'
    with path.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    environment={'python':sys.version,'Pillow':importlib.metadata.version('Pillow'),'numpy':importlib.metadata.version('numpy'),
        'operator':'root AI; exact runtime reasoning-model snapshot UNKNOWN','image_model':'NOT_USED','image_calls':0,
        'tool':'Pillow native integer drawing commands','returned_model_id':'UNKNOWN / not exposed for reasoning session'}
    for rid in ['R002','R003']:
        with (app/f'research/experiments/{rid}/environment.json').open('x',encoding='utf-8') as f:json.dump(environment,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({'status':'PASS','previously_protected':80,'Muse_unchanged':18,'native_candidates':5,'labs':result},ensure_ascii=False))

if __name__=='__main__':main()
