"""Adopt the local boot repair, lock coordinates, export on an empty cell.

The registration/guide preview and final renderer are separate. Five cropped
formal layers carry their real nonzero paste positions; no guide is rasterised
by the final exporter. Old box corners are removed by replacement, not overlaid.
"""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,sys,math,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2];r8=root.parent/'R008'
parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,required=True,choices=[1,2]);args=parser.parse_args()
revision=args.revision;version=f'R009-V{revision:03}';attempt=f'R009-NW-F05-BOOT-STYLE-A{revision:02}'
checkdir=root/'checks' if revision==1 else root/'checks'/version
checkdir.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(project/'tools'));from export_locked_frame import compose_locked
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();url=lambda p:'../'+p.relative_to(project).as_posix()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def clean(p):
 a=np.array(Image.open(p).convert('RGBA'));a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0);return Image.fromarray(a)
layout=json.loads((root/'contracts/boot-tile-layout-v1.json').read_text(encoding='utf-8'))
raw=root/'attempts'/attempt/'raw.png';response=json.loads((raw.parent/'response.txt').read_text(encoding='utf-8'))
assert sha(raw)==sha(Path(response['raw_source']));assert Image.open(raw).size==(1254,1254)
base_recipe=json.loads((r8/'composites/R008-V002/NW-F05.json').read_text(encoding='utf-8'))
prior_path=r8/'composites/R008-V002/NW-F05.png';prior=Image.open(prior_path).convert('RGBA');assert sha(prior_path)==layout['source_sha256']
out=root/'composites'/version;out.mkdir(parents=True,exist_ok=False)
preview=root/'previews' if revision==1 else root/'previews'/version
preview.mkdir(parents=True,exist_ok=False)
partsdir=root/'formal-layers/NW-F05' if revision==1 else root/'formal-layers'/version/'NW-F05'
partsdir.mkdir(parents=True,exist_ok=False)
body=np.array(Image.open(r8/'frame-layers/R008-V002/F05/02-BODY-OUTSIDE-HAND.png').convert('RGBA'))
boot_parts={};union=np.zeros((1254,1254),bool);tile=clean(raw);replacement_info=[]
for side,roi in layout['adopted_final_replacement_rois'].items():
 source_box=layout['source_tile_boxes'][side];ox,oy=layout['generated_tile_origins'][side];n=layout['tile_size']
 native=tile.crop((ox,oy,ox+n,oy+n)).resize((180,180),Image.Resampling.LANCZOS)
 native.save(preview/f'{side}-boot-new-native-tile.png')
 local=(roi[0]-source_box[0],roi[1]-source_box[1],roi[2]-source_box[0],roi[3]-source_box[1])
 new=native.crop(local);old=prior.crop(tuple(roi));h,w=np.array(old).shape[:2]
 weight=np.ones((h,w),float);weight[:8]=np.linspace(0,1,8)[:,None]
 oa=np.asarray(old,dtype=float)/255;na=np.asarray(new,dtype=float)/255
 alpha=oa[:,:,3]*(1-weight)+na[:,:,3]*weight
 rgbp=oa[:,:,:3]*oa[:,:,3:4]*(1-weight[:,:,None])+na[:,:,:3]*na[:,:,3:4]*weight[:,:,None]
 rgb=np.divide(rgbp,alpha[:,:,None],out=np.zeros_like(rgbp),where=alpha[:,:,None]>0)
 blended=Image.fromarray(np.round(np.clip(np.dstack((rgb,alpha)),0,1)*255).astype('uint8'))
 Image.fromarray(np.round(weight*255).astype('uint8')).save(preview/f'{side}-boot-replacement-mask.png')
 body[roi[1]:roi[3],roi[0]:roi[2],3]=0;union[roi[1]:roi[3],roi[0]:roi[2]]=True
 boot_parts[side]=(blended,roi)
 replacement_info.append({'side':side,'source_sheet_tile':[ox,oy,n,n],'native_tile_frame_box':source_box,'adopted_frame_roi':roi,
  'mapping_scale':180/n,'mapping_translation':[source_box[0]-ox*180/n,source_box[1]-oy*180/n],
  'top_blend_px':8,'below_top_blend':'FullRGBAreplacementincludingtransparencyclearsoldboxcorners.'})
# Part storage uses declared fixed rectangles and records their original origin;
# it does not recenter/crop the final frame by its alpha bounds.
specs=[('RIGHT-ARM','FORMAL_AI_ART',Image.open(r8/'frame-layers/R008-V002/F05/01-RIGHT-ARM.png').convert('RGBA'),[200,300,700,650]),
       ('BODY','FORMAL_AI_ART',Image.fromarray(body),[350,420,765,990]),
       ('LEFT-HAND','FORMAL_AI_PATCH',Image.open(r8/'frame-layers/R008-V002/F05/03-LEFT-HAND-STYLE.png').convert('RGBA'),[383,628,469,705])]
locked=[]
for id,role,im,box in specs:
 a=np.array(im)[:,:,3];outside=a.copy();outside[box[1]:box[3],box[0]:box[2]]=0;assert not outside.any(),id
 p=partsdir/(id+'.png');im.crop(tuple(box)).save(p)
 locked.append({'id':id,'role':role,'source':p.relative_to(project).as_posix(),'sha256':sha(p),'paste_xy':box[:2],'storage_crop_xyxy':box})
for side,(im,roi) in boot_parts.items():
 p=partsdir/(side+'-BOOT.png');im.save(p);locked.append({'id':side+'-BOOT','role':'FORMAL_AI_PATCH','source':p.relative_to(project).as_posix(),'sha256':sha(p),'paste_xy':roi[:2],'storage_crop_xyxy':roi})
deny=[sha(p) for p in (r8/'guide-variants/V02/guides').glob('*.png')]
recipe={'id':f'R009-NW-F05-LOCKED-v{revision}','version':version,'direction':'NW','frame':'F05','canvas':[1254,1254],
 'pivot':[627.0,959.7679596858778],'coordinate_convention':'Top-leftorigin,+xright,+ydown,pastecoordinatesarepixel-croppedstorageorigin,notframebboxcentering.',
 'layers':locked,'forbidden_guide_raster_sha256':deny,'guide_metadata_role':'Coordinates/depthonly;notrasterinput.',
 'raw_transform_authority':'evidence/experiments/R008/contracts/global-framing-calibration-v1.json',
 'boot_replacement_mappings':replacement_info,'pose_unchanged_from':'R008-V002','final_candidate':False}
recipe_path=out/'NW-F05.json';put(recipe_path,recipe)
final,read_log=compose_locked(recipe,project);fp=out/'NW-F05.png';final.save(fp)
diff=np.any(np.array(final)!=np.array(prior),axis=2);assert not np.any(diff&~union)
read_log.update({'output_sha256':sha(fp),'outside_boot_rois_changed_pixels':int((diff&~union).sum()),'changed_pixels_inside_rois':int(diff.sum()),
                'all_old_boot_pixels_removed_below_blend':True,'accepted_hands_body_weapon_unchanged_outside_rois':True})
put(checkdir/'clean-export-read-log.json',read_log)
replay,replaylog=compose_locked(json.loads(recipe_path.read_text(encoding='utf-8')),project);assert np.array_equal(np.array(final),np.array(replay));replay.save(checkdir/'independent-clean-replay.png')
put(checkdir/'recomposition.json',{'full_RGBA_changed_pixels':0,'new_canvas_initial_rgba':[0,0,0,0],'guide_pixel_inputs':0,'fixed_pivot':recipe['pivot']})
# Preview deliberately includes 3D; its role/hash is then barred from final export.
guide=Image.open(r8/'guide-variants/V02/guides/F05-full-guide.png').convert('RGBA');guide.putalpha(guide.getchannel('A').point(lambda a:round(a*.45)))
overlay=guide.copy();ghost=final.copy();ghost.putalpha(ghost.getchannel('A').point(lambda a:round(a*.78)));overlay.alpha_composite(ghost)
font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',27);draw=ImageDraw.Draw(overlay);draw.text((30,30),'定位預覽：含3D對照，不是最終成果',font=font,fill=(190,60,20,255));overlay_path=preview/'registration-preview-WITH-GUIDE.png';overlay.save(overlay_path)
coordinates=final.copy();draw=ImageDraw.Draw(coordinates)
for i,l in enumerate(locked):
 p=Image.open(project/l['source']);x,y=l['paste_xy'];draw.rectangle((x,y,x+p.width-1,y+p.height-1),outline=(45,170,170,255),width=2);draw.text((x,y-26),l['id']+' '+str(l['paste_xy']),font=font,fill=(35,135,130,255))
coordpath=preview/'locked-coordinates-DEBUG.png';coordinates.save(coordpath)
recipe['forbidden_guide_raster_sha256'] += [sha(overlay_path),sha(coordpath)]
# Recipe is still working until published: rewrite after adding preview-deny identities.
recipe['final_sha256']=sha(fp);recipe['locked_exporter_sha256']=sha(project/'tools/export_locked_frame.py');recipe_path.write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
recheck,_=compose_locked(recipe,project);assert np.array_equal(np.array(recheck),np.array(final))
negative=copy.deepcopy(recipe);negative['layers'].append({'id':'ACCIDENTAL-GUIDE','role':'GUIDE3D_RGBA','source':overlay_path.relative_to(project).as_posix(),'sha256':sha(overlay_path),'paste_xy':[0,0]})
try:compose_locked(negative,project);raise AssertionError('Guide injection was accepted')
except ValueError as error:put(checkdir/'reject-guide-control.json',{'status':'PASS_REJECTED','reason':str(error),'source':str(overlay_path)})
for side,roi in layout['adopted_final_replacement_rois'].items():prior.crop(tuple(roi)).save(preview/f'{side}-boot-before.png');final.crop(tuple(roi)).save(preview/f'{side}-boot-after.png')
viewlayers=[]
for l in locked:
 im=Image.open(project/l['source']);ap=(project/l['source']).with_name(l['id']+'-alpha.png');im.getchannel('A').save(ap)
 viewlayers.append({'id':l['id'],'label':l['id']+' @ '+str(l['paste_xy']),'image':url(project/l['source']),'alpha':url(ap),'sha256':l['sha256'],'paste_xy':l['paste_xy']})
frame={'id':'F05','phase':'NW主斬／保留動作，雙靴局部修正','duration_ms':160,'image':url(fp),'composition_record':url(recipe_path),
 'layers':viewlayers,'verdict':'雙靴修補試驗／乾淨畫布輸出已檢查','note':'3D只參與定位預覽與座標資料；最終只貼正式2D圖層。雙手／主斬／BODY在雙靴區外逐像素不變。',
 'scene_mesh':url(r8/'guide-variants/V02/model/F05-mesh.json'),
 'diagnostics':[{'id':'before','label':'修靴前／R008-V002','image':url(prior_path)},
 {'id':'preview-with-guide','label':'定位預覽／含3D，禁止作成果','image':url(overlay_path)},
 {'id':'locked-coordinates','label':'已鎖座標／只供診斷','image':url(coordpath)},
 {'id':'boot-raw','label':'本次雙靴AI原始回圖','image':url(raw)},
 {'id':'L-boot','label':'前靴／修補後原生局部','image':url(preview/'L-boot-after.png')},
 {'id':'R-boot','label':'後靴／修補後原生局部','image':url(preview/'R-boot-after.png')},
 {'id':'old-no-guide-replay','label':'舊版清空3D重播／方靴仍在','image':url(root/'checks/R008-V002-clean-canvas-replay.png')}],
 'sources':[{'label':'單格情境完整說明','path':'../SINGLE_FRAME_WALKTHROUGH.md'},{'label':'已鎖定貼圖座標','path':url(recipe_path)},
 {'label':'乾淨輸出實際像素來源','path':url(checkdir/'clean-export-read-log.json')},{'label':'Astra來源查核','path':url(root/'reviews/ASTRA-boot-provenance-and-frame-workflow.md')},
 {'label':'本次實際prompt','path':url(raw.parent/'prompt.txt')},{'label':'本次輸入與hash','path':url(raw.parent/'inputs.json')},
 {'label':'3D注入反例被拒絕','path':url(checkdir/'reject-guide-control.json')}]}
entry={'id':version,'label':version+' · 雙靴修補／鎖座標／純2D透明畫布輸出','artifact_kind':'MODEL_ART_DIAGNOSTIC','status':'MODEL_TRIAL',
 'review_ready':False,'publication_purpose':'SINGLE_FRAME_WORKFLOW_CHECK','method_version':'0.15 draft','record':'../SINGLE_FRAME_WALKTHROUGH.md',
 'scene_camera':url(root.parent/'R004/variants/V05/projection/camera.json'),'owner_acceptance':'MOTION_POSITIVE_CURRENT_F05_ONLY',
 'models':{'orchestrator':'gpt-6-luna（請求值）','tool':'image_gen__imagegen','image_model':None,'note':f'本版採用本輪第{revision}次雙靴局部回圖；底層影像模型未公開。'},
 'directions':{'NW':{'status':'MODEL_TRIAL','frames':[frame],'playback_allowed':False,'sequence_label':'單格F05／下一階段才完成八方向動作',
 'note':'目前NW/F05動作正評已記錄。3D只作定位，新透明畫布只讀正式圖層；其他63格尚未完成。'}}}
put(out/'index.json',entry)
catpath=project/'viewer/catalog.json';old=catpath.read_bytes();put(root/'history/catalog'/('before-'+version+'-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old));cat=json.loads(old);assert not any(v['id']==version for v in cat['versions']);cat['versions'].append(entry);catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'version':version,'formal_layers':len(locked),'guide_raster_inputs':0,'outside_boot_changes':0,'replay_RGBA_diff':0}))
