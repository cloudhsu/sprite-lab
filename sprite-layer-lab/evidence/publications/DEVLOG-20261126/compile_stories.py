raise SystemExit('Historical batch initializer retired by MLAB-002. Refresh current TXT/PNG reader with python tools/devlog_series.py from repository root. No articles or images changed.')
"""One authored story source drives public TXT, card text and preview metadata.
Real evidence images are resized only; captions stay outside. No fabricated gameplay.
"""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,importlib,sys
r=Path(__file__).resolve().parent;p=r.parents[2];out=(p/Path((r/'output-path.txt').read_text(encoding='utf-8').strip())).resolve()
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
catalog=read(p/'viewer/catalog.json');stories=[]
def resolve(ref):
 if isinstance(ref,str):
  if ref.startswith('capture:'):return {'path':(r/'assets'/(ref.split(':',1)[1]+'.png')).relative_to(p).as_posix(),'kind':'REAL_VIEWER_CAPTURE','label':'固定地面基準的真實預覽' if 'ground' in ref else '同一格的圖層透視檢查'}
  return {'path':ref,'kind':'EXPERIMENT_IMAGE','label':'保留的開發試作'}
 version,direction,index,diagnostic=ref;entry=next(v for v in catalog['versions'] if v['id']==version);frame=entry['directions'][direction]['frames'][index]
 item=next(v for v in frame['diagnostics'] if v['id']==diagnostic) if diagnostic else frame
 return {'path':item['image'].removeprefix('../'),'kind':'GEOMETRY_GUIDE' if entry.get('artifact_kind')=='GEOMETRY_GUIDE' or diagnostic in ['foot-multiview','hand-views','arm-views'] else 'EXPERIMENT_IMAGE','label':item.get('label') if diagnostic else '保留的開發試作','source_version':version,'direction':direction,'frame':frame['id']}
def add(number,title,body,threads,**meta):
 assert len(threads)==3
 fb=title+'\n\n'+body.strip();tt=[f'{i+1}/{len(threads)} '+(title+'\n\n' if i==0 else '')+text for i,text in enumerate(threads)]
 assert max(map(len,tt))<=420,(number,list(map(len,tt)))
 folder=f'{number:02d}_{title.replace("，","_").replace("？","").replace("：","_")}'
 item={'number':number,'title':title,'folder':folder,'status':'draft','release_state':'NOT_PUBLISHED','facebook':fb,'threads':tt,'concept':meta['concept'],'problem':meta['problem'],'change':meta['change'],'remaining':meta['remaining'],'steps':meta['steps'],'lesson':meta['lesson'],'evidence':[resolve(x) for x in meta['refs']],'source_rounds':meta['rounds'],'counts':{'facebook_characters':len(fb),'threads_characters':[len(x) for x in tt]},'editorial_thread_ceiling':420}
 stories.append(item)
for name in ['stories_part1','stories_part2','stories_part3']:importlib.import_module(name).populate(add)
assert [v['number'] for v in stories]==list(range(1,23))
f=read(p/'evidence/experiments/R016/outcome.json');stats=read(p/'evidence/experiments/R016/statistics.json');timeline=read(p/'action-timeline.json');plan=read(p/'action-catalog.json');preview=read(p/'evidence/amendments/R016-A002/implementation.json')
assert f['actual_image_calls']==7 and f['returned_exact_images']==7 and f['logical_frames']==64 and f['repaired_frames']==48 and f['W_SW_retained_frames']==16
assert stats['source_calls_used_in_selected_art']==6 and stats['source_calls_not_selected']==1
assert len(timeline['frames'])==8 and read(p/'evidence/experiments/R014/outcome.json')['F08_F01_byte_identical']
assert preview['default_opacity']==0.5 and preview['new_image_calls']==0
assert next(a for a in plan['actions'] if a['id']=='idle')['proposed_frame_count']==3
assert all(next(a for a in plan['actions'] if a['id']==action)['status']=='PLANNED' for action in ['idle','move','dash','atk02','atk03','cast','hurt'])
special={'calls':f['actual_image_calls'],'returned':f['returned_exact_images'],'used':stats['source_calls_used_in_selected_art'],'unselected':stats['source_calls_not_selected'],'directions':8,'phases':len(timeline['frames']),'logical_frames':f['logical_frames'],'duration_ms':sum(v['duration_ms'] for v in timeline['frames']),'repaired':f['repaired_frames'],'retained':f['W_SW_retained_frames'],'preview_opacity':preview['default_opacity'],'idle_proposed':3}
sources=read(r/'source-receipt.json')['sources']
for source in sources:assert sha(p/source['path'])==source['sha256'],source['path']
for story in stories:
 folder=out/story['folder'];folder.mkdir(exist_ok=True)
 text=story['facebook']+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'+'\n\n'.join(story['threads'])+'\n'
 (folder/'發文內容.txt').write_text(text,encoding='utf-8-sig')
 story['source_receipts']=[v for v in sources if any('/'+name+'/' in v['path'] for name in story['source_rounds'] if name.startswith('R')) or ('preview' in story['source_rounds'] and v['path'].endswith('R016-A002/implementation.json'))]
 story['rebuild_command']='python evidence/publications/DEVLOG-20261126/build.py --story '+str(story['number'])
data={'id':'DEVLOG-20261126-STORIES-v1','created_utc':datetime.now(timezone.utc).isoformat(),'status':'UNPUBLISHED_DRAFT_PACKAGE','style_basis':'Current user wording and project developer-story preference; retrieval returned no suitable examples.','counts_basis':'Python len on final literal text;420 is this package editorial ceiling,not a platform cap.','roles':{'author':'user as development requester and visual defect reporter','sprite_generation':'existing Luna image-executor session','art_review':'existing Astra reviews recorded during experiments','prompt_code_ui':'root assistant','public_copy_and_card_layout':'root assistant','new_concept_images':'built-in image_gen;image backend not exposed'},'independent_editorial_review':'PENDING;previous Astra session is not listed as live;no replacement session created.','numeric_assertions':special,'stories':stories}
(r/'stories.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'stories':len(stories),'images_planned':len(stories)*6,'threads_max_characters':max(len(s) for x in stories for s in x['threads']),'facebook_range':[min(x['counts']['facebook_characters'] for x in stories),max(x['counts']['facebook_characters'] for x in stories)]}))
