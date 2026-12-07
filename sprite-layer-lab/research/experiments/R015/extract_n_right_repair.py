from pathlib import Path
import json,hashlib,sys,importlib.util
import numpy as np
from PIL import Image,ImageFilter
r=Path(__file__).resolve().parent;p=r.parents[2];sys.path[:0]=[str(p/'tools'),str(r)];from resolve_image_source import resolve_image_source
from source_edge_rejoin import rejoin
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();job=r/'attempts/R015-N-RIGHT-REPAIR-A02';source,proof=resolve_image_source(job);raw=Image.open(job/'raw.png').convert('RGBA');w,h=raw.size;assert w%4==0 and h%2==0 and w/4/(h/2)==.75;cw,ch=w//4,h//2
helper=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_pixels.py');spec=importlib.util.spec_from_file_location('shared_pixels',helper);pixels=importlib.util.module_from_spec(spec);spec.loader.exec_module(pixels);before=np.array(raw);a=pixels.key_magenta(before.copy(),90,160);a[a[:,:,3]==0]=0;support=np.array(Image.fromarray(((a[:,:,3]>=180)*255).astype('uint8')).filter(ImageFilter.MaxFilter(9)))>0;haze=(a[:,:,3]>0)&(a[:,:,3]<64)&~support;a[haze]=0
dest=r/'derived/N-RIGHT-repair-A02';dest.mkdir(parents=True,exist_ok=False);Image.fromarray(a).save(dest/'keyed-atlas.png');Image.fromarray((np.any(before!=a,axis=2)*255).astype('uint8')).save(dest/'removed-context-and-haze-mask.png');x0=json.loads((r/'contracts/layout-N.json').read_text())['RIGHT_crop_x0_in_full512'];rows=[];yy,xx=np.mgrid[:512,:512]
def observed_tip(image,guard,expectedtip):
 b=np.array(image);gx,gy=guard;tx,ty=expectedtip;mask=(b[:,:,3]>=64)&(abs(xx-gx)<16)
 mask&=(yy<gy-5) if ty<gy else (yy>gy+5)
 y,x=np.where(mask);assert len(x)>8
 tipy=int(y.min()) if ty<gy else int(y.max());band=mask&(abs(yy-tipy)<=2);yb,xb=np.where(band);return [float(np.mean(xb)),float(tipy)]
for i in range(7):
 key=f'F{i+1:02}';tile=Image.fromarray(a).crop(((i%4)*cw,(i//4)*ch,(i%4+1)*cw,(i//4+1)*ch)).resize((384,512),Image.Resampling.LANCZOS);full=Image.new('RGBA',(512,512));full.alpha_composite(tile,(x0,0));fixed,changed,receipt=rejoin(np.array(full));out=dest/(key+'-complete512.png');Image.fromarray(fixed).save(out);Image.fromarray((changed*255).astype('uint8')).save(dest/(key+'-RGB-copy-mask512.png'));(dest/(key+'-RGB-copy.json')).write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');j=json.loads((r/f'guides/N/{key}/landmarks.json').read_text())['projected_joints'];old=Image.open(r/f'formal-layers/R015-N-V002/{key}/RIGHT-edge-rejoined512.png').convert('RGBA');oldtip=observed_tip(old,j['guard'],j['tip']);newtip=observed_tip(Image.fromarray(fixed),j['guard'],j['tip']);expected=np.array(j['tip']);rows.append({'frame':key,'expected_guard':j['guard'],'expected_tip':expected.tolist(),'observed_old_tip_graphic':oldtip,'observed_new_tip_graphic':newtip,'old_tip_error_native_px':float(np.linalg.norm(np.array(oldtip)-expected)),'new_tip_error_native_px':float(np.linalg.norm(np.array(newtip)-expected)),'observed_tip_is_graphic_not_3D_joint':True,'guard_not_measured_by_this_probe':True,'source':out.relative_to(p).as_posix(),'sha256':sha(out)})
report={'actual_raw_size':[w,h],'provenance':proof,'source_sha256':sha(job/'raw.png'),'helper_sha256':sha(helper),'rows':rows,'acceptance':'REQUIRES_ACTUAL_ELBOW_GUARD_AND_ANATOMY_REVIEW'};(dest/'comparison.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(rows))
