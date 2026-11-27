raise SystemExit('Historical batch initializer retired by MLAB-002. Refresh current TXT/PNG reader with python tools/devlog_series.py from repository root. No articles or images changed.')
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,zipfile,csv
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
out=(p/Path((r/'output-path.txt').read_text(encoding='utf-8').strip())).resolve();data=read(r/'stories.json');assert read(r/'preview-browser.json')['status']=='PASS';assert read(r/'content-health.json')['findings']==[]
for source in read(r/'source-receipt.json')['sources']:assert sha(p/source['path'])==source['sha256'],source['path']
frozen=p/'evidence/experiments/R016';inventory=read(frozen/'checkpoints/C001/inventory.json')
for row in inventory['files']:assert sha(frozen/row['path'])==row['sha256'],row['path']
image_count=0
for story in data['stories']:
 folder=out/story['folder'];files=list(folder.iterdir());assert len(files)==7 and len(list(folder.glob('*.txt')))==1
 for image in folder.glob('*.png'):
  with Image.open(image) as im:assert im.size==(1080,1350)
  image_count+=1
 literal=(folder/'發文內容.txt').read_text(encoding='utf-8-sig');assert story['facebook'] in literal and all(t in literal for t in story['threads'])
assert image_count==132
files=[{'path':file.relative_to(out).as_posix(),'sha256':sha(file),'bytes':file.stat().st_size} for file in sorted(out.rglob('*')) if file.is_file()]
(r/'final-output-hashes.json').write_text(json.dumps({'files':files},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (r/'series-index.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f);writer.writerow(['number','folder','title','status','reason','supersedes','rebuild'])
 for story in data['stories']:writer.writerow([story['number'],story['folder'],story['title'],'draft','Owner selects and publishes;independent editorial review pending','','python evidence/publications/DEVLOG-20261126/build.py --story '+str(story['number'])])
asset_refs=[]
for story in data['stories']:
 for ref in story['evidence']:
  file=p/ref['path'];assert file.is_file();asset_refs.append({'story':story['number'],**ref,'sha256':sha(file),'public_release_status':'DRAFT_DEVELOPMENT_PREVIEW_NOT_PUBLISHED'})
(r/'image-source-manifest.json').write_text(json.dumps({'images':asset_refs,'generated_concepts':'generation-results.json','source_evidence_rules':'Real sources resized only;captions outside source picture;no fabricated gameplay.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
zip_path=out.with_suffix('.zip')
with zipfile.ZipFile(zip_path) as z:assert z.testzip() is None
summary={'id':'DEVLOG-20261126-FINAL-v1','completed_utc':datetime.now(timezone.utc).isoformat(),'status':'DRAFT_PACKAGE_COMPLETE_NOT_PUBLISHED','topics':22,'txt_files':22,'cards':132,'cards_per_topic':6,'canvas':[1080,1350],'facebook_character_range':[min(x['counts']['facebook_characters'] for x in data['stories']),max(x['counts']['facebook_characters'] for x in data['stories'])],'threads_max_literal_characters':max(len(t) for x in data['stories'] for t in x['threads']),'concept_image_calls':5,'selected_concept_assets':4,'new_sprite_experiment_calls':0,'copy_preview_browser':'PASS','layout_overflow_cards':0,'content_health_text':'PASS','frozen_R016_files_unchanged':len(inventory['files']),'source_receipts_unchanged':True,'independent_editorial_review':'PENDING','owner_publication':'NOT_RECORDED','public_files':len(files),'zip_sha256':sha(zip_path),'zip_bytes':zip_path.stat().st_size,'output':str(out)}
(r/'outcome.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
ep=p/'evolution.jsonl';assert not any(json.loads(x).get('event_id')=='EV-040' for x in ep.read_text(encoding='utf-8').splitlines() if x.strip())
with ep.open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-040','recorded_at_utc':summary['completed_utc'],'type':'EXPERIMENT_DIARY_FACEBOOK_THREADS_DRAFT_PACKAGE','follows':'EV-039','record':'evidence/publications/DEVLOG-20261126/outcome.json','topics':22,'social_cards':132,'concept_image_calls':5,'new_sprite_calls':0,'source_frozen_data_unchanged':True,'publication_status':'draft','owner_publication':'NOT_RECORDED'},ensure_ascii=False)+'\n')
print(json.dumps(summary,ensure_ascii=False))
