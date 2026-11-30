"""SE eight-exposure trial: six new full sprites around exact owner-selected B.

Technical guides are derived from retained project poses. No image generation.
"""
from pathlib import Path
import hashlib
import json
import shutil

import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
FRAMES=['F04','F06','F01','F03','F02','F07']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    text=value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n'
    if path.exists():
        if path.read_bytes()==text.encode('utf-8'):return
        raise ValueError('Preserve changed artifact: '+str(path))
    with path.open('x',encoding='utf-8',newline='\n') as f:f.write(text)


def copy(source,destination):
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists():
        if sha(source)!=sha(destination):raise ValueError('Input bytes changed')
    else:shutil.copyfile(source,destination)


def main():
    sources={'anchor-B-F05.png':'sprite-pose-lab/evidence/experiments/R001/attempts/POSE-R001-SE-F05-B-A01/raw.png',
             'owner-binding.json':'sprite-pose-lab/evidence/amendments/OWNER-R001-20261130/binding.json',
             'action-timeline.json':'sprite-layer-lab/action-timeline.json','camera.json':'sprite-layer-lab/evidence/experiments/R015/model/camera.json',
             'actors.json':'sprite-layer-lab/actors.json','parent-hold-before.json':'sprite-layer-lab/runtime/generation-hold.json'}
    for frame in FRAMES:
        sources[f'{frame}-volume.png']=f'sprite-layer-lab/evidence/experiments/R015/guides/SE/{frame}/color-shading.png'
        sources[f'{frame}-joints.json']=f'sprite-layer-lab/evidence/experiments/R015/guides/SE/{frame}/landmarks.json'
    rows=[]
    for name,path in sources.items():
        dst=BASE/'inputs'/name;copy(ROOT/path,dst)
        rows.append({'source':path,'copy':dst.relative_to(BASE).as_posix(),'sha256':sha(dst)})
    assert sha(BASE/'inputs/anchor-B-F05.png')=='1afdf5c00215779646785b6b93628236ccd71018c417eb838c42a70e7b283c71'
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
    descriptions={
       'F01':'Ordinary relaxed ready stance, sword lowered beside the body with a nearly downward blade. Both legs in the neutral target stance. This is NOT a forward thrust or lunge.',
       'F02':'Begin the overhead preparation: RIGHT elbow lifts, hand rises toward the side of the head; knees prepare. Preserve the elbow bend and target grip. Do NOT keep the F05 straight-ahead reach.',
       'F03':'Sword lifted over the head in a clear wind-up. RIGHT elbow is raised and bent, hand/guard above the head according to the target. Torso winds up; no forward lunge yet.',
       'F04':'Front LEFT leg steps into the movement, torso starts turning forward, RIGHT arm remains raised/bent at the start of the downward movement. This must lead naturally into the accepted F05 posture.',
       'F06':'Downward follow-through immediately after accepted F05. Keep its forward lunge and foot placement, lower the RIGHT forearm and sword along the target. Do not reset the feet or raise the free hand abruptly.',
       'F07':'Recover from follow-through: weight returns, lead leg comes back, RIGHT hand returns toward the side and sword lowers. This must lead toward the neutral F01/F08 stance.'}
    common='''Anatomical RIGHT hand holds ONE sword; anatomical LEFT hand is EMPTY. Create ONE complete finished 2D sprite of exactly the same accepted white-haired swordsman as Reference 1. Reference 1 is the owner-accepted SE/F05 appearance/proportion/hand-style anchor; its action pose is only the anchor for continuity, NOT the requested pose for every image. Reference 2 specifies this frame's whole-body action, camera and fixed placement.
Keep identical face/hair design, navy SHORT coat and pale-gray trim, gray shoulder armor and forearm bracers, brown belt, dark trousers, rounded dark boots, clean dark line art and two-step cel shading. No 3D block surfaces. Fixed orthographic SE front-three-quarter view facing screen-right/viewer, camera pitched down30 degrees. Do not mirror the character or swap the hands.
RIGHT shoulder/elbow/grip relationship and visible elbow flexion must follow the target action: do not turn a bent preparation arm into a straight thrust. R-grip in the guide is a grip-centre proxy, NOT the wrist cuff. Maintain a continuous natural shoulder-elbow-wrist-hand chain and plausible thumb/finger wrap. Sword blade/hilt are one straight axis, foreshortened by the camera, not shortened as a source object.
The non-weapon LEFT arm may balance naturally; its exact guide bend is advisory. Its lowered pose in the accepted F05 is valid. Keep natural flow into/out of that pose rather than forcing the hand up to copy an old skeleton or twisting the wrist to expose fingers. Retain distinct left/right feet and anatomically plausible limbs.
One square1254x1254 transparent RGBA image, one person, entire head/feet/sword visible. Preserve Reference2's whole-canvas scale, camera/root-ground origin and intended internal pose motion; no per-image zoom, recenter or foot-to-bottom alignment. The ground cross is a root reference, not both sole heights. No labels, bones, colored guide pixels, ground line, shadow, trails, effects, background, extra limbs or panels in the output. Exactly one raw candidate; no cleaned variant or retries.'''
    write(BASE/'contracts/identity-and-method.txt',common+'\n')
    guide_records=[]
    for frame in FRAMES:
        source=Image.open(BASE/'inputs'/f'{frame}-volume.png').convert('RGBA')
        size=list(source.size)
        if source.size!=(1254,1254):source=source.resize((1254,1254),Image.Resampling.LANCZOS)
        guide=Image.new('RGBA',(1254,1254),'white');guide.alpha_composite(source)
        data=json.loads((BASE/'inputs'/f'{frame}-joints.json').read_text(encoding='utf-8'))
        points={k:tuple(np.array(v)*1254/512) for k,v in data['projected_joints'].items()}
        d=ImageDraw.Draw(guide)
        for chain in [['Rshoulder','Relbow','Rwrist'],['pommel','guard','tip']]:
            xy=[points[k] for k in chain];d.line(xy,fill='white',width=13);d.line(xy,fill='#73344b',width=6)
            for x,y in xy:d.ellipse((x-6,y-6,x+6,y+6),fill='#73344b',outline='white',width=2)
        for name,offset,label in [('Relbow',(-120,30),'RIGHT elbow'),('Rwrist',(15,-45),'RIGHT grip proxy')]:
            x,y=points[name];d.text((x+offset[0],y+offset[1]),label,font=font,fill='#293f47',stroke_width=2,stroke_fill='white')
        pivot=data['pivot'];d.line((pivot[0]-12,pivot[1],pivot[0]+12,pivot[1]),fill='#52836e',width=3)
        d.line((pivot[0],pivot[1]-12,pivot[0],pivot[1]+12),fill='#52836e',width=3)
        d.text((45,35),f'SE / {frame} / target action; LEFT arm may balance naturally',font=font,fill='#203c42')
        path=BASE/'guides'/f'SE-{frame}.png';path.parent.mkdir(exist_ok=True);guide.convert('RGB').save(path)
        prompt=common+'\n\nTHIS FRAME '+frame+': '+descriptions[frame]
        job_id=f'POSE-R002-SE-{frame}-A01';job=BASE/'attempts'/job_id
        refs=[BASE/'inputs/anchor-B-F05.png',path]
        write(job/'prompt.txt',prompt+'\n')
        write(job/'tool-packet.json',{'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(p) for p in refs]})
        write(job/'inputs.json',{'job_id':job_id,'lab_id':'pose','experiment_id':'R002','frame':frame,'direction':'SE','references':[{'order':i+1,'role':'OWNER_ACCEPTED_IDENTITY_F05_ANCHOR' if i==0 else 'THIS_FRAME_TARGET_GUIDE','path':str(p),'sha256':sha(p)} for i,p in enumerate(refs)],'output_path':str(job/'raw.png'),'prompt_sha256':sha(job/'prompt.txt'),'requested_model':'gpt-6-luna','backing_image_model':'UNKNOWN'})
        guide_records.append({'frame':frame,'source_canvas':size,'guide_canvas':[1254,1254],'guide_sha256':sha(path),'right_chain_px':{k:points[k] for k in ['Rshoulder','Relbow','Rwrist','guard','tip']},'pivot':pivot,'left_exact_pose_is_advisory':True})
    write(BASE/'inputs/source-index.json',{'sources':rows,'anchor_scope':'Owner accepted both R001 images, selected B for F05 elbow correspondence. No new generation of F05.'})
    write(BASE/'checks/guide-build.json',{'guides':guide_records,'guide_resize':'Uniform LANCZOS for reference only','sprite_resize_or_translation':False,'image_calls':0})
    print(json.dumps({'status':'R002_SIX_JOBS_PREPARED','source_files':len(rows),'new_jobs':len(FRAMES),'image_calls':0}))


if __name__=='__main__':main()
