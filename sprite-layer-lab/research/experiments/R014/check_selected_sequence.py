"""Run existing shared image/sequence tools and report actual image proxies."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,subprocess,sys,time
import numpy as np
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parents[2];parser=argparse.ArgumentParser();parser.add_argument('--version',default='R014-V006');args=parser.parse_args();version=args.version;dest=r/('checks/selected-'+version.split('-')[-1]+'-A01');dest.mkdir(parents=True,exist_ok=False)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();read=lambda f:json.loads(f.read_text(encoding='utf-8'))
shared=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py')
ground=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_ground_gate.py')
images=[r/f'composites/{version}/NW-F{i:02}.png' for i in range(1,9)];rows=[]
for index,path in enumerate(images):
 a=np.array(Image.open(path).convert('RGBA'));mask=a[:,:,3]>=40;ys,xs=np.where(mask);assert len(xs)>0
 # Absolute posterior-heel graphic proxy; no claim to an anatomical joint.
 yy,xx=np.mgrid[:1254,:1254];foot=(a[:,:,3]>=160)&(xx>639)&(xx<855)&(yy>900)&(yy<1085);counts=foot.sum(1);bottom=int(np.where(counts>=5)[0].max());fy,fx=np.where(foot&(yy>=bottom-10)&(yy<=bottom))
 rows.append({'frame':f'F{index+1:02}','sha256':sha(path),'size':list(a.shape[1::-1]),'foreground_extent_alpha40':[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],
  'posterior_heel_proxy':[int(fx.max()),bottom+1],'graphic_proxy_not_bone':True})
target=rows[4]['posterior_heel_proxy'];points=np.array([v['posterior_heel_proxy'] for v in rows]);residual=points-np.array(target)
strip=r/f'previews/{version}/NW-strip-512.png';aa=np.array(Image.open(strip).convert('RGBA'));ref=aa[:,4*512:5*512]
sy,sx=np.mgrid[:512,:512];sole=(ref[:,:,3]>=160)&(sx>260)&(sx<350)&(sy>365);counts=sole.sum(1);ground_y=int(np.where(counts>=2)[0].max()+1)
profile={'cell_size':512,'frame_count':8,'ground_y':ground_y,'contact_frames':[True]*8,'tolerance_px':3,'max_shift_px':0,'min_row_pixels':2,'alpha_min':160,
 'scope':'R13F05rearsolegraphicreference;allRIGHTrearfeetplanted;notworldgroundline,nothumanloadcontact'}
(dest/'ground-profile.json').write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
(dest/'rearfoot_mask.py').write_text('import numpy as np\ndef mask(cell_rgba):\n y,x=np.mgrid[:cell_rgba.shape[0],:cell_rgba.shape[1]]\n return (cell_rgba[:,:,3]>=160)&(x>260)&(x<350)&(y>365)\n',encoding='utf-8')
commands=[(mode,[sys.executable,str(shared),mode]+[str(f) for f in images]) for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe','sequence-qc','region-fill-consistency','anchor-drift']]
commands += [('grid-gutter',[sys.executable,str(shared),'grid-gutter',str(r/f'previews/{version}/NW-grid-512.png'),'2','4']),
 ('flat-cut',[sys.executable,str(shared),'flat-cut',str(r/f'previews/{version}/NW-grid-512.png'),'2','4','--min-border-pixels','2','--json']),
 ('ground-proxy',[sys.executable,str(ground),str(strip),'--profile',str(dest/'ground-profile.json'),'--mask-module',str(dest/'rearfoot_mask.py')])]
results=[]
for name,argv in commands:
 start=time.monotonic();run=subprocess.run(argv,capture_output=True);(dest/(name+'-stdout.txt')).write_bytes(run.stdout);(dest/(name+'-stderr.txt')).write_bytes(run.stderr)
 results.append({'name':name,'argv':argv,'tool_sha256':sha(ground if name=='ground-proxy' else shared),'exit_code':run.returncode,'elapsed_seconds':time.monotonic()-start,
  'stdout':(dest/(name+'-stdout.txt')).relative_to(p).as_posix(),'stderr':(dest/(name+'-stderr.txt')).relative_to(p).as_posix(),'scope':'Machine heuristic or declared image proxy,not art acceptance'})
 print(name,run.returncode,flush=True)
canvas_recipes=[read(f.with_suffix('.json')) for f in images]
report={'id':'R014-SELECTED-SEQUENCE-CHECKS-v1','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'version':version,'logical_frames':8,
 'unique_image_hashes':len({v['sha256'] for v in rows}),'frames':rows,'posterior_heel_reference_F05':target,'absolute_proxy_residual_xy':residual.tolist(),
 'temporal_proxy_delta_xy':np.diff(points,axis=0).tolist(),'first_last_proxy_delta':(points[-1]-points[0]).tolist(),
 'posterior_proxy_within3px_reference':bool(np.all(abs(residual)<=3)),'canvas_sizes_equal':all(v['canvas']==[1254,1254] for v in canvas_recipes),
 'pivots_equal':all(v['pivot']==canvas_recipes[0]['pivot'] for v in canvas_recipes),'engine_collision_center':'UNKNOWN_NOT_PROVIDED',
 'world_travel':'RUNTIME_OWNED;noengineworlddisplacementvectorprovided/played','ground_reference':'WorldoriginprojectionnotallfeetthesameY;thisgateonlyrearsoleimageproxy',
 'F08_F01_exact_hash_equal':sha(images[0])==sha(images[-1]),'checks':results,
 'limits':['Referenceposteriorfootwasusedinregistration,sofitresidualisnotindependentanatomyproof.','BBox/contactvariationmustbeinterpretedwithphaseprofile.','Allregionfillflagsrequireactualreview;noneautomaticallywaived.','Actualgameviewportsizeunprovided;512reviewisnotenginevalidation.']}
(dest/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'report':str(dest/'report.json'),'rearproxy_residual':residual.tolist(),'correct_pivot':report['pivots_equal']}))
