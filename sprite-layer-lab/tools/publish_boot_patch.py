"""Parameterised successor to R009's frozen paired-boot adoption recipe.

Only real image-model pixels are adopted. Existing 2D layers, fixed inverse tile
coordinates, replacement masks and clean-canvas export are reused. Each version
is written once; provenance and unresolved flags are retained.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from datetime import datetime,timezone
import argparse,copy,hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from export_locked_frame import compose_locked

def publish(project,round_id,attempt_id,version,base_attempt=None,collar_contract=None):
 p=relocate(Path(project)).resolve();r=relocate(p/'evidence/experiments'/round_id);r8=r.parent/'R008';job=r/'attempts'/attempt_id
 sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();url=lambda f:'../'+lab_relative(f, p).as_posix()
 def put(path,value):
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
 raw=job/'raw.png';response=json.loads((job/'response.txt').read_text(encoding='utf-8'));assert sha(raw)==sha(relocate(Path(response['raw_source'])))
 im=Image.open(raw).convert('RGBA');assert im.size==(1254,1254),'Measure/calibrate changed raw layout before adoption'
 refinement=None;base_raw=raw
 if base_attempt:
  assert collar_contract,'Declare local refinement mask before adoption'
  refinement=im.copy();base_raw=r/'attempts'/base_attempt/'raw.png';im=Image.open(base_raw).convert('RGBA');assert im.size==(1254,1254)
  collar_data=json.loads((p/collar_contract).read_text(encoding='utf-8'));assert sha(base_raw)==collar_data['base_boot_raw_sha256']
  a=np.array(refinement);a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0);refinement=Image.fromarray(a)
 layout=json.loads((r/'contracts/tile-layout.json').read_text(encoding='utf-8'))
 prior_path=r8/'composites/R008-V002/NW-F05.png';prior=Image.open(prior_path).convert('RGBA');assert sha(prior_path)==layout['source_sha256']
 out=r/'composites'/version;partsdir=r/'formal-layers'/version/'NW-F05';pre=r/'previews'/version;checks=r/'checks'/version
 for folder in [out,partsdir,pre,checks]:folder.mkdir(parents=True,exist_ok=False)
 a=np.array(im);a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0);im=Image.fromarray(a)
 body=np.array(Image.open(r8/'frame-layers/R008-V002/F05/02-BODY-OUTSIDE-HAND.png').convert('RGBA'))
 union=np.zeros((1254,1254),bool);patches=[];mapping=[];crop_flags=[]
 for side,roi in layout['adopted_final_replacement_rois'].items():
  box=layout['source_tile_boxes'][side];ox,oy=layout['generated_tile_origins'][side];n=layout['tile_size']
  native=im.crop((ox,oy,ox+n,oy+n)).resize((180,180),Image.Resampling.LANCZOS)
  if refinement is not None:
   other=refinement.crop((ox,oy,ox+n,oy+n)).resize((180,180),Image.Resampling.LANCZOS)
   band=collar_data['collar_frame_rois'][side];localband=(band[0]-box[0],band[1]-box[1],band[2]-box[0],band[3]-box[1]);original=native.crop(localband);repair=other.crop(localband)
   oa=np.asarray(original,float)/255;na=np.asarray(repair,float)/255;h,w=oa.shape[:2];weight=np.ones((h,w));fade=collar_data['lower_fade_pixels'];weight[-fade:]=np.linspace(1,0,fade)[:,None]
   alpha=oa[:,:,3]*(1-weight)+na[:,:,3]*weight;premult=oa[:,:,:3]*oa[:,:,3:4]*(1-weight[:,:,None])+na[:,:,:3]*na[:,:,3:4]*weight[:,:,None]
   rgb=np.divide(premult,alpha[:,:,None],out=np.zeros_like(premult),where=alpha[:,:,None]>0);mixed=Image.fromarray(np.round(np.clip(np.dstack((rgb,alpha)),0,1)*255).astype('uint8'));native.paste(mixed,localband)
   Image.fromarray(np.round(weight*255).astype('uint8')).save(pre/(side+'-calf-refinement-mask.png'))
  native.save(pre/(side+'-native-tile.png'))
  local=(roi[0]-box[0],roi[1]-box[1],roi[2]-box[0],roi[3]-box[1]);new=native.crop(local);old=prior.crop(tuple(roi))
  arr=np.array(native)[:,:,3];yy,xx=np.indices(arr.shape);frame_x=xx+box[0];frame_y=yy+box[1]
  outside=(frame_y>=roi[1]+8)&((frame_x<roi[0])|(frame_x>=roi[2])|(frame_y>=roi[3]))&(arr>=32)
  crop_flags.append({'side':side,'new_opaque_pixels_outside_adopted_lower_ROI':int(outside.sum()),'status':'REVIEW' if outside.any() else 'PASS','upper_calf_outside_roi_intentionally_not_adopted':True})
  oa=np.asarray(old,float)/255;na=np.asarray(new,float)/255;h,w=oa.shape[:2];weight=np.ones((h,w));weight[:8]=np.linspace(0,1,8)[:,None]
  alpha=oa[:,:,3]*(1-weight)+na[:,:,3]*weight;rgbp=oa[:,:,:3]*oa[:,:,3:4]*(1-weight[:,:,None])+na[:,:,:3]*na[:,:,3:4]*weight[:,:,None]
  rgb=np.divide(rgbp,alpha[:,:,None],out=np.zeros_like(rgbp),where=alpha[:,:,None]>0)
  patch=Image.fromarray(np.round(np.clip(np.dstack((rgb,alpha)),0,1)*255).astype('uint8'))
  Image.fromarray(np.round(weight*255).astype('uint8')).save(pre/(side+'-replacement-mask.png'))
  body[roi[1]:roi[3],roi[0]:roi[2],3]=0;union[roi[1]:roi[3],roi[0]:roi[2]]=True;patches.append((side,patch,roi))
  mapping.append({'side':side,'raw_sha256':sha(raw),'base_raw_sha256':sha(base_raw),'calf_refinement_roi':collar_data['collar_frame_rois'][side] if refinement is not None else None,'source_tile':[ox,oy,n,n],'inverse_scale':180/n,'frame_crop_box':box,'adopted_frame_roi':roi,'whole_part_extra_translation':[0,0],'top_blend_pixels':8,'replacement':'FullRGBAincludingtransparentclearsoldshoeoutline'})
 specs=[('RIGHT-ARM','FORMAL_AI_ART',Image.open(r8/'frame-layers/R008-V002/F05/01-RIGHT-ARM.png').convert('RGBA'),[200,300,700,650]),
        ('BODY','FORMAL_AI_ART',Image.fromarray(body),[350,420,765,990]),('LEFT-HAND','FORMAL_AI_PATCH',Image.open(r8/'frame-layers/R008-V002/F05/03-LEFT-HAND-STYLE.png').convert('RGBA'),[383,628,469,705])]
 layers=[]
 for name,role,source,box in specs:
  pixels=np.asarray(source)[:,:,3].copy();pixels[box[1]:box[3],box[0]:box[2]]=0;assert not pixels.any()
  dest=partsdir/(name+'.png');source.crop(tuple(box)).save(dest);layers.append({'id':name,'role':role,'source':lab_relative(dest, p).as_posix(),'sha256':sha(dest),'paste_xy':box[:2],'storage_crop_xyxy':box})
 for side,source,box in patches:
  dest=partsdir/(side+'-BOOT.png');source.save(dest);layers.append({'id':side+'-BOOT','role':'FORMAL_AI_PATCH','source':lab_relative(dest, p).as_posix(),'sha256':sha(dest),'paste_xy':box[:2],'storage_crop_xyxy':box})
 denied=[sha(f) for f in (r/'guides').glob('*.png')]
 recipe={'id':round_id+'-NW-F05-'+version,'version':version,'direction':'NW','frame':'F05','canvas':[1254,1254],'pivot':[627.,959.7679596858778],
         'layers':layers,'forbidden_guide_raster_sha256':denied,'boot_mappings':mapping,'raw':{'path':lab_relative(raw, p).as_posix(),'sha256':sha(raw)},'base_boot_raw':{'path':lab_relative(base_raw, p).as_posix(),'sha256':sha(base_raw)},'base':'R008-V002','new_art_acceptance':'PENDING','limits':'Rawanatomy/projection/styleandactualseamreviewseparatefromcleanexport.'}
 final,log=compose_locked(recipe,p);fp=out/'NW-F05.png';final.save(fp);recipe['final_sha256']=sha(fp);put(out/'NW-F05.json',recipe)
 diff=np.any(np.array(final)!=np.array(prior),axis=2);assert not np.any(diff&~union)
 replay,_=compose_locked(recipe,p);assert np.array_equal(np.array(final),np.array(replay));replay.save(checks/'independent-replay.png')
 log.update({'outside_boot_ROIs_changed_pixels':0,'replay_RGBA_changed_pixels':0,'changed_inside_boot_ROIs':int(diff.sum()),'output_sha256':sha(fp),'crop_flags':crop_flags});put(checks/'clean-export-and-replay.json',log)
 if refinement is not None:
  v1=Image.open(r/'composites/R013-V001/NW-F05.png').convert('RGBA');protected=np.ones((1254,1254),bool)
  for band in collar_data['collar_frame_rois'].values():protected[band[1]:band[3],band[0]:band[2]]=False
  changes=np.any(np.array(final)!=np.array(v1),axis=2);assert not (changes&protected).any()
  put(checks/'calf-only-delta.json',{'base':'R013-V001','outside_declared_calf_bands_changed_pixels':0,'changed_pixels_in_bands':int(changes.sum()),'all_paired_shoe_pixels_outside_bands_unchanged':True,'collar_contract':collar_contract,'collar_contract_sha256':sha(p/collar_contract)})
 # Save actual light/dark final boot crops and the separate3D registration view.
 contact=Image.new('RGB',(860,450));crop=final.crop((350,780,780,1005))
 for col,color in enumerate([(28,35,45,255),(243,240,228,255)]):
  bg=Image.new('RGBA',crop.size,color);bg.alpha_composite(crop);contact.paste(bg.convert('RGB'),(col*430,0))
  oldcrop=prior.crop((350,780,780,1005));bg=Image.new('RGBA',crop.size,color);bg.alpha_composite(oldcrop);contact.paste(bg.convert('RGB'),(col*430,225))
 contact.save(pre/'new-top-old-bottom-dark-light.png')
 guide=Image.open(r/'guides/F05-full-guide.png').convert('RGBA');guide.putalpha(guide.getchannel('A').point(lambda x:round(x*.5)));over=guide.copy();over.alpha_composite(final);over.save(pre/'registration-preview-NOT-FINAL.png')
 viewer_layers=[]
 for layer in layers:
  source=p/layer['source'];alpha=source.with_name(source.stem+'-alpha.png');Image.open(source).getchannel('A').save(alpha)
  viewer_layers.append({'id':layer['id'],'label':layer['id']+' @ '+str(layer['paste_xy']),'image':url(source),'alpha':url(alpha),'sha256':layer['sha256'],'paste_xy':layer['paste_xy']})
 frame={'id':'F05','phase':'NW主斬／非對稱左右鞋楦真實重畫','duration_ms':65,'image':url(fp),'composition_record':url(out/'NW-F05.json'),'layers':viewer_layers,
        'verdict':'新雙靴待實圖複查／乾淨合成技術已核對','note':'原動作／雙手／軀幹在雙靴區外0像素變動；左右鞋、投影及接縫尚待審查，guide不當成品。','scene_mesh':url(r/'model/F05-asymmetric-boots.json'),
        'diagnostics':[{'id':'raw','label':'本次AI原始雙靴回圖','image':url(raw)},{'id':'boot-guide','label':'本次非對稱鞋楦靶圖／非成品','image':url(r/'guides/boot-pair-edit-target.png')},{'id':'foot-multiview','label':'鞋楦多視角／解剖對照','image':url(r/'guides/paired-lasts-multiview.png')},
                       {'id':'guide-full','label':'全身3D導引／非成品','image':url(r/'guides/F05-full-guide.png')},{'id':'registration','label':'含3D定位預覽／非成品','image':url(pre/'registration-preview-NOT-FINAL.png')},{'id':'compare','label':'上新下舊／深淺底','image':url(pre/'new-top-old-bottom-dark-light.png')}],
        'sources':[{'label':'本輪契約','path':url(r/'contracts/trial-v1.json')},{'label':'實際提示詞','path':url(job/'prompt.txt')},{'label':'參考順序／hash','path':url(job/'inputs.json')},{'label':'實際呼叫結果','path':url(job/'execution.json')},{'label':'本輪方法／紀錄','path':url(r/'00_README.md')},{'label':'導引審查','path':url(r/'reviews/ASTRA-asymmetric-boot-guide.md')},{'label':'來源純淨／重播／裁切旗標','path':url(checks/'clean-export-and-replay.json')}]}
 entry={'id':version,'label':version+' · 新左右鞋楦重畫／待複查','artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'MODEL_TRIAL','review_ready':False,'method_version':'0.16','record':url(r/'00_README.md'),
        'scene_camera':url(r.parent/'R004/variants/V05/projection/camera.json'),'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':'真實新回圖，來源可追溯；底層影像模型未公開。'},
        'directions':{'NW':{'status':'MODEL_TRIAL','frames':[frame],'playback_allowed':False,'sequence_label':'單格試產；非完整八格','note':'只補左右鞋型；動作／雙手保留。新raw與成品都要複查後才決定是否採用。'}}}
 put(out/'index.json',entry);catalogpath=p/'viewer/catalog.json';old=catalogpath.read_bytes();put(r/'history'/('catalog-before-'+version+'-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old));catalog=json.loads(old);assert not any(v['id']==version for v in catalog['versions']);catalog['versions'].append(entry);catalogpath.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 return {'version':version,'outside_boot_changes':0,'guide_raster_inputs':0,'crop_flags':crop_flags,'final_sha256':sha(fp)}

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--round',required=True);parser.add_argument('--attempt',required=True);parser.add_argument('--version',required=True);parser.add_argument('--base-attempt');parser.add_argument('--collar-contract');args=parser.parse_args()
 print(json.dumps(publish(relocate(Path(__file__)).resolve().parents[1],args.round,args.attempt,args.version,args.base_attempt,args.collar_contract),ensure_ascii=False))
