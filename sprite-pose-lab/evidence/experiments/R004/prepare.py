"""Joint-context SE action atlas diagnostic. Prepare only; no model calls."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
OLD=BASE.parent/'R003'
JOB='POSE-R004-SE-ATLAS-A01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    data=obj if isinstance(obj,bytes) else (obj.encode() if isinstance(obj,str) else (json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
    assert not path.exists(),'Prepare once: '+str(path)
    path.write_bytes(data)


sources=[('anchor-B-F05.png',OLD/'inputs/anchor-B-F05.png'),('owner-binding.json',OLD/'inputs/owner-binding.json'),
 ('parent-hold-before.json',ROOT/'sprite-layer-lab/runtime/generation-hold.json'),('actors.json',BASE.parent/'R002/inputs/actors.json')]
for n in range(1,9):
    frame=f'F{n:02}';source='F01' if n==8 else frame
    d=ROOT/f'sprite-layer-lab/evidence/experiments/R015/guides/SE/{source}'
    sources.extend([(frame+'-volume.png',d/'color-shading.png'),(frame+'-joints.json',d/'landmarks.json')])
for name,src in sources:save(BASE/'inputs'/name,src.read_bytes())
save(BASE/'inputs/source-index.json',[{'source':str(src),'copy':'inputs/'+name,'sha256':sha(src)}for name,src in sources])
atlas=Image.new('RGB',(1254,1254),'white');draw=ImageDraw.Draw(atlas);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',15);grid=[]
for i in range(9):
    x=i%3*418;y=i//3*418;draw.rectangle((x,y,x+417,y+417),outline='#b8c9bf',width=1)
    if i==8:draw.text((x+15,y+15),'CELL 9 MUST STAY EMPTY',font=font,fill='#315549');continue
    f=f'F{i+1:02}';im=Image.open(BASE/'inputs'/f'{f}-volume.png').convert('RGBA').resize((418,418),Image.Resampling.LANCZOS);white=Image.new('RGBA',(418,418),'white');white.alpha_composite(im);atlas.paste(white.convert('RGB'),(x,y))
    draw=ImageDraw.Draw(atlas);draw.rectangle((x,y,x+417,y+417),outline='#b8c9bf',width=1);draw.text((x+10,y+8),f+' SE / '+str(i+1),font=font,fill='#315549')
    lm=json.loads((BASE/'inputs'/f'{f}-joints.json').read_text(encoding='utf-8'));points=lm['projected_joints'];q=lambda name:(x+points[name][0]*418/512,y+points[name][1]*418/512)
    for a,b in [('Rshoulder','Relbow'),('Relbow','Rwrist'),('pommel','guard'),('guard','tip')]:draw.line([q(a),q(b)],fill='#922a4f',width=2)
    for name in ['Rshoulder','Relbow','Rwrist']:cx,cy=q(name);draw.ellipse((cx-2,cy-2,cx+2,cy+2),fill='#922a4f')
    grid.append({'frame':f,'row':i//3,'column':i%3,'rect':[x,y,x+418,y+418],'guide_uniform_scale':418/512,'pivot_in_cell':[209,959.7679596858778/3]})
(BASE/'guides').mkdir(exist_ok=True);atlas.save(BASE/'guides/SE-action-atlas.png')
prompt='''Create a SINGLE transparent 1254x1254 RGBA sprite sheet with an EXACT 3-column by 3-row grid, each cell exactly418x418 pixels. ONE character per occupied cell, cells1 through8 in reading order; bottom-right cell9 stays completely transparent. No labels, borders, panels, ground, shadows or effects in the result.
Reference1 supplies only the owner-accepted white-haired character's identity, navy SHORT coat, gray shoulder armor and bracers, brown belt, dark trousers, rounded dark boots, clean dark linework and two-step 2D cel shading. Reference2 supplies the COMPLETE eight-phase action, fixed cell layout, SE orthographic camera and placement. Do not copy Reference1's single lunge into all cells. No blocky 3D surfaces in finished art.
Across ALL cells keep the SAME apparent head/torso/boot sizes, character proportions, camera yaw-45/pitch30, visual detail and whole-cell root placement. Movement must come from the given body pose, not zoom or recenter. Keep the full sword within its own cell; no body/weapon pixels crossing into a neighboring cell or cell9.
Anatomical RIGHT holds one sword; anatomical LEFT is empty and balances naturally with a neutral wrist. Do not mirror hands. The marked right-chain grip is a grasp-centre proxy, not a wrist cuff. Continuous shoulder/elbow/wrist/hand and natural finger wrap; no duplicated limbs, bent blade axis or left-hand weapon. Hidden palm details stay hidden rather than twisting to show them.
SE means facing screen-right and toward the viewer. ONE continuous non-combat practice movement:
CELL1 F01 relaxed standing, right hand low, sword points mostly down close beside the body, not a sideways thrust.
CELL2 F02 start lifting right elbow and grip toward head, knees prepare.
CELL3 F03 right arm bent, grip above head, clear overhead windup, torso prepares.
CELL4 F04 left lead foot steps into stance, torso rotates forward, right arm still raised/bent at the start of the downward movement.
CELL5 F05 main downward-to-forward movement into left-lead lunge; bent weapon elbow transitions toward forward reach, free left hand may lower naturally.
CELL6 F06 follow through lower forward, same lunge/support locations as cell5, sword lowered, no sudden foot reset.
CELL7 F07 recover from lunge, bring grip back beside body, return toward neutral stance.
CELL8 F08 return to the SAME neutral pose and down-held sword as cell1.
CELL9 EMPTY. Preserve reference2's grid. Exactly one sheet, one raw candidate; no alternates or cleaned copy. Technical guide marks must not appear in the sprite sheet.'''
packet={'prompt':prompt,'transparent_background':True,'referenced_image_paths':[str(BASE/'inputs/anchor-B-F05.png'),str(BASE/'guides/SE-action-atlas.png')]}
job=BASE/'attempts'/JOB;save(job/'prompt.txt',prompt+'\n');save(job/'tool-packet.json',packet)
save(job/'inputs.json',{'job_id':JOB,'lab_id':'pose','experiment':'R004','direction':'SE','frame':'WHOLE_ATLAS','references':[{'path':p,'sha256':sha(Path(p))}for p in packet['referenced_image_paths']],'output_path':str(job/'raw.png'),'backing_image_model':'UNKNOWN'})
guard=(OLD/'dispatch.py').read_text(encoding='utf-8').replace("JOBS = {'F04': 'POSE-R003-SE-F04-A01'}","JOBS = {'SE': 'POSE-R004-SE-ATLAS-A01'}")
save(BASE/'dispatch.py',guard)
test=(OLD/'test_dispatch.py').read_text(encoding='utf-8').replace('R003','R004').replace('r003','r004').replace("JOBS['F04']","JOBS['SE']").replace("validate('F04'","validate('SE'")
save(BASE/'test_dispatch.py',test)
wrapper=(OLD/'attempts/POSE-R003-SE-F04-A01/function-call.js').read_text(encoding='utf-8').replace('R003','R004').replace('--arm F04','--arm SE').replace('POSE-R004-SE-F04-A01','POSE-R004-SE-ATLAS-A01')
save(job/'function-call.js',wrapper)
save(BASE/'contract.json',{'id':'POSE-R004-CONTRACT-v1','purpose':'SE FULL ACTION DIAGNOSTIC ATLAS, NOT PRODUCTION ADOPTION',
 'hypothesis':'Joint eight-phase context may make phase order and scale consistency easier to retain than independent whole-character calls.',
 'comparison_limits':['joint context, effective per-frame resolution and generation granularity all change','one sheet, no causal success-rate claim','all eight cells are from one call, not eight independent trials','new atlas F05 is NOT owner-accepted B; original B stays separate and untouched'],
 'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},'case':{'direction':'SE','action':'atk01','cells':9,'occupied_cells':8,'grid':[3,3],'expected_native':[1254,1254],'expected_cell':[418,418]},
 'dimension_policy':'1254 square required for normal export. If other square native size divisible by3: fixed equal native cells only, requested-canvas FAIL, retain diagnostic. If non-square or indivisible: no guessed extraction, retain whole raw and record grid-destination failure.',
 'grid':grid,'output_crop':'Fixed whole cells only. No bbox crop, per-frame move/scale/flip/cleanup. Guide reduction is uniform reference preparation, not final-art repair.',
 'timing_ms':[90,90,140,65,65,95,110,90], 'animation_F08':'Preserve raw cell8 for inspection; diagnostic playback F08 byte-copies extracted F01. Eight exposures, seven selected contents, 745ms once ending F08.',
 'F05':'New raw cell5 is unaccepted candidate; compare separately to original B, never label it original B or overwrite B.',
 'checks':['native dimensions/alpha/grid blank9/leak/clipping','all raw cells/guide/whole atlas shown','phase order and right weapon, empty left, visible shoulder/elbow/grip or UNKNOWN','same-cell head/torso/boots sizes and contact drift without sword-total-bbox inference','full one-shot/ground/pivot/declared root motion'],
 'stops':['moderation/hash/role/destination failure','one call exhausted','unclear grid correspondence: no guessed extraction','SE not readable: no other-direction calls under this contract'],
 'next':'If SE phase sequence readable, separately review N back-facing whole atlas, then other directions; no extra allowance here.',
 'owner_review':'NOT_REVIEWED','luna_session':'01a1ec7e-b958-7c41-a61c-63f19eba1669','backing_image_model':'UNKNOWN'})
run=subprocess.run([sys.executable,'-X','utf8','-m','unittest','-v','test_dispatch.py'],cwd=BASE,capture_output=True,text=True)
save(BASE/'checks/guard-unittest.json',{'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr});assert run.returncode==0
save(BASE/'checks/guide-build.json',{'canvas':[1254,1254],'grid':[3,3],'cell':[418,418],'source_native':[512,512],'uniform_guide_scale':418/512,'F08_guide_copy_F01':sha(BASE/'inputs/F08-volume.png')==sha(BASE/'inputs/F01-volume.png'),'art_output_edits':0})
files=[p for p in BASE.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
save(BASE/'contracts/preflight-candidate.json',{'id':'POSE-R004-PREFLIGHT-v1','status':'AWAITING_EXACT_ASTRA_REVIEW','budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0,'repair_calls':0},'job_ids':[JOB],'bound_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)}for p in sorted(files)],'parent_hold_before_sha256':sha(BASE/'inputs/parent-hold-before.json')})
print(json.dumps({'candidate_sha256':sha(BASE/'contracts/preflight-candidate.json'),'bound_files':len(files),'new_calls':0}))
