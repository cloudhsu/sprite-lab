"""Second and final bounded Q revision: center the pupil clusters inside existing eyes."""
from pathlib import Path
import hashlib,json,subprocess,sys
import numpy as np
from PIL import Image
from pixel_paint import export
RUN=Path(__file__).resolve().parents[1]/'research/experiments/R003'

def main():
    s=json.loads((RUN/'drawing-A01.json').read_bytes());s['id']='PIXEL-R003-CHIBI-S-A03'
    ops=[]
    for left in [55,69]:
        ops.extend([
            {'tool':'rect','color':'hairLight','stage':3,'box':[left,64,left+4,66]},
            {'tool':'rect','color':'eye','stage':3,'box':[left+2,64,left+3,66]},
            {'tool':'line','color':'ink','stage':3,'points':[[left+2,65],[left+2,66]],'width':1},
            {'tool':'pixels','color':'metalHi','stage':3,'points':[[left+2,64]]}])
    s['layers'].append({'id':'pupil-finishing','kind':'body','operations':ops})
    p=RUN/'drawing-A03.json'
    with p.open('x',encoding='utf-8') as f:json.dump(s,f,ensure_ascii=False,indent=2);f.write('\n')
    r=export(p,RUN/'A03')
    a=np.asarray(Image.open(RUN/'A02/final.png'));b=np.asarray(Image.open(RUN/'A03/final.png'));changed=np.any(a!=b,axis=2)
    mask=np.zeros(changed.shape,dtype=bool);mask[63:69,53:62]=True;mask[63:69,67:76]=True
    if np.any(changed&~mask):raise ValueError('Gaze edit changed other regions')
    for name,c in [('dark','#252b3a'),('light','#ece8dc')]:
        board=Image.new('RGBA',(512,512),c)
        with Image.open(RUN/'A03/final.png') as im:board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST))
        board.convert('RGB').save(RUN/f'A03-{name}-4x.png')
    checker=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py');checks=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe','scale-consistency']:
        cmd=[sys.executable,str(checker),mode,str(RUN/'A03/final.png')]
        if mode=='scale-consistency':cmd.append(str(RUN/'A02/final.png'))
        result=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8')
        checks.append({'mode':mode,'command':cmd,'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    result={'status':'FINAL_BOUNDED_EYE_REVISION','changed_pixels_from_A02':int(changed.sum()),'outside_eye_regions':0,
        'reason':'Astra A02 found both pupil clusters too close to nose; repaint eye interiors symmetrically',
        'body_height_px':r['measured_body_height_px'],'operations':r['command_count'],'layers':r['layer_count'],
        'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'checks':checks,'image_model_calls':0,
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    with (RUN/'revision-A03.json').open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False))

if __name__=='__main__':main()
