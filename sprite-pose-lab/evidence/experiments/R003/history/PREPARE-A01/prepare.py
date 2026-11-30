"""Add accepted rear-boot pixels at original coordinates to the F04 guide.

Reference preparation only; the failed F04 and accepted F05 are never edited.
"""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
OLD=BASE.parent/'R002'
JOB='POSE-R003-SE-F04-A01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode() if not isinstance(obj,str) else obj.encode()
    assert not path.exists(),'Prepare once, retain previous files: '+str(path)
    path.write_bytes(data)


sources=[('anchor-B-F05.png',OLD/'inputs/anchor-B-F05.png'),('F04-guide-before.png',OLD/'guides/SE-F04.png'),
 ('owner-binding.json',OLD/'inputs/owner-binding.json'),('parent-hold-before.json',ROOT/'sprite-layer-lab/runtime/generation-hold.json'),
 ('F04-control-raw.png',OLD/'attempts/POSE-R002-SE-F04-A01/raw.png'),('F04-joints.json',OLD/'inputs/F04-joints.json')]
for name,src in sources:save(BASE/'inputs'/name,src.read_text(encoding='utf-8')) if src.suffix=='.json' else None
for name,src in sources:
    if src.suffix!='.json':
        dst=BASE/'inputs'/name;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();shutil.copyfile(src,dst)
    assert sha(BASE/'inputs'/name)==sha(src)
save(BASE/'inputs/source-index.json',[{'source':str(src),'copy':'inputs/'+name,'sha256':sha(src)}for name,src in sources])
anchor=Image.open(BASE/'inputs/anchor-B-F05.png').convert('RGBA')
guide=Image.open(BASE/'inputs/F04-guide-before.png').convert('RGBA')
# A declared rectangular reference excerpt includes rear boot and ankle hem.
# It is not a semantic segmentation or a measurement of the ankle bone.
window=(505,915,590,990)
patch=anchor.crop(window)
(BASE/'guides').mkdir(exist_ok=True)
patch.save(BASE/'guides/B-rear-boot-ankle-reference.png')
guide.alpha_composite(patch,window[:2])
draw=ImageDraw.Draw(guide);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
draw.rectangle(window,outline='#b56b1d',width=2)
draw.text((45,88),'Orange box: accepted B rear boot / ankle pixels at original coordinates.',font=font,fill='#6b481e')
draw.text((45,117),'Use its scale and support placement; head / torso still follow this raised F04 pose.',font=font,fill='#6b481e')
draw.line([(505,960),(390,1018)],fill='#b56b1d',width=2)
draw.text((50,1020),'B boot region: keep size and location; do not enlarge the whole character.',font=font,fill='#6b481e')
guide.convert('RGB').save(BASE/'guides/F04-calibrated.png')
prompt=(OLD/'attempts/POSE-R002-SE-F04-A01/prompt.txt').read_text(encoding='utf-8').rstrip('\n')
prompt+='\n\nSpatial calibration in Reference2: the orange rectangle contains a small original-coordinate excerpt of the accepted B rear boot and ankle hem. It is a placement/size reference, not another limb or final composite. Keep that supporting rear boot the same apparent size and in that place while head and torso adopt the raised F04 pose. Do not enlarge the figure to fill the sword reach. Output only the finished new F04 character; no rectangle, patch seams or calibration marks.'
packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(BASE/'inputs/anchor-B-F05.png'),str(BASE/'guides/F04-calibrated.png')]}
job=BASE/'attempts'/JOB
save(job/'prompt.txt',prompt+'\n');save(job/'tool-packet.json',packet)
save(job/'inputs.json',{'job_id':JOB,'lab_id':'pose','experiment':'R003','frame':'F04','direction':'SE',
 'references':[{'path':p,'sha256':sha(Path(p))}for p in packet['referenced_image_paths']],
 'output_path':str(job/'raw.png'),'prompt_sha256':sha(job/'prompt.txt'),'requested_model':'gpt-6-luna','backing_image_model':'UNKNOWN'})
guard=(OLD/'dispatch.py').read_text(encoding='utf-8').replace("JOBS = {arm: f'POSE-R002-SE-{arm}-A01' for arm in ['F04','F06','F01','F03','F02','F07']}","JOBS = {'F04': 'POSE-R003-SE-F04-A01'}").replace("'total_image_calls': 6","'total_image_calls': 1")
save(BASE/'dispatch.py',guard)
test=(OLD/'test_dispatch.py').read_text(encoding='utf-8').replace('R002','R003').replace('r002','r003').replace("'total_image_calls':6","'total_image_calls':1")
save(BASE/'test_dispatch.py',test)
wrapper=(OLD/'attempts/POSE-R002-SE-F04-A01/function-call.js').read_text(encoding='utf-8').replace('R002','R003')
save(job/'function-call.js',wrapper)
save(BASE/'contract.json',{'id':'POSE-R003-CONTRACT-v1','case':'SE atk01 F04','hypothesis':'Adding exact accepted rear-boot/ankle pixels at original coordinates can reduce scale/placement drift in raised F04.',
 'type':'ONE_NEW_CANDIDATE_WITH_HISTORICAL_CONTROL_NOT_CAUSAL_SUCCESS_RATE',
 'control':'R002 failed F04 retained; uncontrolled model randomness, n=1 each',
 'changed_context':'Original F04 guide plus accepted B rear-boot/ankle rectangular excerpt and explanatory annotations/prompt paragraph',
 'fixed':['same accepted B identity pixels','same F04 action/guide outside added context','1254 canvas','no output scale/translation','right sword, left empty'],
 'reference_window':list(window),'reference_limits':'Rectangle is a visual excerpt incl ankle hem, not semantic boot mask or observed ankle-bone landmark; hidden parts UNKNOWN.',
 'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},
 'checks':['native canvas/alpha and shared edge flags','independent visual rear-boot placement/size vs B, head/torso pose vs F04 guide','F04-F05-F06 continuity','hand/shoulder/grip/sword/boots evidence or UNKNOWN'],
 'stops':['any moderation/hash/role/destination failure','one image returned or no-image error','drift remains: record failure, no automatic retries'],
 'next':'If existing Astra confirms basic adjacency, resume R002 remaining four phases under a recorded gate; other directions require later contracts.',
 'owner_review':'NOT_REVIEWED','luna_session':'01a1ec7e-b958-7c41-a61c-63f19eba1669','backing_image_model':'UNKNOWN'})
save(BASE/'checks/guide-build.json',{'original_anchor_sha256':sha(BASE/'inputs/anchor-B-F05.png'),'window':list(window),'source_pixels_unscaled':True,'patch_size':list(patch.size),'guide_canvas':list(guide.size),'character_output_edits':0})
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_dispatch.py'],cwd=BASE,capture_output=True,text=True)
save(BASE/'checks/guard-unittest.json',{'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr});assert run.returncode==0
bound=[p for p in BASE.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
save(BASE/'contracts/preflight-candidate.json',{'id':'POSE-R003-PREFLIGHT-v1','status':'AWAITING_EXACT_ASTRA_REVIEW',
 'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},'job_ids':[JOB],
 'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in sorted(bound)],'parent_hold_before_sha256':sha(BASE/'inputs/parent-hold-before.json')})
print(json.dumps({'candidate_sha256':sha(BASE/'contracts/preflight-candidate.json'),'bound_files':len(bound),'new_calls':0}))
