"""R014 fixed-cell slicing and depth-labelled composition from real AI art.

The existing role/hash exporter owns clean export. Geometry supplies visibility
metadata only, never final RGB. No bbox recentering, per-frame fit or mirroring.
"""
from pathlib import Path
from datetime import datetime,timezone
import argparse,copy,hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event
read=lambda f:json.loads(f.read_text(encoding='utf-8'))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
rel=lambda f:f.relative_to(p).as_posix()
url=lambda f:'../'+rel(f)
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def event(key,stage,outputs,operation,checks=None):
 return record_event(p,{'event_id':f'R014-{version}-{stage.upper()}-{key}','round_id':'R014','actor':'root','action':'atk01','direction':'NW','frame':key,
  'stage':stage,'execution':'DONE','verdict':'REVIEW','run_label':'R014／atk01 NW完整八格','owner_review':{'status':'NOT_REVIEWED','source':None},
  'operation':operation,'reason':'保留完整來源與實際固定格座標；機械重播和美術／使用者接受分開。',
  'inputs':['evidence/experiments/R014/contracts/production-v1.json'],'outputs':[rel(f) for f in outputs],
  'checks':checks or [{'name':'actual_art_visual_review','verdict':'NOT_RUN'}]})

def depth_labels(key,actual_alpha):
 data=np.load(r/f'guides/{key}/depth-ids.npz');present=data['right_ids']>0
 front=present&(data['body_ids']>0)&(data['right_depth']>data['body_depth']+1e-8)
 back=present&~front
 # Nearest-source class extends beyond proxy contours onto actual AI outline.
 # Equidistant ambiguous pixels prefer back; unknown beyond32px stays flagged.
 labelled=present.copy();classes=front.copy();f=Image.fromarray((front*255).astype('uint8'));b=Image.fromarray((back*255).astype('uint8'))
 for distance in range(1,33):
  f=f.filter(ImageFilter.MaxFilter(3));b=b.filter(ImageFilter.MaxFilter(3))
  fa=np.array(f)>0;ba=np.array(b)>0;new=~labelled&(fa|ba);classes[new]=fa[new]&~ba[new];labelled|=new
 unknown=(actual_alpha>0)&~labelled
 return classes,{'guide_front_pixels':int(front.sum()),'actual_arm_pixels_assigned_front':int(((actual_alpha>0)&classes).sum()),
  'unclassified_actual_arm_pixels_beyond32px':int(unknown.sum()),'method':'nearestChebyshevsourceclass_frontback_32px_tiesback','not_guide_silhouette_clipping':True}

def main():
 contract=read(r/'contracts/production-v1.json');keys=contract['new_unique_phases'];timeline=read(p/'action-timeline.json')
 target=r/'composites'/version;target.mkdir(parents=True,exist_ok=False)
 layersroot=r/'formal-layers'/version;frames={};callrows=[]
 for role in ['BODY','RIGHT']:
  job=r/f'attempts/R014-NW-{role}-ATLAS-{attempt}';raw=job/'raw.png';response=read(job/'response.txt')
  assert raw.exists() and sha(raw)==sha(Path(response['raw_source'])),'Exact output-to-call source hash required.'
  image=Image.open(raw).convert('RGBA');w,h=image.size
  assert w%3==0 and h%2==0 and w//3==h//2,(role,'Atlas cannot be cut to declared square cells',image.size)
  cell=w//3;factor=1254/cell
  callrows.append({'role':role,'attempt':job.name,'raw_sha256':sha(raw),'size':[w,h],'cell':cell,'uniform_scale_to_final':factor,
    'authored_prompt_sha256':sha(job/'prompt.txt'),'actual_backing_image_model':response.get('exact_backing_image_model_if_exposed')})
  for index,key in enumerate(keys):
   box=[(index%3)*cell,(index//3)*cell,(index%3+1)*cell,(index//3+1)*cell]
   part=image.crop(tuple(box));folder=layersroot/key;folder.mkdir(parents=True,exist_ok=True)
   part.save(folder/f'{role}-native-cell.png');full=part.resize((1254,1254),Image.Resampling.LANCZOS);full.save(folder/f'{role}-complete.png')
   frames.setdefault(key,{})[role]={'path':folder/f'{role}-complete.png','native':folder/f'{role}-native-cell.png','job':job,'source_box':box,'scale':factor,'rgba':np.array(full)}
   if role=='BODY':
    event(key,'generate',[raw,job/'execution.json'],'完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。')
 for key in keys:
  row=frames[key];folder=layersroot/key;arm=row['RIGHT']['rgba'];front,vis=depth_labels(key,arm[:,:,3])
  backrgba=arm.copy();frontrgba=arm.copy();backrgba[front]=0;frontrgba[~front]=0
  assert np.array_equal(backrgba.astype('uint16')+frontrgba.astype('uint16'),arm.astype('uint16'))
  Image.fromarray(backrgba).save(folder/'RIGHT-back.png');Image.fromarray(frontrgba).save(folder/'RIGHT-front.png');Image.fromarray((front*255).astype('uint8')).save(folder/'RIGHT-front-visibility-mask.png')
  ordered=[('RIGHT-back',folder/'RIGHT-back.png'),('BODY',folder/'BODY-complete.png')]
  if frontrgba[:,:,3].any():ordered.append(('RIGHT-front',folder/'RIGHT-front.png'))
  layers=[{'id':name,'role':'FORMAL_AI_ART','source':rel(f),'sha256':sha(f),'paste_xy':[0,0]} for name,f in ordered]
  recipe={'id':f'{version}-{key}','version':version,'direction':'NW','frame':key,'canvas':[1254,1254],'pivot':contract['pivot'],'layers':layers,
   'forbidden_guide_raster_sha256':[sha(f) for f in (r/'guides').rglob('*.png')],
   'source_cells':{role:{'raw':rel(row[role]['job']/'raw.png'),'raw_sha256':sha(row[role]['job']/'raw.png'),'fixed_cell_box':row[role]['source_box'],
    'shared_uniform_scale':row[role]['scale'],'extra_translation':[0,0],'rotation':0,'reflection':False} for role in ['BODY','RIGHT']},
   'visibility':vis,'guide_is_metadata_only':True,'world_displacement':'RUNTIME_OWNED_NOT_BAKED','art_acceptance':'PENDING'}
  image,log=compose_locked(recipe,p);path=target/f'NW-{key}.png';image.save(path);recipe['final_sha256']=sha(path)
  replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(image),np.array(replay));log.update({'output_sha256':sha(path),'replay_RGBA_changed_pixels':0,'visibility':vis})
  put(target/f'NW-{key}.json',recipe);put(r/f'checks/{version}/{key}-export.json',log)
  event(key,'compose',[path,target/f'NW-{key}.json',r/f'checks/{version}/{key}-export.json'],'固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。',
   [{'name':'clean_RGBA_replay_and0guide','verdict':'PASS','source':rel(r/f'checks/{version}/{key}-export.json')},
    {'name':'actual_depth_join_visual_review','verdict':'NOT_RUN'}])
 # Explicit reuse: no regenerated F05 and no fictitious eighth unique image.
 for key,source in [('F05',r.parent/'R013/composites/R013-V003/NW-F05.png'),('F08',target/'NW-F01.png')]:
  path=target/f'NW-{key}.png';shutil.copyfile(source,path);assert sha(path)==sha(source)
  source_recipe=read(source.with_suffix('.json')) if key=='F05' else read(target/'NW-F01.json')
  recipe=copy.deepcopy(source_recipe);recipe.update({'id':f'{version}-{key}','version':version,'frame':key,'reuse':{'source':rel(source),'sha256':sha(source),'reason':'Retained reviewed shoe repair' if key=='F05' else 'Explicit return toF01;not independent generation'}})
  put(target/f'NW-{key}.json',recipe)
  event(key,'compose',[path,target/f'NW-{key}.json'],'逐byte保留R013-F05成品。' if key=='F05' else 'F08逐byte重用F01，來源與播放曝光分開計數。')
 contact=Image.new('RGBA',(2048,1104),'#eef2ef');dark=Image.new('RGBA',(2048,1104),'#202934');gif=[];manifest=[];font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18)
 for index,phase in enumerate(timeline['frames']):
  key=phase['id'];path=target/f'NW-{key}.png';image=Image.open(path).convert('RGBA');tile=image.resize((512,512),Image.Resampling.LANCZOS)
  for board,color in [(contact,'#21443d'),(dark,'#eef2ef')]:board.alpha_composite(tile,((index%4)*512,(index//4)*552));ImageDraw.Draw(board).text(((index%4)*512+10,(index//4)*552+516),key+' '+phase['phase'],font=font,fill=color)
  bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(tile);gif.append(bg.convert('RGB'))
  manifest.append({'id':key,'image':rel(path),'sha256':sha(path),'duration_ms':phase['duration_ms']})
 preview=r/'previews'/version;preview.mkdir(parents=True,exist_ok=True);contact.save(preview/'NW-contact-light.png');dark.save(preview/'NW-contact-dark.png')
 gif[0].save(preview/'NW-cycle.gif',save_all=True,append_images=gif[1:],duration=[v['duration_ms'] for v in manifest],loop=0,disposal=2)
 put(target/'sequence.json',{'action':'atk01','direction':'NW','frames':manifest,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in manifest],
  'total_duration_ms':sum(v['duration_ms'] for v in manifest),'unique_final_hashes':len({v['sha256'] for v in manifest}),'F08_F01_byte_identical':manifest[-1]['sha256']==manifest[0]['sha256'],'acceptance':'NOT_REVIEWED'})
 put(r/f'checks/{version}/call-source-and-fixed-cells.json',{'calls':callrows,'new_calls':2,'logical_frames':8,'unique_new_phases':6,'reused_previous_phase':'F05','repeated_exposure':'F08=F01'})
 print(json.dumps({'version':version,'frames':8,'new_calls':2,'milliseconds':745,'contact':str(preview/'NW-contact-light.png')}))

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--version',default='R014-V001');parser.add_argument('--attempt',default='A01');args=parser.parse_args();version=args.version;attempt=args.attempt;main()
