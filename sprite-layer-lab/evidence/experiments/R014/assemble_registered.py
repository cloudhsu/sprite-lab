"""R014 registered layers, F06 body hold, optional reviewed LEFT detail mask.

All final RGBA comes from real image calls / retained AI parts. Existing
compose_locked and depth-label code are reused; no geometry RGB is exported.
"""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path[:0]=[str(p/'tools'),str(r),str(r.parent/'R004')]
from export_locked_frame import compose_locked
from record_workflow_step import record_event
from compose_atlas import depth_labels
from pose3d_renderer import render_triangles,camera_project
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
def put(f,v):
 f.parent.mkdir(parents=True,exist_ok=True)
 with f.open('x',encoding='utf-8') as out:json.dump(v,out,ensure_ascii=False,indent=2);out.write('\n')
def same_shape_transform(im,scale,translation):
 tx,ty=translation
 return im.transform((1254,1254),Image.Transform.AFFINE,(1/scale,0,-tx/scale,0,1/scale,-ty/scale),resample=Image.Resampling.BICUBIC)
def skin_component(a):
 rgb=a[:,:,:3].astype('int16');mask=(a[:,:,3]>=64)&(rgb[:,:,0]>100)&(rgb[:,:,1]>60)&(rgb[:,:,0]-rgb[:,:,1]>8)&(rgb[:,:,0]-rgb[:,:,2]>20)
 comps,labels=qc._connected_components(mask,return_labels=True)
 candidates=[(i+1,v) for i,v in enumerate(comps) if v['size']>=3]
 if not candidates:raise ValueError('No meaningful hand skin component')
 def score(v):
  i,c=v;x0,y0,x1,y1=c['bbox'];d=np.linalg.norm(np.array([(x0+x1)/2,(y0+y1)/2])-[48,48]);return c['size']/(1+d/12)
 return labels==max(candidates,key=score)[0]
def apply_left_detail(native,key,folder):
 index=keys.index(key);mapping=leftlayout['mappings'][index];box=mapping['source_box'];raw=np.array(detail)
 tile=Image.fromarray(raw[(index//3)*512:(index//3+1)*512,(index%3)*512:(index%3+1)*512]);tile.save(folder/'LEFT-detail-native512.png')
 small=tile.resize((96,96),Image.Resampling.LANCZOS);new=np.array(small);old=np.array(native.crop(box));skin=skin_component(old)|skin_component(new)
 mask=np.array(Image.fromarray((skin*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))>0
 # Exact replacement, including transparent finger gaps; not alpha overlay.
 patched=old.copy();patched[mask]=new[mask];body=np.array(native);x0,y0,x1,y1=box;body[y0:y1,x0:x1]=patched
 before=np.array(native);delta=np.any(before!=body,axis=2);outside=delta.copy();outside[y0:y1,x0:x1]&=~mask
 assert not outside.any()
 small.save(folder/'LEFT-detail-inverse96.png');Image.fromarray((mask*255).astype('uint8')).save(folder/'LEFT-adoption-mask96.png');Image.fromarray(patched).save(folder/'LEFT-adopted96.png')
 return Image.fromarray(body),{'detail_raw':rel(detailjob/'raw.png'),'detail_raw_sha256':sha(detailjob/'raw.png'),'detail_fixed_cell':[index%3,index//3],
  'target_native_box':box,'inverse_scale':96/512,'mask':'unionold/newhand_skin_components_dilate2nativepixels','changed_pixels':int(delta.sum()),'outside_mask_RGBA_difference':0,
  'new_hand_anatomy_acceptance':'REVIEW','no_per_hand_rotation_or_mirroring':True}
def make_hold_guide():
 dest=r/'model/variants/F06-body-hold.json'
 if dest.exists():return dest
 f5=read(r/'model/F05-mesh.json');f6=read(r/'model/F06-mesh.json');j5=read(r/'model/F05-landmarks.json')['joints'];j6=read(r/'model/F06-landmarks.json')['joints']
 offset=np.array(j5['Rshoulder'])-j6['Rshoulder'];parts=[copy.deepcopy(m) for m in f5['parts'] if m['group']=='BODY']
 for m in f6['parts']:
  if m['group']!='RIGHT_ARM_SWORD':continue
  m=copy.deepcopy(m);m['vertices']=(np.array(m['vertices'])+offset).tolist();parts.append(m)
 put(dest,{'frame':'F06','parts':parts,'modification':'F05BODYholdplusF06RIGHTwhole3Dtranslationatshoulder;constantarm/bladelengths','whole_right_translation_world':offset.tolist()})
 camera=read(r/'model/F05-landmarks.json')['camera'];rgba,_,_=render_triangles(parts,lambda v:camera_project(v,135,30),1254,camera['scale_px_per_unit']*1254/512,np.array(camera['origin'])*1254/512)
 path=r/'guides/variants/F06-body-hold.png';path.parent.mkdir(parents=True,exist_ok=True);Image.fromarray(rgba).save(path)
 return dest

parser=argparse.ArgumentParser();parser.add_argument('--version',required=True);parser.add_argument('--left-detail',action='store_true');args=parser.parse_args();version=args.version
contract=read(r/'contracts/production-v1.json');keys=contract['new_unique_phases'];timeline=read(p/'action-timeline.json');proxies=read(r/'contracts/registration-proxies.json')
before=read(r/'checks/style-registration-before-BODY-v2.json');registration={v['frame']:v for v in before['rows']};sharedscale=before['constant_scale_from_F05_hair_pixel_area_over_sixphase_median']
dest=r/'composites'/version;dest.mkdir(parents=True,exist_ok=False);folderbase=r/'formal-layers'/version;folderbase.mkdir(parents=True)
if args.left_detail:
 detailjob=r/'attempts/R014-NW-LEFT-HAND-DETAIL-A01';response=read(detailjob/'response.txt');assert sha(detailjob/'raw.png')==sha(Path(response['raw_source']))
 detail=Image.open(detailjob/'raw.png').convert('RGBA');assert detail.size==(1536,1024);leftlayout=read(r/'contracts/LEFT-hand-detail-layout.json')
 helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py');spec=importlib.util.spec_from_file_location('shared_cc',helper);qc=importlib.util.module_from_spec(spec);spec.loader.exec_module(qc)
holdguide=make_hold_guide();checks=[]
for key in keys:
 folder=folderbase/key;folder.mkdir(parents=True)
 if key=='F06':
  original=read(r.parent/'R013/composites/R013-V003/NW-F05.json');bodyrecipe=copy.deepcopy(original);bodyrecipe['layers']=[v for v in bodyrecipe['layers'] if v['id']!='RIGHT-ARM']
  body,bodylog=compose_locked(bodyrecipe,p);body.save(folder/'BODY-before-registration.png');body_scale=1.;body_T=[0.,0.];target=np.array(proxies['F06_body_hold_far_plate_center_1254'])
  left_adoption={'status':'NOT_ADOPTED_F05_LEFT_PRESERVED'};put(folder/'BODY-hold-subcomposition.json',{'source_recipe':rel(r.parent/'R013/composites/R013-V003/NW-F05.json'),'retained_layers':bodyrecipe['layers'],'source_reads':bodylog,
   'scope':'F05body/emptyLEFT/boots/calfrepairhold95ms;RIGHTnewF06;slightoriginalbody leanchange omittedexplicitly'})
 else:
  source=r/f'formal-layers/R014-V001/{key}/BODY-native-cell.png';native=Image.open(source).convert('RGBA');left_adoption={'status':'NOT_APPLIED'}
  if args.left_detail:native,left_adoption=apply_left_detail(native,key,folder)
  native.save(folder/'BODY-native512-used.png');body_scale=sharedscale;body_T=registration[key]['proposed_whole_figure_registration']['translation_xy']
  body=same_shape_transform(native.resize((1254,1254),Image.Resampling.LANCZOS),body_scale,body_T)
  target=np.array(proxies['BODY_far_plate_center_native'][key])*1254/512*body_scale+body_T
 body.save(folder/'BODY-registered.png')
 complete=r/f'derived/RIGHT-CONTEXT-A02-EDGES/{key}-complete.png';arm=Image.open(complete).convert('RGBA');a=np.array(arm)
 sourceanchor=np.array(proxies['RIGHT_sleeve_root_center_native'][key])*1254/512;idealT=target-sourceanchor;armT=np.rint(idealT).astype(int)
 classes,vis=depth_labels(key,np.where(a[:,:,3]>=40,a[:,:,3],0).astype('uint8'));vis['classification_observed_alpha_threshold']=40
 back=a.copy();front=a.copy();back[classes]=0;front[~classes]=0;assert np.array_equal(back.astype('uint16')+front.astype('uint16'),a.astype('uint16'))
 layerpaths=[]
 for name,pixels in [('RIGHT-back',back),('RIGHT-front',front)]:
  image=Image.new('RGBA',(1254,1254));image.alpha_composite(Image.fromarray(pixels),tuple(int(v) for v in armT));path=folder/(name+'.png');image.save(path)
  if name=='RIGHT-back' or np.array(image)[:,:,3].any():layerpaths.append((name,path))
 full=Image.new('RGBA',(1254,1254));full.alpha_composite(arm,tuple(int(v) for v in armT));full.save(folder/'RIGHT-complete-registered.png')
 ordered=[layerpaths[0],('BODY-registered',folder/'BODY-registered.png')]+layerpaths[1:]
 layers=[{'id':name,'role':'FORMAL_AI_ART','source':rel(path),'sha256':sha(path),'paste_xy':[0,0]} for name,path in ordered]
 recipe={'id':f'{version}-{key}','version':version,'frame':key,'direction':'NW','canvas':[1254,1254],'pivot':contract['pivot'],'layers':layers,
  'forbidden_guide_raster_sha256':[sha(f) for f in (r/'guides').rglob('*.png')],
  'BODY_registration':{'source':rel(source) if key!='F06' else rel(folder/'BODY-hold-subcomposition.json'),'scale':body_scale,'translation_xy':body_T,
   'reference':'R013-F05hairareaandRIGHTheel/soleproxy','source_raw_layout_verdict':'FAIL_SCALE_DRIFT_RETAINED','not_anatomical_bone_fit':True},
  'RIGHT_registration':{'source':rel(complete),'source_sha256':sha(complete),'scale':1,'whole_translation_xy':armT.tolist(),'unrounded_proxy_translation_xy':idealT.tolist(),
   'source_sleeve_proxy_native':proxies['RIGHT_sleeve_root_center_native'][key],'target_plate_proxy_1254':target.tolist(),'not_a_true_joint':True,'no_bone_or_blade_stretch':True},
  'LEFT_detail_adoption':left_adoption,'visibility':vis,'complete_RIGHT_source_preserved':rel(complete),'RIGHT_hand_side':'UNKNOWN','RIGHT_hilt_axis':'REVIEW',
  'scene_mesh':rel(holdguide) if key=='F06' else rel(r/f'model/{key}-mesh.json'),'guide_is_not_final_RGBA':True,'owner_acceptance':'NOT_REVIEWED'}
 final,log=compose_locked(recipe,p);output=dest/f'NW-{key}.png';final.save(output);recipe['final_sha256']=sha(output);put(dest/f'NW-{key}.json',recipe)
 replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(final),np.array(replay));log.update({'output_sha256':sha(output),'replay_RGBA_difference_pixels':0,'LEFT_detail_adoption':left_adoption,'visibility':vis});put(r/f'checks/{version}/{key}-export.json',log)
 checks.append({'frame':key,'BODY_scale':body_scale,'BODY_translation':body_T,'RIGHT_whole_translation':armT.tolist(),'actual_final_sha256':sha(output),'LEFT_adoption':left_adoption})
 record_event(p,{'event_id':f'R014-{version}-COMPOSE-{key}','round_id':'R014','actor':'root','action':'atk01','direction':'NW','frame':key,'stage':'compose','execution':'DONE','verdict':'REVIEW',
  'owner_review':{'status':'NOT_REVIEWED','source':None},'run_label':'R014／atk01 NW完整八格','operation':'共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。'+('採局部LEFT高解析mask。' if args.left_detail else ''),
  'reason':'不逐骨縮放、扭手或縮劍；正式像素來自AI來源。定位與重播通過不代表手別/投影/整段已接受。',
  'inputs':[rel(r/'contracts/registration-proxies.json'),rel(complete)],'outputs':[rel(output),rel(dest/f'NW-{key}.json')],
  'checks':[{'name':'transparent_canvas0guide_replay','verdict':'PASS','source':rel(r/f'checks/{version}/{key}-export.json')},{'name':'right_hand_anatomy','verdict':'UNKNOWN'}]})
for key,source in [('F05',r.parent/'R013/composites/R013-V003/NW-F05.png'),('F08',dest/'NW-F01.png')]:
 output=dest/f'NW-{key}.png';shutil.copyfile(source,output);recipe=copy.deepcopy(read(source.with_suffix('.json')));recipe.update({'version':version,'frame':key,'reuse':{'source':rel(source),'sha256':sha(source),'no_new_generation':True}});put(dest/f'NW-{key}.json',recipe)
preview=r/'previews'/version;preview.mkdir(parents=True,exist_ok=True);boards={name:Image.new('RGBA',(2048,1104),color) for name,color in [('light','#eef2ef'),('dark','#202934')]};font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',18);gif=[];apng=[];frames=[];strip=Image.new('RGBA',(4096,512));sheet=Image.new('RGBA',(5016,2508))
for index,phase in enumerate(timeline['frames']):
 key=phase['id'];source=dest/f'NW-{key}.png';image=Image.open(source).convert('RGBA');tile=image.resize((512,512),Image.Resampling.LANCZOS);strip.alpha_composite(tile,(index*512,0));sheet.alpha_composite(image,((index%4)*1254,(index//4)*1254));apng.append(tile)
 for name,board in boards.items():board.alpha_composite(tile,((index%4)*512,(index//4)*552));ImageDraw.Draw(board).text(((index%4)*512+10,(index//4)*552+516),key+' '+phase['phase'],font=font,fill='#21443d' if name=='light' else '#eef2ef')
 bg=Image.new('RGBA',(512,512),'#eef2ef');bg.alpha_composite(tile);gif.append(bg.convert('RGB'));frames.append({'id':key,'image':rel(source),'sha256':sha(source),'duration_ms':phase['duration_ms']})
for name,board in boards.items():board.save(preview/f'NW-contact-{name}.png')
strip.save(preview/'NW-strip-512.png');sheet.save(dest/'NW-spritesheet-4x2.png');durations=[f['duration_ms'] for f in frames]
apng[0].save(preview/'NW-cycle.apng',format='PNG',save_all=True,append_images=apng[1:],duration=durations,loop=0,disposal=1,blend=0)
gif[0].save(preview/'NW-cycle.gif',save_all=True,append_images=gif[1:],duration=durations,loop=0,disposal=2)
animation=Image.open(preview/'NW-cycle.apng');actual=[]
for i in range(animation.n_frames):animation.seek(i);actual.append(animation.info.get('duration'))
assert actual==durations,(actual,durations)
put(dest/'sequence.json',{'action':'atk01','direction':'NW','frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],'total_duration_ms':745,
 'unique_final_hashes':len({v['sha256'] for v in frames}),'F08_F01_byte_identical':frames[-1]['sha256']==frames[0]['sha256'],
 'APNG_duration_read_back_ms':actual,'APNG_total_ms':sum(actual),'GIF_timing':'10msformatquantization;HTML/APNGuseexact745ms','owner_acceptance':'NOT_REVIEWED','right_hand_anatomy':'UNKNOWN',
 'F06_body_hold':'F05body/left/bootsheld95ms,newRIGHTfollows;originalslightbody leanchangeomittedexplicitly'})
put(r/f'checks/{version}/registration-applied.json',{'source_before':'checks/style-registration-before-BODY-v2.json','scale_constant_for_new_BODY':sharedscale,'rows':checks,'scope':'Actualwrittenartifacts;referenceproxyfitnotindependentbonevalidation.'})
print(json.dumps({'version':version,'frames':8,'APNGtiming':actual,'RIGHT_source_anatomy':'UNKNOWN','left_detail_applied':args.left_detail,'new_generation_calls':0}))
