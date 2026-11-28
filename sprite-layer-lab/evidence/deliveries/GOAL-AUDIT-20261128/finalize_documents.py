"""Make the complete delivery discoverable without changing research or public posts."""
from pathlib import Path
import json,hashlib,shutil,sys
BASE=Path(__file__).resolve().parent;ROOT=BASE.parents[3];APP=ROOT/'sprite-layer-lab'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
assert read(BASE/'checks/requirements.json')['status']=='ROOT_DELIVERY_REQUIREMENTS_PROVEN_CONTENT_SCOPE'
(BASE/'inputs').mkdir(exist_ok=True)
copies=[]
for source,name in [('METHOD.md','METHOD-0.39.md'),('action-catalog.json','action-catalog-v5.json'),('actors.json','actors.json'),('runtime/generation-hold.json','generation-hold.json'),('00_START_HERE.md','ENTRY-before-0.45.md')]:
    p=BASE/'inputs'/name;assert not p.exists();shutil.copyfile(APP/source,p);copies.append({'source':source,'snapshot':p.relative_to(APP).as_posix(),'sha256':sha(p)})
entry=APP/'00_START_HERE.md';old=entry.read_text('utf8');assert old.count('目前方法見METHOD0.28')==1 and '版本0.45' in old
new=old.replace('版本0.45','版本0.46',1).replace('目前方法見METHOD0.28','目前方法見[METHOD.md](METHOD.md)（現行0.39）',1)
needle='2026-11-28 R051：';assert needle in new;new=new.replace(needle,'本次研究交付與新目錄重播入口：[DELIVERY_HANDOFF.md](DELIVERY_HANDOFF.md)。完整要求、25條覆蓋、48份凍結清單與64＋1檔新目錄重播均可追查；人物已知缺陷、未知及作者尚未驗收保留。\n\n'+needle,1);entry.write_bytes(new.encode())
save(BASE/'checks/current-entry-amendment.json',{'status':'CURRENT_ENTRY_REFERENCE_CORRECTED','before_snapshot':'inputs/ENTRY-before-0.45.md','before_sha256':sha(BASE/'inputs/ENTRY-before-0.45.md'),'after_sha256':sha(entry),'change':'Only current pointer METHOD0.28→current0.39,entry0.45→0.46 andhandofflink. Historical method values andfrozen files untouched.','new_research_or_art':False})
p=APP/'evidence/workflows/report-sources.json';v=read(p);assert not any(row['method']=='GOAL-DELIVERY' for row in v['sources']);v['sources'].append({'method':'GOAL-DELIVERY','source_md':'DELIVERY_HANDOFF.md'});p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
save(BASE/'checks/diary-projection.json',{'source':'Actual root CLI python tools/devlog_series.py --lab layer --check result duringthisaudit','status':'PASS','topics':55,'images':330,'published':6,'drafts':49,'article_or_image_writes':0,'check':True,'changed_projections':0})
save(BASE/'reviews/root-cover-review.json',{'source':'Root actual view_image inspection of all3contact sheets of55actualcovers','status':'LARGEST_SERIES_THEME_VISIBLE_ON_ALL55','scope':'Largestheading/theme consistency only, notnativebodycopyorartacceptance re-review','sheets':[{'path':p.relative_to(APP).as_posix(),'sha256':sha(p)} for p in sorted((BASE/'previews').glob('covers-*.png'))],'article_image_edits':0,'owner_review':'NOT_REVIEWED'})
save(BASE/'checks/snapshot-index.json',{'snapshots':copies,'new_articles':0,'reason':'Deliverycoverage/replaypackaging addsnonewresearchfinding; nofillerL056','method_stays':'0.39','evolution_events_at_research_baseline':103,'formal_skill_export':'NOT_PERFORMED'})
print(json.dumps({'status':'HANDOFF_REGISTERED_CURRENT_ENTRY_FIXED','workflow_sources':len(v['sources']),'method':'0.39','new_posts':0,'public_file_edits':0}))
