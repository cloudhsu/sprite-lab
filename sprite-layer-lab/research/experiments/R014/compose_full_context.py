"""Coherent full-context candidate; hidden 2D source coverage remains explicit."""
from pathlib import Path
import argparse,copy,hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
parser=argparse.ArgumentParser();parser.add_argument('--version',default='R014-V002');parser.add_argument('--job',default='R014-NW-FULL-CONTEXT-A01');args=parser.parse_args()
version=args.version;job=r/'attempts'/args.job;raw=job/'raw.png';response=read(job/'response.txt');assert sha(raw)==sha(Path(response['raw_source']))
im=Image.open(raw).convert('RGBA');w,h=im.size;assert w%3==0 and h%2==0 and w//3==h//2
cell=w//3;factor=1254/cell;contract=read(r/'contracts/production-v1.json');timeline=read(p/'action-timeline.json');dest=r/'composites'/version;dest.mkdir(parents=True,exist_ok=False)
for key in contract['new_unique_phases']:
 i=contract['new_unique_phases'].index(key);box=[(i%3)*cell,(i//3)*cell,(i%3+1)*cell,(i//3+1)*cell];folder=r/f'formal-layers/{version}/{key}';folder.mkdir(parents=True)
 native=folder/'FULL-native-cell.png';part=im.crop(box);part.save(native);source=folder/'FULL-source-cell.png';part.resize((1254,1254),Image.Resampling.LANCZOS).save(source)
 recipe={'id':f'{version}-{key}','version':version,'frame':key,'direction':'NW','canvas':[1254,1254],'pivot':contract['pivot'],
  'layers':[{'id':'COHERENT-VISIBLE-FIGURE','role':'FORMAL_AI_ART','source':rel(source),'sha256':sha(source),'paste_xy':[0,0]}],
  'forbidden_guide_raster_sha256':[sha(f) for f in (r/'guides').rglob('*.png')],
  'source_cell':{'raw':rel(raw),'raw_sha256':sha(raw),'fixed_box':box,'shared_scale':factor,'extra_translation':[0,0],'rotation':0,'reflection':False},
  'complete_occluded_2D_right_arm_sword':'MISSING_PENDING_CONTEXT_SOURCE','visible_part_partitions':'NOT_YET_SPLIT','art_acceptance':'NOT_REVIEWED'}
 final,log=compose_locked(recipe,p);output=dest/f'NW-{key}.png';final.save(output);recipe['final_sha256']=sha(output);put(dest/f'NW-{key}.json',recipe)
 replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(final),np.array(replay));log.update({'output_sha256':sha(output),'replay_RGBA_changed_pixels':0});put(r/f'checks/{version}/{key}-export.json',log)
 record_event(p,{'event_id':f'R014-{version}-COMPOSE-{key}','round_id':'R014','actor':'root','action':'atk01','direction':'NW','frame':key,'stage':'compose','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。','reason':'避免孤立右臂放大；完整隱藏RIGHT正式2D來源仍缺，不以可見圖冒充完整來源。',
  'inputs':[rel(raw),rel(r/'contracts/context-intervention-v1.json')],'outputs':[rel(output),rel(dest/f'NW-{key}.json')],
  'checks':[{'name':'exact_call_source_and0guide_replay','verdict':'PASS','source':rel(r/f'checks/{version}/{key}-export.json')},{'name':'complete_hidden_2D_source','verdict':'UNKNOWN'}]})
for key,source in [('F05',r.parent/'R013/composites/R013-V003/NW-F05.png'),('F08',dest/'NW-F01.png')]:
 output=dest/f'NW-{key}.png';shutil.copyfile(source,output);recipe=copy.deepcopy(read(source.with_suffix('.json')));recipe.update({'version':version,'frame':key,'reuse':{'source':rel(source),'sha256':sha(source),'not_new_generation':True}});put(dest/f'NW-{key}.json',recipe)
preview=r/'previews'/version;preview.mkdir(parents=True,exist_ok=True);boards={name:Image.new('RGBA',(2048,1104),color) for name,color in [('light','#eef2ef'),('dark','#202934')]};font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18);gif=[];frames=[];strip=Image.new('RGBA',(512*8,512))
for index,phase in enumerate(timeline['frames']):
 key=phase['id'];source=dest/f'NW-{key}.png';image=Image.open(source).convert('RGBA');tile=image.resize((512,512),Image.Resampling.LANCZOS);strip.alpha_composite(tile,(index*512,0))
 for name,board in boards.items():board.alpha_composite(tile,((index%4)*512,(index//4)*552));ImageDraw.Draw(board).text(((index%4)*512+10,(index//4)*552+516),key+' '+phase['phase'],font=font,fill='#21443d' if name=='light' else '#eef2ef')
 bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(tile);gif.append(bg.convert('RGB'))
 frames.append({'id':key,'image':rel(source),'sha256':sha(source),'duration_ms':phase['duration_ms']})
for name,board in boards.items():board.save(preview/f'NW-contact-{name}.png')
strip.save(preview/'NW-strip-512.png');gif[0].save(preview/'NW-cycle.gif',save_all=True,append_images=gif[1:],duration=[f['duration_ms'] for f in frames],loop=0,disposal=2)
put(dest/'sequence.json',{'action':'atk01','direction':'NW','frames':frames,'playback':[{'id':f['id'],'duration_ms':f['duration_ms']} for f in frames],
 'total_duration_ms':745,'unique_final_hashes':len({f['sha256'] for f in frames}),'F08_F01_byte_identical':frames[-1]['sha256']==frames[0]['sha256'],'complete_hidden_2D_sources':'PENDING','owner_acceptance':'NOT_REVIEWED'})
put(r/f'checks/{version}/raw-source.json',{'raw':rel(raw),'raw_sha256':sha(raw),'exact_source_hash_match':True,'size':[w,h],'cell':cell,'shared_scale':factor,'underlying_image_model':response.get('exact_backing_image_model_if_exposed')})
print(json.dumps({'version':version,'frames':8,'new_call_count_for_this_context':1,'hidden_sources':'PENDING','contact':str(preview/'NW-contact-light.png')}))
