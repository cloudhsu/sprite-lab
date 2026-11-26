"""Project-owned R014 verification/cutoff, matching prior immutable round records."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit,unquote
import argparse,hashlib,json,re,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();now=lambda:datetime.now(timezone.utc).isoformat()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def verify_old():
 rows={}
 for name in ['R008','R009','R010','R011','R012','R013']:
  base=r.parent/name;cut=base/'checkpoints/C001';data=read(cut/'inventory.json')
  for item in data['files']:assert sha(base/item['path'])==item['sha256'],(name,item['path'])
  for item in data.get('authority_and_view_snapshots',[]):assert sha(cut/item['snapshot'])==item['sha256']
  rows[name]={'files_unchanged':len(data['files']),'status':'PASS'}
 return rows
def prepare():
 assert not(r/'checkpoints/C001').exists()
 put(r/'checks/old-cutoffs-readback.json',verify_old())
 # Saturated scene required by the fringe tool, plus a declared small review.
 board=Image.new('RGBA',(2048,1104),'#126b82');small=Image.new('RGBA',(512,304),'#eef2ef');font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18)
 for index in range(8):
  key=f'F{index+1:02}';im=Image.open(r/f'composites/R014-V007/NW-{key}.png').convert('RGBA');board.alpha_composite(im.resize((512,512),Image.Resampling.LANCZOS),((index%4)*512,(index//4)*552));ImageDraw.Draw(board).text(((index%4)*512+12,(index//4)*552+518),key,font=font,fill='#ffffff')
  small.alpha_composite(im.resize((128,128),Image.Resampling.LANCZOS),((index%4)*128,(index//4)*152));ImageDraw.Draw(small).text(((index%4)*128+6,(index//4)*152+128),key,font=font,fill='#21443d')
 board.save(r/'previews/R014-V007/NW-contact-saturated-teal.png');small.save(r/'previews/R014-V007/NW-thumbnail-canvas128.png')
 path=p/'ACTION_PRODUCTION_PLAN.md';text=path.read_text(encoding='utf-8');text=text.replace('版本：1.4｜日期：2026-11-19','版本：1.4｜日期：2026-11-20',1);path.write_text(text,encoding='utf-8')
 path=r/'checks/execution-incidents.md';text=path.read_text(encoding='utf-8').replace('A02實測18次轉換','A02實測17次轉換');path.write_text(text,encoding='utf-8')
 put(r/'contracts/pivot-serialization-amendment.json',{'id':'R014-PIVOT-SERIALIZATION-v1','amends':'production-v1.json','original':[627.0,959.7679596854861],
  'canonical_retained_F05':[627.0,959.7679596858778],'maximum_change_px':abs(959.7679596858778-959.7679596854861),
  'pixel_translation_applied':False,'reason':'Equivalentsharedcameraoriginserialization,strictcomparisoncaughtthenonidenticaldecimalstrings;useexistingF05valueforallframes.'})
 # Clarify original versus selected F06 guide; source images stay byte-identical.
 catalogpath=p/'viewer/catalog.json';old=catalogpath.read_bytes();(r/'history'/('catalog-before-F06-guide-caption-'+hashlib.sha256(old).hexdigest()+'.json')).write_bytes(old)
 catalog=json.loads(old);entry=next(v for v in catalog['versions'] if v['id']=='R014-V007');f=entry['directions']['NW']['frames'][5]
 for diag in f['diagnostics']:
  if diag['id']=='guide':diag['label']='原始F06色塊／採用BODY hold見3D與來源'
  if diag['id']=='lineart':diag['label']='原始F06線稿／保留姿勢對照'
 f['sources'].append({'label':'F06採用BODY hold色塊','path':'../evidence/experiments/R014/guides/variants/F06-body-hold.png'})
 catalogpath.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 idx=r/'composites/R014-V007/index.json';oldidx=idx.read_bytes();(r/'history'/('index-before-F06-guide-caption-'+hashlib.sha256(oldidx).hexdigest()+'.json')).write_bytes(oldidx);idx.write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 with (r/'WORKFLOW.md').open('a',encoding='utf-8') as out:out.write('\n\n最後補充：F06 dropdown保留「原始F06」色塊／線稿對照，採用的BODY hold見同格可旋轉3D及[採用色塊](guides/variants/F06-body-hold.png)。[飽和青藍底全8格](previews/R014-V007/NW-contact-saturated-teal.png)供edge-fringe複核；[128畫布縮圖](previews/R014-V007/NW-thumbnail-canvas128.png)是小尺寸預覽，實際遊戲尺寸仍未提供，不據此宣稱runtime legibility合格。\n')
 print('Oldcutoffsverified,inspectionbackdropsandmetadataamendmentprepared;nextbuildHTMLthenverify.')
def verify():
 old=verify_old();version='R014-V007';manifest=read(r/f'composites/{version}/sequence.json');assert [v['id'] for v in manifest['frames']]==[f'F{i:02}' for i in range(1,9)]
 pivots=[];replayed=0
 for frame in manifest['frames']:
  path=p/frame['image'];assert sha(path)==frame['sha256'];recipe=read(path.with_suffix('.json'));pivots.append(recipe['pivot']);image,log=compose_locked(recipe,p)
  assert np.array_equal(np.array(image),np.array(Image.open(path).convert('RGBA')));assert log['guide_raster_reads']==0;replayed+=1
 assert all(v==pivots[0] for v in pivots) and pivots[0]==[627.,959.7679596858778]
 assert manifest['frames'][0]['sha256']==manifest['frames'][-1]['sha256'];assert manifest['frames'][4]['sha256']==sha(r.parent/'R013/composites/R013-V003/NW-F05.png')
 apng=Image.open(r/f'previews/{version}/NW-cycle.apng');durations=[]
 for index in range(apng.n_frames):apng.seek(index);durations.append(apng.info['duration'])
 assert durations==[90,90,140,65,65,95,110,90] and sum(durations)==745
 sheet=Image.open(r/f'composites/{version}/NW-spritesheet-4x2.png').convert('RGBA')
 for index,frame in enumerate(manifest['frames']):
  crop=sheet.crop(((index%4)*1254,(index//4)*1254,(index%4+1)*1254,(index//4+1)*1254));assert np.array_equal(np.array(crop),np.array(Image.open(p/frame['image']).convert('RGBA')))
 rows=[json.loads(line) for line in (r/'workflow-events.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()];canonical=[v for v in rows if v.get('record_type')=='SPRITE_STAGE_EVENT_V1'];assert len({v['event_id'] for v in canonical})==len(canonical)
 snapshots=0
 for event in canonical:
  for item in event['inputs']+event['outputs']+[c['source'] for c in event['checks'] if c.get('source')]:assert sha(p/item['snapshot'])==item['sha256'];snapshots+=1
 active=[r/v for v in ['00_README.md','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md']]+list((r/'reviews').glob('*.md'))+list((r/'steps').glob('*.md'))+[p/'00_START_HERE.md'];checked=0;broken=[]
 for source in active:
  for match in re.finditer(r'!?\[[^\]]*\]\(([^\n)]+)\)',source.read_text(encoding='utf-8')):
   value=match.group(1).strip('<>');parsed=urlsplit(value)
   if parsed.scheme or not parsed.path:continue
   target=(source.parent/unquote(parsed.path)).resolve();checked+=1
   if not target.exists():broken.append({'source':source.relative_to(p).as_posix(),'link':value})
 assert not broken,broken
 catalog=read(p/'viewer/catalog.json');entry=next(v for v in catalog['versions'] if v['id']==version);sources=0
 for frame in entry['directions']['NW']['frames']:
  for value in [frame['image'],frame['composition_record'],frame['scene_mesh']]+[v['image'] for v in frame['layers']+frame['diagnostics']]+[v['path'] for v in frame['sources']]:
   target=(p/'viewer'/value).resolve();assert target.exists(),value;sources+=1
 assert entry==read(r/f'composites/{version}/index.json')
 for row in read(r/'checks/final-call-provenance.json')['calls']:
  if row['raw_returned']:assert sha(Path(row['source_path']))==row['raw_sha256']
 selected=read(r/'checks/selected-V007-A01/report.json');browser=read(r/'checks/browser-NW-eight-A03.json');assert browser['status']=='PASS'
 result={'id':'R014-FINAL-VERIFICATION-v1','recorded_at_utc':now(),'status':'PASS_SOURCE_REPLAY_AND_DISPLAY_NOT_ART_ACCEPTANCE','old_frozen_rounds':old,
  'logical_frames':8,'unique_frame_hashes':len({v['sha256'] for v in manifest['frames']}),'formal_replays_RGBA_equal':replayed,'guide_raster_reads':0,'canvas':[1254,1254],'canonical_pivot':pivots[0],
  'APNG_durations':durations,'APNG_total_ms':745,'sheet_cells_equal':8,'F05_preserved':True,'F08_F01_equal':True,'stage_events':len(canonical),'snapshot_hashes_checked':snapshots,
  'active_markdown_local_links_checked':checked,'broken_links':broken,'viewer_source_paths_checked':sources,'browser':'A03_PASS','selected_QC':selected['checks'],
  'all_art_QC_passed':False,'art_review':'REVIEW','owner_acceptance':'NOT_REVIEWED','Skill_modified':False,'Skill_export':'NOT_DONE'}
 put(r/'checks/final-verification.json',result)
 record_event(p,{'event_id':'R014-ARCHIVE-TRIAL-001','round_id':'R014','actor':'root','action':'atk01','direction':'NW','frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'完成8格來源重播、舊截止清單、文件連結及網頁檢查，保留全輪中間資料並建立本機截止清單。',
  'reason':'是試產資料封存，不是美術或使用者接受；全部已知缺點繼續保留。',
  'inputs':['evidence/experiments/R014/outcome.json'],'outputs':['evidence/experiments/R014/checks/final-verification.json','evidence/experiments/R014/STATISTICS.md','evidence/experiments/R014/ASSESSMENT.md'],
  'checks':[{'name':'source_replay_and_display','verdict':'PASS','source':'evidence/experiments/R014/checks/final-verification.json'},{'name':'art_acceptance','verdict':'REVIEW'}]})
 print(json.dumps({k:v for k,v in result.items() if k!='selected_QC'},ensure_ascii=False))
def freeze():
 report=read(r/'checks/final-verification.json');assert report['formal_replays_RGBA_equal']==8;assert read(r/'checks/browser-docs-A01.json')['status']=='PASS';verify_old();dest=r/'checkpoints/C001';assert not dest.exists()
 outcome=r/'outcome.json';data=read(outcome);data['source_bundle_status']='LOCAL_FROZEN_C001';data['checkpoint']='evidence/experiments/R014/checkpoints/C001/inventory.json';outcome.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 ep=p/'evolution.jsonl';rows=[json.loads(line) for line in ep.read_text(encoding='utf-8').splitlines() if line.strip()];assert not any(v['event_id']=='EV-035' for v in rows)
 event={'event_id':'EV-035','recorded_at_utc':now(),'type':'NW8_LAYERED_PROTOTYPE_WITH_CONTEXT_AND_SOURCE_MASK_INTERVENTIONS','round':'R014','follows':'EV-034','request':'把整個NW做完吧',
  'action':'atk01','direction':'NW','logical_frames':8,'unique_final_images':7,'version':'R014-V007','actual_image_invocations':6,'raw_returned':5,'no_image':1,'same_sessions_reused':True,
  'method_version_used':'0.16','method_recipe_promoted':False,'F05_preserved':True,'F08_reuse':'F01','F06_body_hold':'explicittrialmodification','complete_RIGHT_sources':6,'RIGHT_hand_side':'UNKNOWN',
  'APNG_ms':745,'browser':'A03_PASS','art_review':'REVIEW','owner_acceptance':'NOT_REVIEWED','accepted_full_clips':0,'outcome':'evidence/experiments/R014/outcome.json',
  'checkpoint':'evidence/experiments/R014/checkpoints/C001/inventory.json','old_cutoffs_unchanged':True,'Skill_modified':False,'exported':False}
 with ep.open('a',encoding='utf-8') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
 dest.mkdir(parents=True);names=['METHOD.md','GOVERNANCE.md','EXPERIMENT_PLAN.md','ART_BRIEF.md','ANIMATION_REVIEW.md','WORKFLOW_VISIBILITY.md','PRODUCTION_PROGRESS.md','ACTION_PRODUCTION_PLAN.md',
  'action-catalog.json','action-timeline.json','actors.json','evolution.jsonl','workflow-stages.json','00_START_HERE.md','direction-layers.json','review-readiness.json',
  'tools/invoke_luna.py','tools/run_luna_queue.py','tools/export_locked_frame.py','tools/capture_round_checks.py','tools/record_workflow_step.py','tools/build_stage_board.py','tools/build_workflow_report.py',
  'viewer/index.html','viewer/app.js','viewer/report.js','viewer/progress.js','viewer/motion-reference.js','viewer/catalog.json','viewer/progress.json','viewer/workflows.html','viewer/workflow-content.html','viewer/workflow-build.json','runtime/generation-hold.json']
 copies=[]
 for name in names:
  source=p/name;target=dest/'authority-and-views'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target);assert sha(source)==sha(target)
  copies.append({'project_path':name,'snapshot':target.relative_to(dest).as_posix(),'sha256':sha(target)})
 files=[{'path':f.relative_to(r).as_posix(),'sha256':sha(f),'bytes':f.stat().st_size} for f in sorted(r.rglob('*')) if f.is_file() and 'checkpoints' not in f.relative_to(r).parts and '__pycache__' not in f.parts]
 put(dest/'inventory.json',{'id':'R014-C001','created_at_utc':now(),'record_type':'NW8prototype_cutoff_inventory','status':'LOCAL_FROZEN_NOT_ART_ACCEPTANCE','version':'R014-V007','frames':8,'unique_final_images':7,
  'image_invocations':6,'raw_returned':5,'no_image':1,'art_review':'REVIEW','owner_acceptance':'NOT_REVIEWED','files':files,'authority_and_view_snapshots':copies})
 (dest/'SHA256SUMS').write_text(''.join(v['sha256']+'  ../../'+v['path']+'\n' for v in files)+''.join(v['sha256']+'  '+v['snapshot']+'\n' for v in copies),encoding='utf-8')
 for item in files:assert sha(r/item['path'])==item['sha256']
 for item in copies:assert sha(dest/item['snapshot'])==item['sha256']
 print(json.dumps({'checkpoint':'R014-C001','files':len(files),'snapshots':len(copies),'bytes_of_round_files':sum(v['bytes'] for v in files),'all_hashes_read_back':True,'art_review':'REVIEW'}))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['prepare','verify','freeze']);args=parser.parse_args();{'prepare':prepare,'verify':verify,'freeze':freeze}[args.phase]()
