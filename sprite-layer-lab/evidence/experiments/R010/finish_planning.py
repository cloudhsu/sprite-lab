"""Verify the concrete plan and retained history, then close this planning round."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlsplit,unquote
from urllib.request import urlopen
import hashlib,json
from markdown_it import MarkdownIt
r=Path(__file__).resolve().parent;p=r.parents[2]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
catalog=json.loads((p/'action-catalog.json').read_text(encoding='utf-8'))
actions=catalog['actions'];assert len(actions)==8 and len({a['id'] for a in actions})==8
assert [a['id'] for a in sorted(actions,key=lambda a:a['production_order'])]==['atk01','atk02','atk03','idle','move','dash','cast','hurt']
assert next(a for a in actions if a['id']=='atk01')['frame_count']==8
assert all(a['frame_count'] is None for a in actions if a['id']!='atk01')
timeline=json.loads((p/'action-timeline.json').read_text(encoding='utf-8'))
assert sum(f['duration_ms'] for f in timeline['frames'])==745
assert next(f for f in timeline['frames'] if f['id']=='F05')['duration_ms']==65
assert catalog['counts']['planned_directional_clips']==len(actions)*len(catalog['directions'])==64
assert catalog['counts']['all_action_frame_cells'] is None
docs=[p/'ACTION_PRODUCTION_PLAN.md',p/'EXPERIMENT_PLAN.md',p/'00_START_HERE.md',p/'evidence/decisions/FB-052-054-action-planning.md']+list(r.glob('*.md'))+list((r/'reviews').glob('*.md'))
engine=MarkdownIt('commonmark').enable('table');checked=[]
def links(tokens):
 for token in tokens:
  if token.type in ['link_open','image']:
   href=token.attrGet('href' if token.type=='link_open' else 'src')
   if href:yield href
  if token.children:yield from links(token.children)
for doc in docs:
 for href in links(engine.parse(doc.read_text(encoding='utf-8'))):
  parsed=urlsplit(href)
  if parsed.scheme or href.startswith('#'):continue
  target=(doc.parent/unquote(parsed.path)).resolve();target.relative_to(p)
  assert target.exists(),(doc,href)
  checked.append({'source':doc.relative_to(p).as_posix(),'target':target.relative_to(p).as_posix()})
prior_verified={}
for roundid in ['R008','R009']:
 base=r.parent/roundid;inventory=json.loads((base/'checkpoints/C001/inventory.json').read_text(encoding='utf-8'))
 for f in inventory['files']:assert sha(base/f['path'])==f['sha256'],(roundid,f['path'])
 prior_verified[roundid]=len(inventory['files'])
audit=json.loads((r/'checks/readiness-v1.json').read_text(encoding='utf-8'))
old_catalog_hash=audit['catalog']['sha256'];saved=r/'history'/('action-catalog-'+old_catalog_hash+'.json')
assert saved.is_file() and sha(saved)==old_catalog_hash
assert not list(r.glob('attempts/*/request.json')) and not list(r.glob('attempts/*/raw.png'))
build=json.loads((p/'viewer/workflow-build.json').read_text(encoding='utf-8'))
assert build['sources'][0]['method']=='action-plan'
for method in ['action-plan','R010','R010-readiness','R010-review']:
 assert any(v['method']==method for v in build['sources']),method
with urlopen('http://127.0.0.1:8765/viewer/workflow-content.html',timeout=10) as response:
 html=response.read().decode('utf-8');assert response.status==200 and 'id="method-action-plan"' in html
result={'status':'PASS','created_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'Planning metadata, real local links and HTTP report; not animation/image QA.',
        'planned_actions':8,'planned_directional_clips':64,'total_frame_cells':None,'atk01_standalone_ms':745,'checked_local_links':len(checked),'links':checked,
        'old_inventory_files_unchanged':prior_verified,'readiness_draft_catalog_preserved_by_hash':old_catalog_hash,'http_report':'PASS','image_calls':0}
with (r/'checks/planning-verification.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
events=[{'step_id':'R010/S04','actor':'astra_art_review + root','status':'DONE','operation':'Review plan dependencies/hand rules/timing and integrate changes.','outputs':['evidence/experiments/R010/reviews/ASTRA-production-plan.md','evidence/experiments/R010/REVIEW_CHANGES.md'],'image_calls':0},
        {'step_id':'R010/S05','actor':'root','status':'DONE','operation':'Reconcile plan/entry, publish to unified report and verify JSON, sources, old frozen bytes and HTTP.','outputs':['evidence/experiments/R010/checks/planning-verification.json','viewer/workflow-content.html'],'result':'PASS_PLANNING_ONLY','image_calls':0}]
with (r/'workflow-events.jsonl').open('a',encoding='utf-8') as f:
 for event in events:f.write(json.dumps({'recorded_at_utc':datetime.now(timezone.utc).isoformat(),**event},ensure_ascii=False)+'\n')
wf=r/'WORKFLOW.md';old=wf.read_bytes();hist=r/'history'/('WORKFLOW-'+hashlib.sha256(old).hexdigest()+'.md');hist.write_bytes(old)
t=wf.read_text(encoding='utf-8').replace('規劃與盤點已完成審查，發布檢查中','規劃完成／已審查及發布檢查；本輪無產圖',1)
t=t.replace('| [審查變更](REVIEW_CHANGES.md)；檢查與結果於完成後追加 | IN_PROGRESS |','| [審查變更](REVIEW_CHANGES.md)、[實際檢查](checks/planning-verification.json)、[結果](outcome.json) | DONE；新人物圖0 |')
wf.write_text(t,encoding='utf-8')
outcome={'id':'R010-OUTCOME-v1','status':'PLANNING_COMPLETE','image_calls':0,'new_character_images':0,'approved_completed_clips':0,'requested_actions':[a['id'] for a in actions],
         'next_implementation':'M0baseline corrections and idle anchor; M1 NW atk01 eight-frame sequence, then remaining directions.',
         'AI_plan_review':'COMPLETED_NO_NEW_ART_ACCEPTANCE','checks':'checks/planning-verification.json','art_defects_cleared':False,'known_limits':['R009boots projectionFAIL','RIGHTbladeAxisREVIEW','R008rawBODYlayoutFAIL retained','OnlyNW/F05detailedLEFT reviewed','Otheraction framecounts and precise combohandoffs unspecified'],
         'cost':None,'skill_files_modified':False,'note':'No new generation permission was requested; the user explicitly requested planning first.'}
with (r/'outcome.json').open('x',encoding='utf-8') as f:json.dump(outcome,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({k:result[k] for k in ['status','planned_actions','planned_directional_clips','checked_local_links','old_inventory_files_unchanged','image_calls']}))
