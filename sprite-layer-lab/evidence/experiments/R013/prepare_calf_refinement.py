"""Second and final call: fix only upper boot/calf joins; keep A01 shoe pixels."""
from pathlib import Path
import hashlib,json,sys,shutil
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
job=r/'attempts/R013-NW-F05-CALF-JOINS-A02'
revise='--revise-unsubmitted' in sys.argv
if revise:
 assert job.exists() and not (job/'request.json').exists()
 for source in [r/'inputs/calf-width-edit-target.png',r/'inputs/original-calves-only-reference.png',job/'prompt.txt',job/'inputs.json']:
  dest=r/'history/calf-input-draft-v1'/source.relative_to(r);dest.parent.mkdir(parents=True,exist_ok=True)
  if not dest.exists():shutil.copyfile(source,dest)
else:job.mkdir(parents=True,exist_ok=False)
layout=json.loads((r/'contracts/tile-layout.json').read_text(encoding='utf-8'))
base=r/'attempts/R013-NW-F05-PAIRED-BOOTS-A01/raw.png';target=Image.open(base).convert('RGBA')
body=Image.open(r.parent/'R008/composites/R008-V002/NW-F05.png').convert('RGBA')
bands={'L':[410,837,480,868],'R':[650,895,740,922]}
for side,band in bands.items():
 box=layout['source_tile_boxes'][side];ox,oy=layout['generated_tile_origins'][side];factor=627/180
 # Only the first12native pixels of existing calf are a positional/width target;
 # no old feet are included. New A01 shoe shapes remain elsewhere in target.
 strip=(band[0],band[1],band[2],band[1]+(5 if side=='R' else 12))
 sheetbox=[round(ox+(strip[0]-box[0])*factor),round(oy+(strip[1]-box[1])*factor),round(ox+(strip[2]-box[0])*factor),round(oy+(strip[3]-box[1])*factor)]
 crop=body.crop(strip).resize((sheetbox[2]-sheetbox[0],sheetbox[3]-sheetbox[1]),Image.Resampling.LANCZOS)
 target.paste(crop,tuple(sheetbox))
target_path=r/'inputs/calf-width-edit-target.png';target.save(target_path)
context=Image.new('RGBA',(1254,1254))
for side,band in bands.items():
 box=layout['source_tile_boxes'][side];ox,oy=layout['generated_tile_origins'][side];factor=627/180
 strip=(band[0],889 if side=='R' else band[1]-12,band[2],900 if side=='R' else band[1]+12);sheetbox=[round(ox+(strip[0]-box[0])*factor),round(oy+(strip[1]-box[1])*factor),round(ox+(strip[2]-box[0])*factor),round(oy+(strip[3]-box[1])*factor)]
 crop=body.crop(strip).resize((sheetbox[2]-sheetbox[0],sheetbox[3]-sheetbox[1]),Image.Resampling.LANCZOS);context.paste(crop,tuple(sheetbox))
context_path=r/'inputs/original-calves-only-reference.png';context.save(context_path)
contract={'id':'R013-CALF-JOIN-REFINEMENT-v2' if revise else 'R013-CALF-JOIN-REFINEMENT-v1','call_number':2,'stop_after_this_call':True,'base_boot_raw':base.relative_to(p).as_posix(),'base_boot_raw_sha256':sha(base),'collar_frame_rois':bands,
          'lower_fade_pixels':8,'foot_safety':'Adoptonlytheseuppercalfbands;allA01shoepixelsoutsidebandsstayidentical.Noframebboxrecentring,nobone/footscaling.',
          'reason':'A01pairimprovedbutcalfjoinsnarrowed8/14px;centres~1pxapart,translationcannotfixwidth.',
          'refs':{target_path.relative_to(p).as_posix():sha(target_path),context_path.relative_to(p).as_posix():sha(context_path)},'upper_calf_context_only':{'L':[837,849],'R':[889,900]},'draft_correction':'Excludeoldrearshoewingsaty902plus;nevercalltheoldfootshapeacalftarget.' if revise else None}
with (r/('contracts/calf-refinement-v2.json' if revise else 'contracts/calf-refinement-v1.json')).open('x',encoding='utf-8') as f:json.dump(contract,f,ensure_ascii=False,indent=2);f.write('\n')
prompt=f'''Use case: precise-object-edit. AnatomicalLEFT boot is left,anatomicalRIGHT boot is right;both face NW as already drawn. Repair only the two upper boot-shaft/calf joins. Do not redesign the feet.
Image1 EDIT TARGET: {target_path}
Image2 FIXED UPPER-CALF CONTEXT ONLY: {context_path}
Image3 KEEP-SHOES REFERENCE: {base}

Image1 includes short original-width calf strips already placed at their correct positions. The current lower shafts below these strips are too narrow,creating a step. Preserve the broad upper calf widths and centres from Image2,then smoothly taper and draw continuous natural leather/cloth folds down to the unchanged ankles/shoes from Image3. Do not shrink the upper reference strips to fit the narrow shafts;redraw the transition at the correct width. No hard horizontal cut,no sudden inward step,no collar rim,no detached pieces. Match the existing dark navy/purple,crisp outlines and two-step cel shading.

Preserve the improved LEFT outer-side silhouette and RIGHT medial waist/arch,thin soles,toe/heel directions and exact shoe positions of Image3. No2D mirroring,shoe rotation,ankle relocation,new accessories or platform soles. Only upper calf junction art needs changing. The model output will be adopted only in final-frameL[410,837,480,868] andR[650,895,740,922] under the established tile mapping;everything else will remain from Image3.

Keep the1254x1254 transparent canvas and existing two-tile layout:627squares at[0,313] and[627,313],inverse-mapped from180squares in frameL[350,795,530,975],R[600,825,780,1005]. Do not recenter,resize or fill the tiles. Output one genuineRGBA image with only the same two partial lower legs/boots. No floor,shadows,text,body,hands,weapons or guide marks. This is the last bounded repair call;retain the corrected paired foot geometry and fix only the join widths and natural continuity.
'''
(job/'prompt.txt').write_text(prompt,encoding='utf-8')
with (job/'inputs.json').open('w' if revise else 'x',encoding='utf-8') as f:json.dump({'references':[{'order':i+1,'role':role,'path':str(path),'sha256':sha(path)} for i,(role,path) in enumerate([('EDIT_TARGET_CALF_WIDTH',target_path),('UNCHANGED_CALF_CONTEXT',context_path),('KEEP_PAIRED_BOOT_SHAPES',base)])],'transparent_background':True,'method_version':'0.16','call_number':2,'image_model':None},f,ensure_ascii=False,indent=2);f.write('\n')
print('Prepared final bounded calf-join edit; all paired shoe pixels outside collars protected at composition.')
