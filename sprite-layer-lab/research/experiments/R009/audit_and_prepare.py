"""Scoped single-frame provenance audit and one boot-style repair preparation.

Reuse R008's actual layers/transforms and Pillow composition. Existing shared
QC tools do not inspect this project's pixel-source ancestry, so this audit
remains project-owned evidence rather than another shared sprite/QC tool.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2];r8=root.parent/'R008'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  expected=v if isinstance(v,str) else json.dumps(v,ensure_ascii=False,indent=2)+'\n'
  if p.read_text(encoding='utf-8')==expected:return
  raise FileExistsError('Preserve existing record: '+str(p))
 with p.open('x',encoding='utf-8',newline='\n') as f:
  if isinstance(v,str):f.write(v)
  else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat()
put(root/'reviews/OWNER-FB049-FB050.md','''# 單格輸出與後續範圍：使用者回饋

文件ID：FB-049/FB-050｜日期：2026-11-19｜觀測對象：R008-V002/NW/F05｜來源：本工作階段

## 原話FB-049

> r008/v002這一版腳看起來應該是3d的腳,感覺像是3d的腳超過了原本的腳,所以貼上後腳變成方形,3d層應該是用來圖層貼圖顯示後,讓你紀錄最終真實圖要貼的座標,然後最終成果再根據那個座標貼到沒3d底的新圖上輸出成果

## 原話FB-050

> 我們討論到這版,單一格要注意的事項跟貼圖流程應該差不多了,請在一個單格情境下的流程說明,我看動作是沒甚麼問題,等你確認完畢,後續應該要把整個動作8方向做完

## 分開記錄的解讀與處置

- 外觀缺陷：方鞋頭、厚方底需要修正；原圖與成品綁同一格，不額外算多張人工審查。
- 使用者機制推測：3D底露出。此推測與外觀判斷分開；root/Astra依實際來源與像素重播查核。
- 已採用規則：3D提供位置/遮擋依據與登錄預覽，凍結變換後，最終在新的全透明畫布只貼正式2D部件。GUIDE的RGBA禁止輸出。
- 動作正評：目前NW/F05動作可繼續使用；不改已驗的雙手/軀幹/腿姿。不是其他63格已驗收。
- 後續範圍：依既有8相位共用主題完成8方向，預期64格；先收斂單格與NW完整8格，再驗其他7方向。不是本次回饋即宣稱64格完成。
''')
recipe=json.loads((r8/'composites/R008-V002/NW-F05.json').read_text(encoding='utf-8'))
final_path=r8/'composites/R008-V002/NW-F05.png';final=Image.open(final_path).convert('RGBA')
assert sha(final_path)==recipe['final_sha256']
replay=Image.new('RGBA',tuple(recipe['BODY_global_calibration'].get('cell',[1254,1254])),(0,0,0,0));input_paths=[]
for layer in recipe['layers']:
 p=(project/'viewer'/layer['image']).resolve();p.relative_to(project);assert sha(p)==layer['sha256']
 replay.alpha_composite(Image.open(p).convert('RGBA'));input_paths.append(p)
assert np.array_equal(np.array(replay),np.array(final))
audit=root/'checks';audit.mkdir(parents=True,exist_ok=True);replay.save(audit/'R008-V002-clean-canvas-replay.png')
raw_path=r8/'attempts/R008-NW-F05-BODY-A01/raw.png';a=np.array(Image.open(raw_path).convert('RGBA'));a[:,:,3]=np.where(a[:,:,3]>=8,a[:,:,3],0)
cal=recipe['BODY_global_calibration'];s=cal['uniform_scale'];tx,ty=cal['translation']
raw_registered=Image.fromarray(a).convert('RGBa').transform((1254,1254),Image.Transform.AFFINE,(1/s,0,-tx/s,0,1/s,-ty/s),Image.Resampling.BICUBIC).convert('RGBA')
boot_rois={'L':[370,837,482,927],'R':[632,895,748,977]};checks=[]
for side,box in boot_rois.items():
 source_crop=raw_registered.crop(box);final_crop=final.crop(box)
 sa=np.array(source_crop);fa=np.array(final_crop);visible=(sa[:,:,3]>0)|(fa[:,:,3]>0)
 visible_diff=int(np.any(sa[visible]!=fa[visible],axis=1).sum())
 hidden_diff=int((np.any(sa!=fa,axis=2)&~visible).sum())
 put(audit/f'{side}-boot-comparison-details.json',{'visible_RGBA_different_pixels':visible_diff,'alpha0_hidden_RGB_different_pixels':hidden_diff,'scope':'IgnoreRGBonlywherebothalphaszero;visibleRGBAincludingpartialalphaexact.'})
 assert visible_diff==0,side
 source_crop.save(audit/f'{side}-boot-from-AI-BODY.png');final_crop.save(audit/f'{side}-boot-from-final.png')
 checks.append({'side':side,'declared_final_roi_xyxy':box,'raw_AI_registered_vs_final_changed_pixels':0,
                 'nontransparent_pixels':int((np.array(final_crop)[:,:,3]>0).sum()),'alpha0_hidden_RGB_differences':hidden_diff})
put(audit/'guide-free-replay.json',{'source_version':'R008-V002','frame':'NW/F05','final_sha256':sha(final_path),
 'canvas_initial_rgba':[0,0,0,0],'final_changed_pixels':0,'layer_hashes_verified':True,
 'raster_input_paths':[p.relative_to(project).as_posix() for p in input_paths],
 'guide_raster_input_count':0,'boot_region_checks':checks,
 'diagnosis':'SquarebootsalreadyintheAIrawBODY,not3Drasterunderlayleakingthrough.',
 'limits':'Thisprovescomposition/pixelprovenance,notartqualityorallfutureexports.'})
# Two fixed source-coordinate tiles; neither the final cell nor pose is bbox-centred.
tile_boxes={'L':[350,795,530,975],'R':[600,825,780,1005]};tile_origins={'L':[0,313],'R':[627,313]};tile_size=627
target=Image.new('RGBA',(1254,1254),(0,0,0,0))
for side,box in tile_boxes.items():target.alpha_composite(final.crop(box).resize((tile_size,tile_size),Image.Resampling.LANCZOS),tuple(tile_origins[side]))
target_path=root/'inputs/boot-edit-target.png';target_path.parent.mkdir(parents=True,exist_ok=True);target.save(target_path)
# Same-view organic boot reference, cropped away from known bad hands.
ref_source=root.parent/'R006/attempts/R006-A-NW-F05-BODY-A01/raw.png';ref=Image.open(ref_source).convert('RGBA');ref_sheet=Image.new('RGBA',(1254,1254),(0,0,0,0))
reference_boxes={'L':[345,765,505,925],'R':[600,835,760,995]}
for side,box in reference_boxes.items():ref_sheet.alpha_composite(ref.crop(box).resize((627,627),Image.Resampling.LANCZOS),tuple(tile_origins[side]))
ref_path=root/'inputs/organic-boot-material-reference.png';ref_sheet.save(ref_path)
put(root/'contracts/boot-tile-layout-v1.json',{'source_final':str(final_path),'source_sha256':sha(final_path),
 'source_cell':[1254,1254],'source_tile_boxes':tile_boxes,'generated_tile_origins':tile_origins,'tile_size':tile_size,
 'sheet_size':[1254,1254],'adopted_final_replacement_rois':boot_rois,
 'foot_reference':{'source':str(ref_source),'sha256':sha(ref_source),'crop_boxes':reference_boxes},
 'coordinate_rule':'Fixeddeclaredsource/tilecoordinates,inversetiletransformonly.No3Dpixelsatfinalexport.',
 'unchanged_scope':'AllpixelsoutsidebootROIsincludinghands,sword,torsoandupperlegs.'})
job=root/'attempts/R009-NW-F05-BOOT-STYLE-A01';job.mkdir(parents=True,exist_ok=False)
prompt=f'''Dark leather boots of the same white-haired swordsman,navy/dark trousers,clean2D outlined game art with flat colors and two-step cel shading.
Use case: precise-object-edit.
Image1 EDIT TARGET,exact1254x1254 transparent tile sheet: {target_path}
Image2 MATERIAL/FINISHED-BOOT REFERENCE ONLY: {ref_path}

Image1 contains TWO separate lower-leg/boot fragments: the left tile is the near leading anatomicalLEFT leg,the right tile is the rear anatomicalRIGHT leg. Keep both tiles in their existing locations and at the same scale;keep the transparent unused canvas. These are two fragments of ONE NW F05 lunge,not two new characters. The clipped upper calf fragments are intentional. Do not add knees,body,arms,sword,floor,shadow or labels.

Repair ONLY the boot styling in Image1. Their current flat vertical toes,rectangular side walls,sharp squared heels and overly thick brick-shaped soles imitate the primitive3D guide and are the defect. Draw believable fitted leather boots with curved rounded toe boxes,organic ankle/instep transitions,subtle seams,modest thin flexible soles and softened heels,matching the finished illustrated material reference. Preserve each target ankle/calf position,foot facing,relative foreshortening,step span and the existing ground-contact sole location. Preserve the trousers and upper calf strokes. Do NOT preserve the old rectangular outer silhouette merely because it is in the target;round off the old block corners and leave genuine transparency where those corners used to be. Do not move the legs,rotate either foot,change camera,mirror a tile or enlarge/recenter the fragments.

The3D proxy's box faces are positioning aids,not costume shape. Keep toe direction and ankle-to-ground placement,not cube edges. Apply only the reference's leather/line/shading style;do not copy its different tile framing. Avoid huge armored platforms,robot feet,cubes,cast shadows,effects,extra feet or opaque background.

Output exactly ONE1254x1254 RGBA sheet with the same two tile locations and real transparency. Do not change the layout. Upper-leg parts outside the boot repair remain unchanged as closely as possible.'''
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'frame':'F05','direction':'NW','part':'BOOT-PAIR-STYLE',
 'ordered_references':[{'role':'EDIT TARGET fixedpairedtilelayout','path':str(target_path),'sha256':sha(target_path)},
                       {'role':'2Dorganicbootstyleonly;nohands','path':str(ref_path),'sha256':sha(ref_path)}],
 'layout_contract':'contracts/boot-tile-layout-v1.json','scope':'Localbootsurface/silhouetteonly;acceptedactionandhandsfrozen.',
 'quality_gate':'Root/Astra must check ankle,plant,footfacing,and source-replacement clearance before adoption.'})
put(root/'contracts/round-v1.json',{'id':'R009-SINGLE-FRAME-v1','created_at_utc':now,'purpose':'Explainandverifyoneframeguide-onlycoordinates/cleanexport;repairreportedboxboots.',
 'source_version':'R008-V002','frame':'NW/F05','image_calls_planned':1,'max_image_calls':2,
 'owner_motion_comment':'POSITIVE_FOR_CURRENT_NW_F05','other_63_frames':'NOT_ACCEPTED_BY_THIS_COMMENT',
 'formal_output_cell':[1254,1254],'final_raster_inputs_allowed':['FORMAL_AI_ART','FORMAL_AI_PATCH'],
 'final_raster_inputs_forbidden':['GUIDE3D_RGBA','SKELETON_DEBUG','LINEART_GUIDE','GRID_DEBUG','DEPTH_PREVIEW'],
 'coordinates_and_occlusion_metadata_from3D_allowed':True,'pixel_input_and_coordinate_input_edges_separate':True,
 'failure_policy':'No3Dunderlayoroldcornersmayremainwhenreplacingfootshape;noacceptedhands/bodyposechanges.'})
print(json.dumps({'replay_changed_pixels':0,'guide_raster_inputs':0,'boot_pixels_from_AI_confirmed':True,'job':job.name}))
