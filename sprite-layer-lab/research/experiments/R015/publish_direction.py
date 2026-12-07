"""Append one immutable direction revision to the existing viewer."""
from pathlib import Path
import argparse,hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2];read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();url=lambda f:'../'+f.relative_to(p).as_posix()
def build(d,version,note):
 dest=r/f'composites/{version}';manifest=read(dest/f'{d}-sequence.json');timeline=read(p/'action-timeline.json');frames=[]
 for i,phase in enumerate(timeline['frames']):
  key=phase['id'];source=dest/f'{d}-{key}.png';recipefile=source.with_suffix('.json');recipe=read(recipefile);assert sha(source)==manifest['frames'][i]['sha256']
  sourcekey='F01' if key=='F08' else key;folder=r/f'formal-layers/{version}/{sourcekey}'
  diagnostics=[{'id':'guide','label':'本格3D色塊／僅導引','image':url(r/f'guides/{d}/{key}/color-shading.png')},{'id':'lineart','label':'本格線稿','image':url(r/f'guides/{d}/{key}/lineart.png')},{'id':'right-guide','label':'未遮擋完整右臂與劍／導引','image':url(r/f'guides/{d}/{key}/RIGHT-complete.png')}]
  for ident,label,file in [('body-source','BODY完整2D來源','BODY-export1254.png'),('right-source','完整RIGHT的2D來源','RIGHT-complete1254.png'),('right-front-mask','實際前後分類遮罩','RIGHT-front-mask512.png')]:
   if (folder/file).is_file():diagnostics.append({'id':ident,'label':label,'image':url(folder/file)})
  frames.append({'id':key,'phase':phase['phase'],'duration_ms':phase['duration_ms'],'image':url(source),'composition_record':url(recipefile),'scene_mesh':url(r/f'model/shared/{key}-mesh.json'),'verdict':note,'note':phase['focal'],'layers':[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256'],'paste_xy':v['paste_xy']} for v in recipe['layers']],'diagnostics':diagnostics,'sources':[{'label':'逐步工作流程','path':url(r/'WORKFLOW.md')},{'label':'本向來源／時間軸','path':url(dest/f'{d}-sequence.json')},{'label':'原尺寸4×2圖集','path':url(dest/f'{d}-spritesheet-4x2.png')},{'label':'精確745ms APNG','path':url(r/f'previews/{version}/{d}-cycle.apng')},{'label':'本格預期投影／非觀測','path':url(r/f'guides/{d}/{key}/landmarks.json')}],'motion_reference':{'canvas':[1254,1254],'pivot':recipe['pivot'],'root_motion_owner':'RUNTIME','ground_y':recipe['pivot'][1]}})
 return {'status':'ART_REVIEW','sequence_label':'atk01八相位／745ms／F08=F01','note':note,'frames':frames,'preview_gif':url(r/f'previews/{version}/{d}-cycle.gif'),'contact_sheet':url(r/f'previews/{version}/{d}-contact-light.png')}
def publish(d,version,note):
 direction=build(d,version,note);entry={'id':version,'label':f'{version} · {d} atk01八格／{note}','artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'ART_REVIEW','review_ready':False,'method_version':'0.16','record':url(r/'00_README.md'),'scene_camera':url(r/'model/camera.json'),'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'沿用同一Luna；底層影像模型未公開。'},'directions':{d:direction},'owner_acceptance':'NOT_REVIEWED'}
 catalogpath=p/'viewer/catalog.json';old=catalogpath.read_bytes();catalog=json.loads(old);assert all(v['id']!=version for v in catalog['versions']);h=r/'history';h.mkdir(exist_ok=True);(h/f'catalog-before-{version}-{hashlib.sha256(old).hexdigest()}.json').write_bytes(old);catalog['versions'].append(entry);catalogpath.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(r/f'composites/{version}/index.json').write_text(json.dumps(entry,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Published '+version)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('direction');a.add_argument('--version',required=True);a.add_argument('--note',default='試作／圖像審查中');args=a.parse_args();publish(args.direction,args.version,args.note)
