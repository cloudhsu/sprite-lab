"""Reuse reviewed R004 atlas method for explicitly named direction trials.

Prepares only. Existing Astra must review the resulting exact hashes before
root installs a bounded pose allowance. No hold changes or model calls here.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
from PIL import Image,ImageDraw,ImageFont

APP=relocate(Path(__file__)).resolve().parents[1]
ROOT=APP.parent
VIEWS={
 'N':'N is a STRICT BACK view, facing away from the viewer. NO visible face or front chest. Show back hair, back coat and armor, heels/back of boots. Do not copy the SE face or sideways lunge orientation from Reference1. Anatomical RIGHT remains right even when naturally hidden by the torso.',
 'NE':'NE is a BACK three-quarter view, facing screen-right and away from the viewer. Back of hair/coat dominates; do not show the SE front-facing face. Anatomical right sword may be occluded; do not move it to the near left arm.',
 'E':'E is a strict SIDE profile facing screen-right. Follow this side-view projection, not Reference1 front three-quarter. Near/far arm overlap follows the guide; never mirror hand ownership.',
 'S':'S is a FRONT view facing the viewer. The forward sword is foreshortened toward the camera; do not turn it into a long side-on horizontal blade to make it visible. Respect natural hand/body occlusion.',
 'SW':'SW is a FRONT three-quarter view facing screen-left and toward the viewer. Preserve anatomical right sword and left empty; do not mirror the SE sprite because that would swap ownership.',
 'W':'W is a strict SIDE profile facing screen-left. Preserve anatomical right sword even if the torso occludes the far arm. Do not mirror E or pull the far shoulder/hand to the near side.',
 'NW':'NW is a BACK three-quarter view facing screen-left and away. Show back hair and coat; right weapon arm may be hidden behind torso, while left empty arm is nearer. Do not swap hands to expose the sword.'}
YAW={'N':90,'NE':45,'E':0,'S':-90,'SW':-135,'W':180,'NW':135}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def prepare(round_id,directions,resume_after_preparation_failure=False):
    assert round_id.startswith('R') and round_id[1:].isdigit() and directions and len(set(directions))==len(directions) and all(d in VIEWS for d in directions)
    base=relocate(APP/'evidence/experiments'/round_id)
    if base.exists():
        assert resume_after_preparation_failure and {p.name for p in base.iterdir()}=={'history'},'Round exists; retain before revision'
    else:base.mkdir(parents=True)
    def save(path,obj):
        path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
        path.write_bytes(obj if isinstance(obj,bytes) else (obj.encode() if isinstance(obj,str) else (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()))
    sources=[('anchor-B-F05.png',relocate(APP/'evidence/experiments/R004/inputs/anchor-B-F05.png')),('parent-hold-before.json',ROOT/'sprite-layer-lab/runtime/generation-hold.json'),('actors.json',relocate(APP/'evidence/experiments/R004/inputs/actors.json')),('generator.py.snapshot',relocate(Path(__file__)))]
    for d in directions:
        for i in range(1,9):
            f=f'F{i:02}';srcf='F01' if i==8 else f
            source=relocate(ROOT/f'sprite-layer-lab/evidence/experiments/R015/guides/{d}/{srcf}') if d!='NW' else relocate(ROOT/f'sprite-layer-lab/evidence/experiments/R014/guides/{srcf}')
            sources.append((d+'/'+f+'-volume.png',source/'color-shading.png'))
            sources.append((d+'/'+f+'-joints.json',source/'landmarks.json')) if d!='NW' else sources.append((d+'/'+f+'-world-joints.json',relocate(ROOT/f'sprite-layer-lab/evidence/experiments/R014/model/{srcf}-landmarks.json')))
    if 'NW' in directions:sources.append(('projector.py.snapshot',relocate(ROOT/'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py')))
    for name,src in sources:save(base/'inputs'/name,src.read_bytes())
    save(base/'inputs/source-index.json',[{'source':str(s),'copy':'inputs/'+n,'sha256':sha(s)}for n,s in sources])
    if 'NW' in directions:
        spec=importlib.util.spec_from_file_location('existing_pose_projector',relocate(ROOT/'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py'))
        projector=importlib.util.module_from_spec(spec);spec.loader.exec_module(projector)
        for i in range(1,9):
            f=f'F{i:02}';world=json.loads((base/'inputs/NW'/f'{f}-world-joints.json').read_text(encoding='utf-8'));camera=world['camera']
            names=list(world['joints']);projected=projector.camera_project([world['joints'][n]for n in names],135,camera['pitch_degrees'])
            points={n:[float(projected[j,0]*camera['scale_px_per_unit']+camera['origin'][0]),float(projected[j,1]*camera['scale_px_per_unit']+camera['origin'][1])]for j,n in enumerate(names)}
            save(base/'inputs/NW'/f'{f}-joints.json',{'frame':f,'direction':'NW','yaw':135,'native_canvas':[512,512],'projected_joints':points,'derivation':'Existing camera_project, world camera scale/origin; no new projection convention','world_source_sha256':sha(base/'inputs/NW'/f'{f}-world-joints.json'),'projector_sha256':sha(base/'inputs/projector.py.snapshot')})
    original=json.loads((relocate(APP/'evidence/experiments/R004/attempts/POSE-R004-SE-ATLAS-A01/tool-packet.json')).read_text(encoding='utf-8'))['prompt']
    for d in directions:
        atlas=Image.new('RGB',(1254,1254),'white');draw=ImageDraw.Draw(atlas);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15)
        for i in range(9):
            x=i%3*418;y=i//3*418
            if i<8:
                f=f'F{i+1:02}';im=Image.open(base/'inputs'/d/(f+'-volume.png')).convert('RGBA').resize((418,418),Image.Resampling.LANCZOS)
                white=Image.new('RGBA',(418,418),'white');white.alpha_composite(im);atlas.paste(white.convert('RGB'),(x,y));draw=ImageDraw.Draw(atlas)
                draw.text((x+10,y+8),f+' '+d+' / '+str(i+1),font=font,fill='#315549')
                lm=json.loads((base/'inputs'/d/(f+'-joints.json')).read_text(encoding='utf-8'));pts=lm['projected_joints'];q=lambda n:(x+pts[n][0]*418/512,y+pts[n][1]*418/512)
                for a,b in [('Rshoulder','Relbow'),('Relbow','Rwrist'),('pommel','guard'),('guard','tip')]:draw.line([q(a),q(b)],fill='#922a4f',width=2)
                for n in ['Rshoulder','Relbow','Rwrist']:cx,cy=q(n);draw.ellipse((cx-2,cy-2,cx+2,cy+2),fill='#922a4f')
            else:draw.text((x+15,y+15),'CELL 9 MUST STAY EMPTY',font=font,fill='#315549')
            draw.rectangle((x,y,x+417,y+417),outline='#b8c9bf',width=1)
        (base/'guides').mkdir(exist_ok=True);atlas.save(base/'guides'/f'{d}-action-atlas.png')
        prompt=original.replace('SE orthographic camera',d+' orthographic camera').replace('camera yaw-45/pitch30',f'camera yaw{YAW[d]}/pitch30').replace('SE means facing screen-right and toward the viewer.',VIEWS[d])
        job_id=f'POSE-{round_id}-{d}-ATLAS-A01';job=base/'attempts'/job_id
        packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(base/'inputs/anchor-B-F05.png'),str(base/'guides'/f'{d}-action-atlas.png')]}
        save(job/'prompt.txt',prompt+'\n');save(job/'tool-packet.json',packet)
        save(job/'inputs.json',{'job_id':job_id,'lab_id':'pose','experiment':round_id,'direction':d,'references':[{'path':p,'sha256':sha(relocate(Path(p)))}for p in packet['referenced_image_paths']],'output_path':str(job/'raw.png'),'requested_model':'gpt-6-luna','backing_image_model':'UNKNOWN'})
        wrapper=(relocate(APP/'evidence/experiments/R004/attempts/POSE-R004-SE-ATLAS-A01/function-call.js')).read_text(encoding='utf-8').replace('R004',round_id).replace('--arm SE','--arm '+d).replace(f'POSE-{round_id}-SE-ATLAS-A01',job_id)
        save(job/'function-call.js',wrapper)
    old=relocate(APP/'evidence/experiments/R002')
    jobs={d:f'POSE-{round_id}-{d}-ATLAS-A01'for d in directions}
    guard=(old/'dispatch.py').read_text(encoding='utf-8');a=guard.index('JOBS = ');z=guard.index('\n',a);guard=guard[:a]+'JOBS = '+repr(jobs)+guard[z:];guard=guard.replace("'total_image_calls': 6",f"'total_image_calls': {len(directions)}")
    save(base/'dispatch.py',guard)
    test=(old/'test_dispatch.py').read_text(encoding='utf-8').replace('R002',round_id).replace('r002',round_id.lower()).replace("JOBS['F04']",f"JOBS['{directions[0]}']").replace("validate('F04'",f"validate('{directions[0]}'").replace("'total_image_calls':6",f"'total_image_calls':{len(directions)}")
    save(base/'test_dispatch.py',test)
    batches=[directions[i:i+2]for i in range(0,len(directions),2)]
    for n,ds in enumerate(batches,1):
        # Same bounded two-request pattern reviewed in R002; independent stores and artifacts.
        template=(old/'contracts/batch-01.js').read_text(encoding='utf-8').replace('R002',round_id)
        template=template.replace('const frames=["F04", "F06"];','const frames='+json.dumps(ds)+';')
        template=template.replace(f'const job="POSE-{round_id}-SE-"+frame+"-A01";',f'const job="POSE-{round_id}-"+frame+"-ATLAS-A01";')
        save(base/'contracts'/f'batch-{n:02}.js',template)
    contract=json.loads((relocate(APP/'evidence/experiments/R004/contract.json')).read_text(encoding='utf-8'))
    contract.update(id=f'POSE-{round_id}-CONTRACT-v1',purpose='DIRECTIONAL FULL ACTION ATLAS DIAGNOSTIC, NOT PRODUCTION ADOPTION',directions=directions,
      hypothesis='The same atlas context can retain target camera/facing and anatomical ownership across new directions; static pose guides do not prove generated anatomy.',
      budget={'total_image_calls':len(directions),'per_job':1,'automatic_retry':0,'repair_calls':0},batches=batches,
      direction_gates='Each current pair only; root validates artifacts and existing Astra checks facing/phase/scale. Wrong-facing direction pauses its expansion; any moderation stops all not-started jobs. No automatic retry.',
      scope='Only named directions; author has accepted none of these new cells or animations. F05 new per direction; original B retained separately.')
    contract['case'].pop('direction');contract['case']['directions']=directions;contract['next']='Complete direction/cross-direction visual and playback review; further calls require another reviewed contract.'
    contract['stops']=['moderation/hash/role/destination failure stops all not-started jobs','each named job one call only, no retries; total budget as declared','unclear grid correspondence: no guessed extraction','root records facing/phase/scale findings and existing Astra reviews current pair before next pair; unrelated directions remain diagnostic candidates, not production acceptance']
    save(base/'contract.json',contract)
    run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_dispatch.py'],cwd=base,capture_output=True,text=True);save(base/'checks/guard-unittest.json',{'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr});assert run.returncode==0
    save(base/'checks/preparation.json',{'generator':str(relocate(Path(__file__))),'generator_sha256':sha(relocate(Path(__file__))),'directions':directions,'guide_canvas':[1254,1254],'cell':[418,418],'native_volume':[512,512],'uniform_guide_scale':418/512,'new_image_calls':0,'max_concurrent_calls':2})
    files=[p for p in base.rglob('*')if p.is_file() and '__pycache__' not in p.parts]
    save(base/'contracts/preflight-candidate.json',{'id':f'POSE-{round_id}-PREFLIGHT-v1','status':'AWAITING_EXACT_ASTRA_REVIEW','budget':contract['budget'],'job_ids':list(jobs.values()),'max_concurrent_calls':2,'bound_files':[{'path':lab_relative(p, ROOT).as_posix(),'sha256':sha(p)}for p in sorted(files)],'parent_hold_before_sha256':sha(base/'inputs/parent-hold-before.json')})
    print(json.dumps({'round':round_id,'candidate':sha(base/'contracts/preflight-candidate.json'),'bound_files':len(files),'directions':directions}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--round',required=True);p.add_argument('--directions',nargs='+',required=True);p.add_argument('--resume-after-preparation-failure',action='store_true');a=p.parse_args();prepare(a.round,a.directions,a.resume_after_preparation_failure)
