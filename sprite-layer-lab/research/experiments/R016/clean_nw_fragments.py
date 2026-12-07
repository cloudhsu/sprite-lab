"""Remove only two checker-observed new source specks; keep main silhouette exact."""
from pathlib import Path
import copy,json,hashlib,shutil,sys
import numpy as np
from scipy.ndimage import label,binary_dilation
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path.insert(0,str(p/'tools'))
from export_locked_frame import compose_locked
read=lambda f:json.loads(f.read_text(encoding='utf-8'));sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rel=lambda f:f.relative_to(p).as_posix()
old='R016-NW-V003';new='R016-NW-V004';source=r/f'composites/{old}';dest=r/f'composites/{new}';dest.mkdir(exist_ok=False);base=r/f'formal-layers/{new}';shutil.copytree(r/f'formal-layers/{old}',base);shutil.copyfile(Path(__file__),base/'fragment-cleanup.snapshot.py');proofs=[];tiles=[];frames=[]
for i in range(1,9):
 key=f'F{i:02}';file=source/f'NW-{key}.png';recipe=read(file.with_suffix('.json'));before=np.array(Image.open(file).convert('RGBA'))
 if key in ['F05','F06']:
  labs,n=label(before[:,:,3]>40);sizes=np.bincount(labs.ravel());sizes[0]=0;main=int(sizes.argmax());ids=[j for j in range(1,n+1) if j!=main and sizes[j]>=4];assert sorted(int(sizes[j]) for j in ids)==[4,9]
  core=np.isin(labs,ids);ys,xs=np.where(core);assert xs.min()>=613 and xs.max()<=621 and ys.min()>=527 and ys.max()<=535
  remove=binary_dilation(core,np.ones((5,5)))&~(labs==main);folder=base/key;Image.fromarray((remove*255).astype('uint8')).save(folder/'new-stray-and-AA-removal-mask1254.png')
  for item in recipe['layers']:
   if item['id'] not in ['NEW-PAULDRON-above-sleeve','SHOULDER-SOCKET-below-sleeve']:continue
   a=np.array(Image.open(p/item['source']).convert('RGBA'));a[remove]=0;part=folder/(item['id']+'-strays-cleared-SCOPED1254.png');Image.fromarray(a).save(part);item.update({'source':rel(part),'sha256':sha(part)})
  im,log=compose_locked(recipe,p);after=np.array(im);changed=np.any(before!=after,axis=2);assert not (changed&~remove).any();assert not (changed&(labs==main)).any();newlabels,nn=label(after[:,:,3]>40);ss=np.bincount(newlabels.ravel());assert sorted(ss[1:],reverse=True)[1:]==[]
  proof={'frame':key,'core_sizes':[9,4],'core_pixels':13,'changed_RGBA_pixels':int(changed.sum()),'main_component_RGBA_changed_pixels':0,'outside_removal_mask_RGBA_changed_pixels':0,'source_only_removal':True,'regeneration_calls':0};(folder/'new-stray-cleanup.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8');proofs.append(proof)
 else:im=Image.open(file).convert('RGBA')
 target=dest/f'NW-{key}.png'
 if key not in ['F05','F06']:shutil.copyfile(file,target)
 else:im.save(target)
 recipe.update({'id':new+'-NW-'+key,'version':new,'final_sha256':sha(target),'previous_candidate':old,'fragment_cleanup':'checker observed two new components only' if key in ['F05','F06'] else 'UNCHANGED_BYTES'})
 target.with_suffix('.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');frames.append({'id':key,'image':rel(target),'sha256':sha(target),'duration_ms':[90,90,140,65,65,95,110,90][i-1]});tiles.append(im.resize((512,512),Image.Resampling.LANCZOS))
preview=r/f'previews/{new}';preview.mkdir();font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',20)
for name,bg in [('light','#eef2ef'),('dark','#202934'),('saturated','#007f7f')]:
 board=Image.new('RGBA',(2048,1104),bg)
 for i,im in enumerate(tiles):board.alpha_composite(im,((i%4)*512,(i//4)*552));ImageDraw.Draw(board).text(((i%4)*512+12,(i//4)*552+516),'NW '+f'F{i+1:02}',font=font,fill='#21443d' if name=='light' else 'white')
 board.save(preview/f'NW-contact-{name}.png')
tiles[0].save(preview/'NW-cycle.apng',format='PNG',save_all=True,append_images=tiles[1:],duration=[v['duration_ms'] for v in frames],loop=0,disposal=1,blend=0)
(dest/'NW-sequence.json').write_text(json.dumps({'action':'atk01','direction':'NW','frames':frames,'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in frames],'total_duration_ms':745},indent=2)+'\n',encoding='utf-8')
(r/'checks/NW-new-stray-cleanup.json').write_text(json.dumps({'status':'SOURCE_SPECKS_REMOVED_MAIN_UNCHANGED','rows':proofs},indent=2)+'\n',encoding='utf-8')
selected=read(r/'contracts/selected-directions-v1.json');selected['id']='R016-SELECTED-DIRECTIONS-v2';selected['directions']['NW']['version']=new;selected['directions']['NW']['note']+='；兩格新增游離13core像素已清，主輪廓RGBA0異動。';(r/'contracts/selected-directions-v2.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(proofs))
