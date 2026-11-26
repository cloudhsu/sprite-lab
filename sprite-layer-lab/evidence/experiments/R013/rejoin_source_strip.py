"""Zero-generation diagnostic: six short strips from existing verified calf art.

No painted outline/color or new shoe pixels. Each row is a copied AI-art source
strip, with its original ink/AA and an explicit translation. The narrow old edge
is replaced, not left under a translucent overlay. The result awaits art review.
"""
from pathlib import Path
import copy,hashlib,json
import numpy as np
from PIL import Image
import sys
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();url=lambda f:'../'+f.relative_to(p).as_posix()
def put(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('x',encoding='utf-8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
old=r/'composites/R013-V002';out=r/'composites/R013-V003';parts=r/'formal-layers/R013-V003/NW-F05';pre=r/'previews/R013-V003';checks=r/'checks/R013-V003'
for folder in [out,parts,pre,checks]:folder.mkdir(parents=True,exist_ok=False)
base=Image.open(old/'NW-F05.png').convert('RGBA');source_path=r.parent/'R008/composites/R008-V002/NW-F05.png';source=Image.open(source_path).convert('RGBA');src=np.asarray(source)
box=[694,898,724,904];patch=np.array(base.crop(tuple(box)));mapping=[]
# The last two rows deliberately use earlier clean calf, not old shoe pixels.
for dest_y,source_y,right_edge in [(898,898,707),(899,899,707),(900,900,707),(901,901,706),(902,899,706),(903,900,706)]:
 xs=np.flatnonzero(src[source_y,640:740,3]>=160)+640;old_edge=int(xs[-1]);dx=right_edge-old_edge
 row=np.array(source.crop((box[0]-dx,source_y,box[2]-dx,source_y+1)))[0]
 original=patch[dest_y-box[1]].copy();w=np.ones(row.shape[0]);w[:4]=np.linspace(0,1,4)
 oa=original.astype(float)/255;na=row.astype(float)/255;alpha=oa[:,3]*(1-w)+na[:,3]*w
 premult=oa[:,:3]*oa[:,3:4]*(1-w[:,None])+na[:,:3]*na[:,3:4]*w[:,None]
 rgb=np.divide(premult,alpha[:,None],out=np.zeros_like(premult),where=alpha[:,None]>0)
 patch[dest_y-box[1]]=np.round(np.clip(np.column_stack((rgb,alpha)),0,1)*255).astype('uint8')
 mapping.append({'destination_y':dest_y,'source_y':source_y,'source_x_range':[box[0]-dx,box[2]-dx],'whole_strip_translation':[dx,dest_y-source_y],'target_right_edge_alpha160':right_edge,'old_source_edge_alpha160':old_edge,'left_overlap_blend_px':4})
patch_path=parts/'RIGHT-CALF-SOURCE-STRIPS.png';Image.fromarray(patch).save(patch_path)
recipe=json.loads((old/'NW-F05.json').read_text(encoding='utf-8'));recipe=copy.deepcopy(recipe);recipe.update({'version':'R013-V003','id':'R013-NW-F05-SOURCE-STRIP-REJOIN-v1','zero_generation_rejoin':{'source':source_path.relative_to(p).as_posix(),'sha256':sha(source_path),'destination_box':box,'row_mapping':mapping,'no_new_raster_drawing':True,'foot_pose_or_scale_changed':False}})
for layer in recipe['layers']:
 if layer['id']=='R-BOOT':
  im=Image.open(p/layer['source']).convert('RGBA');a=np.array(im);x,y=layer['paste_xy'];a[box[1]-y:box[3]-y,box[0]-x:box[2]-x,3]=0;dest=parts/'R-BOOT-WITH-REJOIN-HOLE.png';Image.fromarray(a).save(dest);layer['source']=dest.relative_to(p).as_posix();layer['sha256']=sha(dest)
recipe['layers'].append({'id':'RIGHT-CALF-SOURCE-STRIPS','role':'FORMAL_AI_PATCH','source':patch_path.relative_to(p).as_posix(),'sha256':sha(patch_path),'paste_xy':box[:2],'storage_crop_xyxy':box})
final,log=compose_locked(recipe,p);finalpath=out/'NW-F05.png';final.save(finalpath);recipe['final_sha256']=sha(finalpath);put(out/'NW-F05.json',recipe)
diff=np.any(np.asarray(final)!=np.asarray(base),axis=2);allowed=np.zeros(diff.shape,bool);allowed[box[1]:box[3],box[0]:box[2]]=True;assert not (diff&~allowed).any()
replay,_=compose_locked(recipe,p);assert np.array_equal(np.asarray(replay),np.asarray(final))
log.update({'output_sha256':sha(finalpath),'changed_pixels_in_source_strip_box':int(diff.sum()),'outside_source_strip_box_changed_pixels':0,'replay_RGBA_changed_pixels':0,'new_generation_calls':0});put(checks/'source-strip-replay.json',log)
put(checks/'source-strip-provenance.json',recipe['zero_generation_rejoin'])
contact=Image.new('RGB',(640,360))
for i,im in enumerate([base,final]):
 crop=im.crop((640,880,740,925))
 for col,color in enumerate([(28,35,45,255),(243,240,228,255)]):
  bg=Image.new('RGBA',crop.size,color);bg.alpha_composite(crop);contact.paste(bg.convert('RGB').resize((320,180),Image.Resampling.NEAREST),(col*320,i*180))
contact.save(pre/'before-top-after-bottom-dark-light.png')
entry=json.loads((old/'index.json').read_text(encoding='utf-8'));entry['id']='R013-V003';entry['label']='R013-V003 · 既有小腿片段重接／零生成待複查';f=entry['directions']['NW']['frames'][0];f['image']=url(finalpath);f['composition_record']=url(out/'NW-F05.json');f['verdict']='左右鞋保留／六列來源片段接縫修正待複查';f['note']='沒有新產圖；只取已核實原calf來源，局部移貼六列；其餘像素對V002完全相同，需看實際接縫。'
f['layers']=[]
for layer in recipe['layers']:
 f['layers'].append({'id':layer['id'],'label':layer['id']+' @ '+str(layer['paste_xy']),'image':url(p/layer['source']),'sha256':layer['sha256'],'paste_xy':layer['paste_xy']})
f['diagnostics'].append({'id':'strip-compare','label':'後脛局部／上前下後／深淺底','image':url(pre/'before-top-after-bottom-dark-light.png')})
f['sources'].append({'label':'零生成片段來源／逐列位移','path':url(checks/'source-strip-provenance.json')});f['sources'].append({'label':'片段重播／區外不變','path':url(checks/'source-strip-replay.json')})
put(out/'index.json',entry);catpath=p/'viewer/catalog.json';raw=catpath.read_bytes();put(r/'history'/('catalog-before-V003-'+hashlib.sha256(raw).hexdigest()+'.json'),json.loads(raw));cat=json.loads(raw);cat['versions'].append(entry);catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'version':'R013-V003','changed_pixels':int(diff.sum()),'outside_box_changes':0,'new_image_calls':0,'sha256':sha(finalpath)}))
