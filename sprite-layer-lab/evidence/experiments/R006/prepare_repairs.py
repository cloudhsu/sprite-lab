"""Apply predeclared per-frame call cap; share LEFT-only anatomy pool fairly."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
left=root.parent/'R005/guides/LEFT-A04-owner-repair-reference.png'
atlas=root/'inputs/style-atlas-v3.png';jobs=[]
for frame,method in [('F03','A'),('F03','B'),('F05','B'),('F05','A')]:
    part='BODY' if method=='A' else 'FULL'
    old=root/f'attempts/R006-{method}-NW-{frame}-{part}-A01/raw.png'
    # A/F03 severe whole BODY scale drift needs fresh same-guide edit; others local.
    target=root.parent/'R005'/f'guides/{frame}/complete-body.png' if method=='A' and frame=='F03' else old
    folder=root/f'attempts/R006-{method}-NW-{frame}-{part}-A02';folder.mkdir(exist_ok=False);jobs.append(folder.name)
    refs=[{'role':'EDIT TARGET; exact1254canvas','path':str(target),'sha256':sha(target)},
          {'role':'common LEFT anatomy pool; LEFT-only crop,never RIGHT','path':str(left),'sha256':sha(left)},
          {'role':'same appearance/material atlas only','path':str(atlas),'sha256':sha(atlas)}]
    scope=('BODY only: head,neck,navycoat,shoulderplates,bothlegs/boots,andcompleteEMPTYLEFTarmWITHGRAYBRACER. FarRIGHTarm/hand/sword intentionally absent.' if method=='A' else
           'Keep complete character and existing anatomicalRIGHT weapon arm/hand/sword,all armor/boots/hair and NW attack phase. EMPTY LEFT arm is the near arm beside waist.')
    geometry=('The3D edit target fixes the entire BODY size. Keep head center near(629,505),boots near(550,970) and(696,963),nearleftshoulder near(568,604). Paint around the existing target surfaces. Do not enlarge to fill the canvas. The previous BODY was oversized; no prior full-body artwork is supplied as pose reference.' if method=='A' and frame=='F03' else
              'Preserve the first image character size,joint positions,feet,head,body pose and margins. This is a local hand/wrist repair,not a new pose or new character scale.')
    extra=('Keep the complete sword a single rigid straight object: pommel,hilt,guard and blade axes collinear. Let the right fingers wrap this fixed straight hilt without bending the wrist backward. Do not change the existing slash direction to expose hidden shoulder/elbow.' if method=='B' else 'Do not add a sword or anatomicalRIGHT arm; its source is retained separately.')
    prompt=f'''Use case: precise-object-edit / sketch-to-render as appropriate to the supplied target.
{chr(10).join(f'Image{i+1} [{r["role"]}]: {r["path"]}' for i,r in enumerate(refs))}

Output one1254x1254 transparentRGBA sprite source. {scope}
{geometry}

Repair the EMPTY ANATOMICAL LEFT hand and wrist: use a relaxed half-open left hand beside the waist,not an ambiguous tight fist. Preserve the existing near LEFT elbow and gray forearm bracer length; the palm's long axis should continue the distal forearm naturally,with a nearly neutral wrist and gently curled fingers. Make the left thumb ROOT and its WEB with the index finger independently readable from the actual visible dorsal/palmar surface. The supplied LEFT-only crop is anatomy reference,not a command to dangle the entire arm or mirror it. Never copy a right-hand grip onto this empty arm. A label sayingLEFT is insufficient; the thumb/web/finger topology must support it. Keep the shoulder-elbow-forearm-wrist-palm chain continuous,without sharp lateral kink or folded-back palm.

{extra}
Same white/silver hair,navy fitted coat,gray shoulder AND forearm armor,brown belt,dark pants/boots,crisp outlines,flatcolors,two-stepcelshading,NW backoblique30deg orthographiccamera. Preserve transparent empty margins. No scale,crop,recenter,rotation,extra limbs,props,background,text,glow,shadow or effects. Render artwork,not proxy blocks. Return exactly one raw image.'''
    put(folder/'prompt.txt',prompt)
    put(folder/'inputs.json',{'method':method,'frame':frame,'part':part,'attempt':2,'ordered_references':refs,
       'repair_of':old.parent.name,'reason':'A/F03 BODY severe scale/layout drift; other cases visible LEFT hand unresolved. B also rigid sword-axis review.',
       'shared_reference_pool':'Same LEFT-only crop available to both methods; include only relevant left anatomy, unlike initial right-only shared crop.',
       'call_cap_including_originals':3,'original_input_and_findings_preserved':True})
put(root/'contracts/repair-v2.json',{'created_at_utc':datetime.now(timezone.utc).isoformat(),
 'jobs':jobs,'calls_after_this_queue':{'A':6,'B':4},
 'reason':'Resolve visible required LEFT-hand uncertainty, plus A/F03 severe body scale/clipping. Only one A part can retry at3calls/frame; F03 BODY selected over ARM because oversized torso/legs and clipping affect final assembly. Any remaining ARM-axis defect is retained,not erased.',
 'shared_reference_source':str(left),'shared_reference_sha256':sha(left),
 'left_reference_review':'Astra LEFT_SUPPORTED medium; no model guarantee.',
 'attribution_limit':'Repair strategy combines LEFT-only routing,semi-open hand/neutral wrist,and forA/F03 guide-layout reinforcement. No single-phrase causal claim.',
 'initial_sources_do_not_change':True})
put(root/'contracts/repair-job-queue.json',{'jobs':jobs})
print(json.dumps({'jobs':jobs,'calls_after':{'A':6,'B':4}}))
