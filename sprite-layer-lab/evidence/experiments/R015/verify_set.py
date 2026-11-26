from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,sys,subprocess,time
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'));from export_locked_frame import compose_locked
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'));version='R015-V001';dest=r/'checks/selected-set-A01';dest.mkdir(parents=True,exist_ok=False);manifest=read(r/f'composites/{version}/all-frames-manifest.json');rows=[];catalog=read(p/'viewer/catalog.json');entry=next(v for v in catalog['versions'] if v['id']==version)
for d in ['N','NE','E','SE','S','SW','W','NW']:
 frames=[v for v in manifest['frames'] if v['direction']==d];assert len(frames)==8 and sum(v['duration_ms'] for v in frames)==745;sheet=Image.open(r/f'exports/{version}/{d}-spritesheet-4x2.png').convert('RGBA');assert sheet.size==(5016,2508)
 for i,item in enumerate(frames):
  file=p/item['image'];assert sha(file)==item['sha256'];image=Image.open(file).convert('RGBA');assert image.size==(1254,1254);recipe=read(file.with_suffix('.json'));assert recipe['pivot']==[627.,959.7679596858778];replay,log=compose_locked(recipe,p);diff=int(np.any(np.array(image)!=np.array(replay),axis=2).sum());assert diff==0 and log['guide_raster_reads']==0;crop=sheet.crop(((i%4)*1254,(i//4)*1254,(i%4+1)*1254,(i//4+1)*1254));assert np.array_equal(np.array(crop),np.array(image));a=np.array(image);y,x=np.where(a[:,:,3]>=40);rows.append({'direction':d,'frame':item['frame'],'sha256':sha(file),'size':list(image.size),'pivot':recipe['pivot'],'foreground_bbox_alpha40':[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)],'guide_raster_reads':0,'replay_RGBA_changed_pixels':diff,'atlas_cell_RGBA_changed_pixels':0})
 assert frames[0]['sha256']==frames[-1]['sha256']
 for link in entry['directions'][d]['frames'][0]['sources']:
  if 'APNG' in link['label']:
   anim=Image.open(p/link['path'].removeprefix('../'));actual=[]
   for i in range(anim.n_frames):anim.seek(i);actual.append(anim.info.get('duration'))
   assert actual==[v['duration_ms'] for v in frames],(d,actual)
 print('REPLAY_ATLAS_TIMING '+d,flush=True)
report={'status':'MECHANICAL_PASS_ART_REVIEW','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'logical_frames':64,'unique_hashes':len({v['sha256'] for v in rows}),'new_direction_frames':56,'retained_NW_frames':8,'rows':rows,'guide_raster_reads_total':0,'collision_center':'UNKNOWN_NOT_PROVIDED','world_displacement':'RUNTIME_OWNED_NOT_SUPPLIED_NOT_BAKED','ground_reference':'canonical3Doriginprojection,notallsolesonescreenY','actual_2D_skeleton_reconstruction':'NOT_RUN','owner_acceptance':'NOT_REVIEWED'};(dest/'replay-and-atlas.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
tool=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py');unique={v['sha256']:p/v['image'] for v in manifest['frames']};results=[]
def run(name,argv,scope):
 start=time.monotonic();proc=subprocess.run([sys.executable,str(tool),*map(str,argv)],capture_output=True);(dest/(name+'-stdout.txt')).write_bytes(proc.stdout);(dest/(name+'-stderr.txt')).write_bytes(proc.stderr);text=proc.stdout.decode('utf-8','replace');row={'name':name,'exit_code':proc.returncode,'elapsed_seconds':time.monotonic()-start,'tool_sha256':sha(tool),'arguments':[str(v) for v in argv],'scope':scope,'stdout':str((dest/(name+'-stdout.txt')).relative_to(p)),'stderr':str((dest/(name+'-stderr.txt')).relative_to(p)),'flag_lines':[line for line in text.splitlines() if line.startswith(('EDGE-CLIP ','STRAY ','MATTE-RESIDUE ','EDGE-FRINGE ','REGION-FILL ','ANCHOR-DRIFT '))]};results.append(row);print(name,proc.returncode,len(row['flag_lines']),flush=True)
for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:run(mode,[mode,*unique.values()],'56unique selected final hashes;deduplicateF08 aliases;heuristicnotanatomy')
for d in ['N','NE','E','SE','S','SW','W','NW']:
 images=[p/v['image'] for v in manifest['frames'] if v['direction']==d]
 for mode in ['region-fill-consistency','sequence-qc','anchor-drift']:run(d+'-'+mode,[mode,*images],'This single direction8phasesonly;poseandfoot-depthchangesdeclared;notcrossdirectioncomparison')
 run(d+'-flat-cut',['flat-cut',r/f'exports/{version}/{d}-spritesheet-4x2.png','2','4','--min-border-pixels','2','--json'],'native1254fixedcells,noindependentbboxcrop')
(dest/'heuristic-report.json').write_text(json.dumps({'results':results,'limits':'All flags retained for actual review;metrics-only sequence output not an acceptance PASS. Generic bbox-anchor includes changing sword silhouette,not actual foot root.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('FINISHED_SELECTED64',flush=True)
