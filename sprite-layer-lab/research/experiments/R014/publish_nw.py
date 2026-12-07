"""Publish actual phase manifests into the existing single viewer, no placeholder frames."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,copy,hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
url=lambda f:'../'+f.relative_to(p).as_posix()
parser=argparse.ArgumentParser();parser.add_argument('--version',required=True);parser.add_argument('--status',default='DIAGNOSTIC_REVIEW');parser.add_argument('--note',required=True);args=parser.parse_args()
version=args.version;dest=r/'composites'/version;manifest=read(dest/'sequence.json');timeline=read(p/'action-timeline.json');frames=[]
for index,phase in enumerate(timeline['frames']):
 key=phase['id'];source=dest/f'NW-{key}.png';recipefile=dest/f'NW-{key}.json';recipe=read(recipefile)
 assert sha(source)==manifest['frames'][index]['sha256']
 layers=[{'id':item['id'],'label':item['id'],'image':'../'+item['source'],'sha256':item['sha256'],'paste_xy':item['paste_xy']} for item in recipe['layers']]
 diagnostics=[{'id':'guide','label':'本格色塊／僅導引','image':url(r/f'guides/{key}/color-shading.png')},
  {'id':'lineart','label':'本格線稿／幾何邊界','image':url(r/f'guides/{key}/lineart.png')},
  {'id':'complete-right-guide','label':'完整右臂與劍／3D幾何','image':url(r/f'guides/{key}/RIGHT.png')}]
 for role in ['BODY','RIGHT']:
  original=r/f'formal-layers/{version}/{key}/{role}-complete.png'
  if not original.exists():original=r/f'formal-layers/{version}/{key}'/('BODY-registered.png' if role=='BODY' else 'RIGHT-complete-registered.png')
  if not original.exists() and recipe.get('base_version'):original=r/f'formal-layers/{recipe["base_version"]}/{key}'/('BODY-registered.png' if role=='BODY' else 'RIGHT-complete-registered.png')
  if original.exists():diagnostics.append({'id':role.lower()+'-source','label':role+'完整2D來源／需審查','image':url(original)})
 full=r/f'formal-layers/{version}/{key}/FULL-source-cell.png'
 if full.exists():diagnostics.append({'id':'full-source','label':'實際完整人物來源','image':url(full)})
 frames.append({'id':key,'phase':phase['phase'],'duration_ms':phase['duration_ms'],'image':url(source),'composition_record':url(recipefile),
  'scene_mesh':'../'+recipe['scene_mesh'] if recipe.get('scene_mesh') else url(r/f'model/{key}-mesh.json'),'verdict':args.note,'note':phase['focal']+'；使用者接受另列。',
  'layers':layers,'diagnostics':diagnostics,'sources':[{'label':'本輪流程與實驗','path':url(r/'WORKFLOW.md')},
  {'label':'本輪契約','path':url(r/'contracts/production-v1.json')},{'label':'相位與實際來源序列','path':url(dest/'sequence.json')},
  {'label':'本格3D／FK資料','path':url(r/f'model/{key}-landmarks.json')}]+([{'label':'精確745ms動畫APNG','path':url(r/f'previews/{version}/NW-cycle.apng')},{'label':'原尺寸4x2圖集','path':url(dest/'NW-spritesheet-4x2.png')}] if (dest/'NW-spritesheet-4x2.png').exists() else []),
  'motion_reference':{'canvas':[1254,1254],'pivot':recipe['pivot'],'root_motion_owner':'RUNTIME','ground_y':recipe['pivot'][1]}})
entry={'id':version,'label':version+' · NW atk01八格／'+args.note,'artifact_kind':'MODEL_ART_DIAGNOSTIC','status':args.status,
 'review_ready':False,'method_version':'0.16','record':url(r/'00_README.md'),'scene_camera':'../evidence/experiments/R004/variants/V05/projection/camera.json',
 'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'同一Luna實際回圖；底層影像模型未公開。'},
 'directions':{'NW':{'status':args.status,'sequence_label':'atk01八相位／745ms／F08明確重用F01','note':args.note,'frames':frames,
  'preview_gif':url(r/f'previews/{version}/NW-cycle.gif'),'contact_sheet':url(r/f'previews/{version}/NW-contact-light.png')}},'owner_acceptance':'NOT_REVIEWED'}
path=p/'viewer/catalog.json';old=path.read_bytes();history=r/'history'/('catalog-before-'+version+'-'+hashlib.sha256(old).hexdigest()+'.json');history.write_bytes(old)
catalog=json.loads(old);assert not any(v['id']==version for v in catalog['versions']),'Keep published versions immutable;publishnewrevision.'
catalog['versions'].append(entry);path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(dest/'index.json').write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'published':version,'NW_frames':8,'other_directions_added':0,'owner_acceptance':'NOT_REVIEWED'},ensure_ascii=False))
