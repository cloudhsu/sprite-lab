"""Round-specific fixed rectangular atlas restoration and real-pixel composition.

Reuse shared key_magenta, project compose_locked, stage recorder, and per-phase
triangle depth IDs. No rendering code is allowed to supply final RGB.
"""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
from record_workflow_step import record_event
from resolve_image_source import resolve_image_source
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def stage(d,key,stage,outputs,operation,checks=None,tag='V001'):
 return record_event(p,{'event_id':f'R015-{d}-{tag}-{stage}-{key}','round_id':'R015','actor':'root','action':'atk01','direction':d,'frame':key,'stage':stage,'execution':'DONE','verdict':'REVIEW','run_label':f'R015／atk01 {d}八格','owner_review':{'status':'NOT_REVIEWED','source':None},'operation':operation,'reason':'機械來源、動作連續性與美術／手別／使用者接受分開。','inputs':[rel(r/'contracts/production-v1.json')],'outputs':[rel(f) for f in outputs],'checks':checks or [{'name':'actual_anatomy','verdict':'UNKNOWN'}]})
def depth_classes(d,key,alpha,bodyalpha=None,surface_depth=False):
 data=np.load(r/f'guides/{d}/{key}/depth-ids.npz');present=data['right_ids']>0
 if surface_depth:
  from scipy.ndimage import distance_transform_edt
  rd,ri=distance_transform_edt(~present,return_indices=True);bd,bi=distance_transform_edt(data['body_ids']==0,return_indices=True)
  rz=data['right_depth'][tuple(ri)];bz=data['body_depth'][tuple(bi)];classes=rz>bz+1e-7;known=(rd<=24)&(bd<=24)
  overlap=(alpha>0)&(bodyalpha>0);unknown=overlap&~known
  return classes,{'method':'v2:nearest-surface scalar Z to actual BODY/RIGHT alpha;Euclidean24nativepx,scipy.ndimage.distance_transform_edt;not binary proxy-overlap extrapolation','actual_overlap_pixels':int(overlap.sum()),'actual_front_overlap_pixels':int((overlap&classes).sum()),'actual_back_overlap_pixels':int((overlap&~classes).sum()),'unclassified_actual_overlap_beyond24native':int(unknown.sum()),'limits':'Stylized art is not 3D surface reconstruction;nearest Z is an approximation and joins require visual review.'}
 front=present&(data['body_ids']>0)&(data['right_depth']>data['body_depth']+1e-8);back=present&~front
 labelled=present.copy();classes=front.copy();f=Image.fromarray((front*255).astype('uint8'));b=Image.fromarray((back*255).astype('uint8'))
 for distance in range(1,25):
  f=f.filter(ImageFilter.MaxFilter(3));b=b.filter(ImageFilter.MaxFilter(3));fa=np.array(f)>0;ba=np.array(b)>0;new=~labelled&(fa|ba);classes[new]=fa[new]&~ba[new];labelled|=new
 return classes,{'method':'nearest native512 Chebyshev source class,24px,ties back;not contour clipping','guide_front_pixels':int(front.sum()),'actual_front_pixels':int(((alpha>0)&classes).sum()),'unclassified_actual_arm_pixels_beyond24native':int(((alpha>0)&~labelled).sum())}
def previews(d,version):
 dest=r/f'composites/{version}';preview=r/f'previews/{version}';preview.mkdir(parents=True,exist_ok=True);timeline=read(p/'action-timeline.json');frames=[]
 boards={n:Image.new('RGBA',(2048,1104),c) for n,c in [('light','#eef2ef'),('dark','#202934'),('saturated','#007f7f')]};sheet=Image.new('RGBA',(5016,2508));apng=[];gif=[];font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18)
 for i,phase in enumerate(timeline['frames']):
  key=phase['id'];source=dest/f'{d}-{key}.png';im=Image.open(source).convert('RGBA');tile=im.resize((512,512),Image.Resampling.LANCZOS);apng.append(tile);sheet.alpha_composite(im,((i%4)*1254,(i//4)*1254))
  for name,board in boards.items():board.alpha_composite(tile,((i%4)*512,(i//4)*552));ImageDraw.Draw(board).text(((i%4)*512+10,(i//4)*552+516),key+' '+phase['phase'],font=font,fill='#21443d' if name=='light' else '#eef2ef')
  bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(tile);gif.append(bg.convert('RGB'));frames.append({'id':key,'image':rel(source),'sha256':sha(source),'duration_ms':phase['duration_ms']})
 for name,board in boards.items():board.save(preview/f'{d}-contact-{name}.png')
 sheet.save(dest/f'{d}-spritesheet-4x2.png');durations=[v['duration_ms'] for v in frames]
 apng[0].save(preview/f'{d}-cycle.apng',format='PNG',save_all=True,append_images=apng[1:],duration=durations,loop=0,disposal=1,blend=0)
 gif[0].save(preview/f'{d}-cycle.gif',save_all=True,append_images=gif[1:],duration=durations,loop=0,disposal=2)
 anim=Image.open(preview/f'{d}-cycle.apng');actual=[]
 for i in range(anim.n_frames):anim.seek(i);actual.append(anim.info.get('duration'))
 assert actual==durations,(d,actual,durations)
 put(dest/f'{d}-sequence.json',{'action':'atk01','direction':d,'frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],'APNG_duration_read_back_ms':actual,'total_duration_ms':sum(durations),'unique_final_hashes':len({v['sha256'] for v in frames}),'F08_F01_byte_identical':frames[-1]['sha256']==frames[0]['sha256'],'GIF_timing':'10msformatquantization;HTML/APNGuseexact745ms','art_acceptance':'NOT_REVIEWED','world_translation':'RUNTIME_OWNED_NOT_BAKED'})
def main(d,version,registered=False,edge_repair=False,surface_depth=False,shoulder_joins=False,shoulder_policy='v1',source_overrides=None):
 contract=read(r/'contracts/production-v1.json');layout=read(r/f'contracts/layout-{d}.json')
 if source_overrides:
  packet=read(r/source_overrides);assert packet['direction']==d
  for rows in packet['sources'].values():
   for item in rows.values():assert sha(p/item['path'])==item['sha256'] and Image.open(p/item['path']).size==(512,512)
 dest=r/f'composites/{version}';dest.mkdir(parents=True,exist_ok=False);base=r/f'formal-layers/{version}';base.mkdir(parents=True)
 helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_pixels.py');spec=importlib.util.spec_from_file_location('shared_pixels',helper);pixels=importlib.util.module_from_spec(spec);spec.loader.exec_module(pixels)
 snapshots=base/'pipeline-snapshots';snapshots.mkdir()
 for file in [Path(__file__),r/'source_edge_rejoin.py',r/'derive_registration.py',r/'shoulder_visibility.py',p/'tools/export_locked_frame.py']:shutil.copyfile(file,snapshots/file.name)
 sources={};calls=[]
 for role in ['BODY','RIGHT']:
  job=r/f'attempts/R015-{d}-{role}-A01';raw=job/'raw.png';response=read(job/'response.txt');source,provenance=resolve_image_source(job);assert sha(raw)==sha(source),'Output to call mapping required'
  image=Image.open(raw).convert('RGBA');w,h=image.size;gx,gy=layout[role+'_grid'];cw,ch=w//gx,h//gy
  assert w%gx==0 and h%gy==0 and abs(cw/ch-(1 if role=='BODY' else .75))<1e-9,(role,'wrong cell aspect',image.size)
  a=np.array(image);mask=np.zeros(a.shape[:2],bool)
  if role=='RIGHT':
   clean=pixels.key_magenta(a.copy(),90,160);mask=np.any(a!=clean,axis=2)&(a[:,:,3]>0);assert not (np.any(a!=clean,axis=2)&(clean[:,:,3]>0)).any(),'Do not repaint retained visible pixels';clean[clean[:,:,3]==0]=0;image=Image.fromarray(clean)
   image.save(base/'RIGHT-keyed-atlas.png');Image.fromarray((mask*255).astype('uint8')).save(base/'RIGHT-removed-context-mask.png')
  # Keep all strong source pixels; only remove distant low-alpha haze.
  before=np.array(image);solid=Image.fromarray(((before[:,:,3]>=180)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9));outside=np.array(solid)==0;clean=before.copy();removed=outside&(clean[:,:,3]>0)&(clean[:,:,3]<64);clean[removed]=0
  Image.fromarray((removed*255).astype('uint8')).save(base/f'{role}-removed-low-alpha-haze-mask.png');image=Image.fromarray(clean)
  calls.append({'role':role,'job':job.name,'raw_sha256':sha(raw),'source_call_match':True,'source_provenance':provenance,'size':[w,h],'cell':[cw,ch],'inverse_uniform_scale_to512':512/ch,'removed_key_pixels':int(mask.sum()),'removed_distant_haze_pixels':int(removed.sum()),'haze_policy':'alpha<64 AND beyond4px of alpha>=180;retained visible RGB unchanged','helper_sha256':sha(helper) if role=='RIGHT' else None,'backing_image_model':response.get('exact_backing_image_model_if_exposed')})
  for i,key in enumerate(layout[role.lower()+'_frame_order']):
   box=[(i%gx)*cw,(i//gx)*ch,(i%gx+1)*cw,(i//gx+1)*ch];native=image.crop(box);folder=base/key;folder.mkdir(exist_ok=True);native.save(folder/f'{role}-source-cell.png')
   # Restore fixed crop with ONE uniform transform; rectangular RIGHT is not stretched to square.
   full=Image.new('RGBA',(512,512));native=native.resize((512 if role=='BODY' else 384,512),Image.Resampling.LANCZOS);full.alpha_composite(native,(0 if role=='BODY' else layout['RIGHT_crop_x0_in_full512'],0));full.save(folder/f'{role}-restored512.png')
   if role=='RIGHT' and edge_repair:
    from source_edge_rejoin import rejoin
    fixed,changed,receipt=rejoin(np.array(full));full=Image.fromarray(fixed);full.save(folder/'RIGHT-edge-rejoined512.png');Image.fromarray((changed*255).astype('uint8')).save(folder/'RIGHT-source-RGB-copy-mask512.png');put(folder/'RIGHT-source-RGB-copy.json',receipt)
   sources.setdefault(key,{})[role]={'image':full,'path':folder/('RIGHT-edge-rejoined512.png' if role=='RIGHT' and edge_repair else f'{role}-restored512.png'),'raw':raw,'cell_box':box,'inverse_x0':0 if role=='BODY' else layout['RIGHT_crop_x0_in_full512'],'uniform_scale':1254/ch}
   stage(d,key,'generate',[raw,job/'execution.json'],'實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。',tag=version+'-'+role)
 registrations={}
 if registered:
  reg=read(r/f'contracts/registration-{d}.json')
  for key in layout['body_frame_order']:
   source=sources[key]['BODY'];scale=reg['BODY_shared_uniform_scale'];tx,ty=reg['BODY_translation_native512'][key];source['unregistered_path']=source['path'];im=source['image'].transform((512,512),Image.Transform.AFFINE,(1/scale,0,-tx/scale,0,1/scale,-ty/scale),resample=Image.Resampling.BICUBIC);path=base/key/'BODY-registered512.png';im.save(path);source.update({'image':im,'path':path,'additional_uniform_scale':scale,'whole_translation_native512':[tx,ty]});registrations[key]={'scale':scale,'translation_native512':[tx,ty]}
 if source_overrides:
  path=r/source_overrides;packet=read(path);assert packet['direction']==d
  for role,rows in packet['sources'].items():
   for key,item in rows.items():
    file=p/item['path'];assert sha(file)==item['sha256'];im=Image.open(file).convert('RGBA');assert im.size==(512,512);prior=sources[key][role];before={k:rel(v) if isinstance(v,Path) else v for k,v in prior.items() if k!='image'};prior.update({'image':im,'path':file,'override_contract':rel(path),'override_contract_sha256':sha(path),'override_reason':item['reason'],'source_before_override':before})
    if item.get('raw'):prior['raw']=p/item['raw']
 # F06 BODY explicitly shares F05's exact 2D pixels; not the BODY sixth slot (F07).
 sources['F06']['BODY']=sources['F05']['BODY']
 deny=[sha(f) for f in (r/'guides'/d).rglob('*.png')]
 for key in [f'F{i:02}' for i in range(1,8)]:
  folder=base/key;body=sources[key]['BODY'];right=sources[key]['RIGHT'];a=np.array(right['image']);classes,visibility=depth_classes(d,key,a[:,:,3],np.array(body['image'])[:,:,3],surface_depth)
  if shoulder_joins:
   from shoulder_visibility import apply
   Image.fromarray((classes*255).astype('uint8')).save(folder/'RIGHT-front-mask-before-shoulder512.png');classes,receipt,delta=apply(key,classes,np.array(body['image']),d,shoulder_policy);visibility['actual_shoulder_override']=receipt;Image.fromarray((delta*255).astype('uint8')).save(folder/'shoulder-visibility-changed512.png');put(folder/'shoulder-visibility-receipt.json',receipt)
  back=a.copy();front=a.copy();back[classes]=0;front[~classes]=0;assert np.array_equal(back.astype('uint16')+front.astype('uint16'),a.astype('uint16'))
  layers=[]
  for name,im in [('RIGHT-back',Image.fromarray(back)),('BODY',body['image']),('RIGHT-front',Image.fromarray(front))]:
   path=folder/(name+'-export1254.png');im.resize((1254,1254),Image.Resampling.LANCZOS).save(path)
   if name!='RIGHT-front' or front[:,:,3].any():layers.append({'id':name,'role':'FORMAL_AI_ART','source':rel(path),'sha256':sha(path),'paste_xy':[0,0]})
  right['image'].resize((1254,1254),Image.Resampling.LANCZOS).save(folder/'RIGHT-complete1254.png');Image.fromarray((classes*255).astype('uint8')).save(folder/'RIGHT-front-mask512.png')
  recipe={'id':version+'-'+key,'version':version,'direction':d,'frame':key,'canvas':[1254,1254],'pivot':contract['pivot'],'layers':layers,'forbidden_guide_raster_sha256':deny,'source_cells':{role:{k:rel(v) if isinstance(v,Path) else v for k,v in source.items() if k!='image'} for role,source in [('BODY',body),('RIGHT',right)]},'visibility':visibility,'scene_mesh':rel(r/f'model/shared/{key}-mesh.json'),'registration':registrations.get('F05' if key=='F06' else key,'FIXED_CELL_NO_EXTRA_TRANSFORM'),'F06_BODY_source_phase':'F05' if key=='F06' else key,'handedness':'UNKNOWN_REQUIRES_ACTUAL_PIXEL_REVIEW','owner_acceptance':'NOT_REVIEWED','world_displacement':'RUNTIME_OWNED_NOT_BAKED'}
  final,log=compose_locked(recipe,p);output=dest/f'{d}-{key}.png';final.save(output);recipe['final_sha256']=sha(output);put(output.with_suffix('.json'),recipe);replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(final),np.array(replay));log.update({'output_sha256':sha(output),'replay_changed_RGBA_pixels':0,'visibility':visibility});check=r/f'checks/{version}/{key}-export.json';put(check,log)
  stage(d,key,'compose',[output,output.with_suffix('.json'),check],'先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。',[{'name':'clean_RGBA_replay0guide','verdict':'PASS','source':rel(check)},{'name':'art_join_and_anatomy','verdict':'UNKNOWN'}],tag=version)
 output=dest/f'{d}-F08.png';shutil.copyfile(dest/f'{d}-F01.png',output);recipe=copy.deepcopy(read(dest/f'{d}-F01.json'));recipe.update({'id':version+'-F08','frame':'F08','reuse':{'source':rel(dest/f'{d}-F01.png'),'sha256':sha(output),'no_new_call':True}});put(output.with_suffix('.json'),recipe)
 stage(d,'F06','generate',[sources['F05']['BODY']['path']],'F06身體沿用本向F05完整BODY；右臂取獨立F06。',tag=version+'-hold')
 stage(d,'F08','generate',[output],'F08逐byte重用F01，曝光數與產圖呼叫數分開。',tag=version)
 stage(d,'F08','compose',[output,output.with_suffix('.json')],'F08逐byte重用F01，回原始站姿。',tag=version)
 previews(d,version);put(r/f'checks/{version}/call-source-and-layout.json',{'baseline_atlas_calls':calls,'additional_source_override_contract':rel(r/source_overrides) if source_overrides else None,'logical_frames':8,'baseline_body_cells':6,'baseline_right_cells':7,'F06_BODY':'F05','F08':'F01','fixed_cell512_crop_restored':True,'no_anisotropic_scaling':True,'new_image_calls_in_this_process':0})
 print(json.dumps({'direction':d,'version':version,'frames':8,'baseline_atlas_calls':2,'source_override_contract':source_overrides,'new_image_calls_in_this_process':0,'actual_acceptance':'NOT_REVIEWED'}))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('direction');a.add_argument('--version');a.add_argument('--registered',action='store_true');a.add_argument('--edge-repair',action='store_true');a.add_argument('--surface-depth',action='store_true');a.add_argument('--shoulder-joins',action='store_true');a.add_argument('--shoulder-policy',default='v1');a.add_argument('--source-overrides');args=a.parse_args();main(args.direction,args.version or f'R015-{args.direction}-V001',args.registered,args.edge_repair,args.surface_depth,args.shoulder_joins,args.shoulder_policy,args.source_overrides)
