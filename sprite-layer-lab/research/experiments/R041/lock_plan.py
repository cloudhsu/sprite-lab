"""Bind independently observed old landmarks before measuring source contours."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,itertools,json
import numpy as np
from PIL import Image,ImageDraw
import sys
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE/'inputs'))
from width_core import axis,endpoint_offsets
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    observation=read(BASE/'reviews/astra-old-landmarks.json');assert observation['width_results_seen']==False
    old=observation['old'];current=read(BASE/'inputs/B-existing-observations.snapshot.json')['frames']['F03-CANDIDATE']
    groups={'A-old':{'root':old['root'],'tip':old['tip'],'root_radius':old['root_radius'],'tip_radius':old['tip_radius'],'search_rect_half_open':old['search_rect_half_open']},'B-current':{'root':current['blade_root']['xy'],'tip':current['tip']['xy'],'root_radius':current['blade_root']['uncertainty_radius_px'],'tip_radius':current['tip']['uncertainty_radius_px'],'search_rect_half_open':[480,240,630,365]}}
    for group,info in groups.items():
        im=Image.open(BASE/'inputs'/(group+'-component1254.png')).convert('RGBA');board=Image.new('RGBA',im.size,(42,47,58,255));board.alpha_composite(im);d=ImageDraw.Draw(board);points=[]
        root=np.asarray(info['root'],float);tip=np.asarray(info['tip'],float)
        for t in [.35,.5,.65]:
            for da,db in itertools.product(endpoint_offsets(info['root_radius']),endpoint_offsets(info['tip_radius'])):
                a,b,u,n,_=axis(root+da,tip+db);center=a+t*(b-a);points.extend([center-48*n,center+48*n])
            a,b,u,n,_=axis(root,tip);center=a+t*(b-a);d.line([tuple(center-48*n),tuple(center+48*n)],fill=(55,235,210,255),width=1)
        points=np.array(points);x0,y0,x1,y1=info['search_rect_half_open'];inside=bool((points[:,0]>=x0).all() and(points[:,0]<x1).all() and(points[:,1]>=y0).all() and(points[:,1]<y1).all());assert inside,group
        d.rectangle((x0,y0,x1-1,y1-1),outline=(255,185,65,255),width=1);d.line([tuple(root),tuple(tip)],fill=(245,100,120,255),width=1)
        board.convert('RGB').save(BASE/'previews'/(group+'-planned-support1254.png'));board.crop((x0,y0,x1,y1)).resize(((x1-x0)*4,(y1-y0)*4),Image.Resampling.NEAREST).convert('RGB').save(BASE/'previews'/(group+'-planned-support-crop.png'))
        info.update(planned_endpoints_bbox=[points.min(axis=0).tolist(),points.max(axis=0).tolist()],all_81x3_profiles_inside_rectangle=inside,component_sha256=sha(BASE/'inputs'/(group+'-component1254.png')),final_sha256=sha(BASE/'inputs'/(group+'-final1254.png')))
    contract=read(BASE/'inputs/R040-trial.snapshot.json');contract.update(id='R041-SAME-POSE-SOURCE-WIDTH-v1',recorded_at_utc=datetime.now(timezone.utc).isoformat(),status='PREREGISTERED_PENDING_SUPPORT_REVIEW',method_used='0.29',frames={'F03':groups},groups=groups,hypothesis='Compare old and current source at same intended pose; determine source-history width difference, no causal generation-context inference',changed_factor='Historical wholeARM_HAND_SWORD source vs currentWEAPON source; not a controlled fresh generation trial',source_code_sha256=sha(BASE/'inputs/width_core.py'),input_provenance_sha256=sha(BASE/'checks/input-provenance.json'),causal_limits='Historical calls, contexts, AA filters and visible blade shapes differ. Fixed camera/intended pose do not force generated pixels to same 3D orientation. No attribution of difference to splitting alone.',comparison_rules='Run both lanes independently using own frozen root/tip; compare matched t and alpha finite ranges, all unknown counts; check B matches R040 exactly; original neighbors are contextual measured references, not fresh samples.')
    contract.pop('role_models',None);contract['role_models']={'Astra':'Existing /root/astra_art_review','Luna_called':False,'backing_image_model':'UNKNOWN_NO_CALL'}
    save(BASE/'contracts/trial-v1.json',contract)
    print(json.dumps({'status':'PLAN_LOCKED_PENDING_SUPPORT_REVIEW','contract_sha256':sha(BASE/'contracts/trial-v1.json'),'groups':groups}))
if __name__=='__main__':main()
