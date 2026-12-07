"""Actual pixel replay, masked locality, unaffected views and native export checks."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'))
v=sys.argv[1] if len(sys.argv)>1 else 'R016-V001';dest=r/('checks/'+(sys.argv[2] if len(sys.argv)>2 else 'selected-set-A01'));dest.mkdir(parents=True,exist_ok=False)
manifest=read(r/f'composites/{v}/all-frames-manifest.json');rows=[]
for d in ['N','NE','E','SE','S','SW','W','NW']:
 frames=[f for f in manifest['frames'] if f['direction']==d]
 assert len(frames)==8 and sum(f['duration_ms'] for f in frames)==745
 sheet=Image.open(r/f'exports/{v}/{d}-spritesheet-4x2.png').convert('RGBA');assert sheet.size==(5016,2508)
 anim=Image.open(r/f'previews/{v}/{d}-cycle.apng');durations=[]
 for i in range(anim.n_frames):anim.seek(i);durations.append(anim.info.get('duration'))
 assert durations==[f['duration_ms'] for f in frames]
 for i,f in enumerate(frames):
  file=p/f['image'];assert sha(file)==f['sha256'];im=Image.open(file).convert('RGBA');a=np.array(im)
  assert im.size==(1254,1254) and (a[:,:,3]==0).any()
  recipe=read(file.with_suffix('.json'));assert recipe['pivot']==[627.,959.7679596858778]
  replay,log=compose_locked(recipe,p);assert np.array_equal(a,np.array(replay)) and log['guide_raster_reads']==0
  assert np.array_equal(a,np.array(sheet.crop(((i%4)*1254,(i//4)*1254,(i%4+1)*1254,(i//4+1)*1254))))
  before=p/f'evidence/experiments/R015/composites/R015-V001/{d}-{f["frame"]}.png'
  if d in ['W','SW']:
   assert sha(file)==sha(before);local={'unchanged_bytes':True,'changed_RGBA_pixels':0}
  else:
   mask=np.array(Image.open(p/recipe['local_replacement']['mask']))>0;old=np.array(Image.open(before).convert('RGBA'))
   assert not np.any(a[~mask]!=old[~mask]);ids=[x['id'] for x in recipe['layers']]
   cap=ids.index('NEW-PAULDRON-above-sleeve');arm=[j for j,x in enumerate(ids) if x in {'RIGHT-back','RIGHT-front','RIGHT-ARM'}]
   assert arm and cap>max(arm)
   local={'outside_mask_RGBA_difference':0,'changed_RGBA_pixels':int(np.any(a!=old,axis=2).sum()),'cap_layer_index':cap,'arm_layer_indices':arm,'cap_after_every_arm_source':True}
  rows.append({'direction':d,'frame':f['frame'],'sha256':sha(file),'replay_RGBA_difference':0,'atlas_cell_RGBA_difference':0,'guide_raster_reads':0,**local})
 assert frames[0]['sha256']==frames[7]['sha256']
 print('REPLAY_LOCALITY_EXPORT '+d,flush=True)
report={'status':'MECHANICAL_PASS_ART_REVIEW','created_utc':datetime.now(timezone.utc).isoformat(),'logical_frames':64,'repaired_frames':48,'retained_W_SW_frames_byte_equal':16,'replay_RGBA_difference':0,'outside_repair_mask_RGBA_difference':0,'guide_raster_reads_total':0,'cycle_ms':745,'pivot':[627.,959.7679596858778],'rows':rows,'limits':'Mask locality and layer order are measured; anatomy and aesthetic correctness require image review. R015 hand/foot limitations remain.','owner_acceptance':'NOT_REVIEWED'}
(dest/'replay-locality-export.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
