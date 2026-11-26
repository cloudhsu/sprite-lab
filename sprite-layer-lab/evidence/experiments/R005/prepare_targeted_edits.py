"""Bounded retry: use the3D layer as edit target and style-only crop atlas."""
from pathlib import Path
import json,hashlib,subprocess,sys
from datetime import datetime,timezone
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
initial=json.loads((root/'contracts/job-queue.json').read_text(encoding='utf-8'))['jobs']
for job in initial:assert (root/'attempts'/job/'execution.json').is_file() and (root/'attempts'/job/'raw.png').is_file()
style=project/'evidence/experiments/R003/attempts/R003-NW-RAISE-BODY-A01/raw.png';image=Image.open(style).convert('RGBA')
atlas=Image.new('RGBA',(960,400),'#edf1ed');draw=ImageDraw.Draw(atlas);font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',17)
crops=[('HAIR',(385,0,775,315)),('COAT',(420,310,715,690)),('ARMOR',(400,290,590,480)),('BOOTS',(210,900,530,1254))]
for i,(name,box) in enumerate(crops):
    piece=image.crop(box);piece.thumbnail((220,340),Image.Resampling.LANCZOS);atlas.alpha_composite(piece,(i*240+(240-piece.width)//2,35));draw.text((i*240+15,8),name+' / STYLE ONLY',font=font,fill='#23433b')
atlas_path=root/'guides/style-material-atlas-v2.png';atlas.save(atlas_path)
put(root/'contracts/style-atlas-provenance.json',{'source_path':str(style),'source_sha256':sha(style),'crops':crops,'layout':[960,400],'purpose':'Style/material examples without a full-character pose/canvas. Deterministic cropping/resampling of existing references, not new artwork.'})
jobs=[]
for part in ['BODY','RIGHT-ARM']:
    name=f'R005-NW-F03-{part}-A02';folder=root/'attempts'/name;folder.mkdir(exist_ok=False);jobs.append(name)
    target=root/'guides/F03'/('complete-body.png' if part=='BODY' else 'complete-right-arm-sword.png')
    hand=project/'evidence/experiments/R002/previews/RIGHT-A04-hand-detail.png'
    references=[{'role':'EDIT TARGET: preserve this exact part layout/scale/pose/canvas','path':str(target),'sha256':sha(target)},{'role':'Cropped style/material atlas ONLY,no full-body pose','path':str(atlas_path),'sha256':sha(atlas_path)}]
    if part=='RIGHT-ARM':references.append({'role':'Correct RIGHT palm/thumb/web/four-finger reference only','path':str(hand),'sha256':sha(hand)})
    content=('Keep HEAD,torso,both shoulder armor plates,both complete legs/boots,and the near LEFT arm with empty hand;no right arm or sword. The missing far right arm is intentional.' if part=='BODY' else 'Keep the complete RIGHT sleeve/elbow/gray forearm/RIGHT gripping hand/hilt/guard/full blade and nothing else. Shoulder armor belongs to BODY. Show enough of the RIGHT thumb base,thenar/web and four distinct curled fingers to read it; a smooth ambiguous fist is insufficient. Use natural wrist roll to show the readable right palm like the crop while preserving hand-center/hilt axis and elbow pose; never mirror the hand.')
    prompt=f'''EDIT the FIRST IMAGE below in place into finished2D character artwork. The FIRST IMAGE is the pixel layout authority,not an optional pose suggestion. Preserve its1254x1254 canvas,part sizes,anchor positions,boot placements and full empty margins.

EDIT TARGET: {target}
STYLE ONLY ATLAS: {atlas_path}
{('RIGHT-HAND ANATOMY CROP: '+str(hand)) if part=='RIGHT-ARM' else ''}

Replace the simple3D proxy surfaces with the same white-haired swordsman style: silver-white layered hair,navy short fitted coat,cool-gray armor,brown belt,dark trousers/boots;crisp dark outlines,flat filled colors,two-step cel shading. The atlas gives material/hair design only. Do not infer a new standing pose or fill the canvas from the atlas. No block mannequin look remains; retain the3D target's structural geometry while drawing refined clothing and anatomy.

CONTENT: {content}

This is NW F03 overhead preparation,back/oblique view with fixed30degree orthographic camera. Maintain the FIRST IMAGE's actual projected lengths,not full side-view limb lengths. Do not enlarge isolated pieces. Paint detail around the existing joints and silhouettes; small clothing/hair refinements are allowed,large body/foot/hand/sword displacement is not. Do not change calf lengths or foot baseline to imitate previous artwork. Keep the first target's shoulder/elbow/hand arrangement; the blade stays one rigid straight complete blade.

Output one1254x1254 RGBA source with genuine transparency. Preserve transparent unused canvas. No new body parts,text,diagram markers,floor,shadow,glow,slash effects or checkerboard. Never scale/crop/recenter the result. One raw edited image only.'''
    put(folder/'prompt.txt',prompt);put(folder/'inputs.json',{'part':part,'frame':'F03','strategy':'GUIDE_AS_EDIT_TARGET_PLUS_CROPPED_STYLE','ordered_references':references,'base_attempt':f'R005-NW-F03-{part}-A01','change_scope':'Combined prompt/input-role strategy; not a controlled attribution to a single word or reference order.','pose/canvas/thresholds':'Unchanged from formal-trial-v1','source_gate':'Raw image observed before alignment; all failed sources retained.'})
doc='R005-DOC-WORKFLOW-A01';folder=root/'attempts'/doc;folder.mkdir(exist_ok=False);jobs.append(doc)
put(folder/'prompt.txt','''Create one clear professional infographic illustrating a layered2D game-sprite production workflow. This is a DOCUMENTATION EXPLANATION,not a generated game frame and not a data-result chart. Use Traditional Chinese large short labels,small simple3D mannequin/skeleton/layer/checkmark/document icons,white/very pale filled rounded cards,teal/navy accents and thin arrows. Crisp flat vector-like illustration,comfortable spacing,genuinely transparent background outside the cards. Square or landscape composition with eight numbered cards in two rows,reading left-to-right across row1 then row2. Exact labels:「1 凍結契約」「2 3D導引」「3 產2D圖層」「4 觀測骨架」「5 比較檢查」「6 圖層合成」「7 視覺驗收」「8 記錄評估」. Connect1→2→3→4→5→6→7→8. Show a subtle feedback arrow from5 back to3 labeled「修正來源」. The3D guide icon should show one raised-arm pose seen from two views;the layer icon shows separate body and a complete right arm+sword,then composited character. Do not depict hand-swapping or shortened swords. Footer in large readable text:「完整部件先驗證，再依深度遮擋」. No claims of100% success,no numerical benchmark,not all-green approvals. Keep the text readable and the workflow semantically correct.''')
put(folder/'inputs.json',{'asset_kind':'DOCUMENTATION_ILLUSTRATION','role':'User-requested visual explanation; not experiment outcome or anatomy/pose sample.','ordered_references':[],'text_authority':'workflow.json and Markdown steps','separate_from_art_call_budget':True})
put(root/'contracts/targeted-edits-v2.json',{'created_at_utc':datetime.now(timezone.utc).isoformat(),'initial_four_rerun':False,'targeted_art_retries':2,'documentation_image_calls':1,'jobs':jobs,'trigger':'Initial F03 sources have visible canvas/proportion drift relative to guide; F03 hand anatomy not independently readable. Initial strict comparison still being recorded.','change':'Use same3D part as explicit edit target; crop style atlas removes full-body pose/layout bias; hand-only right anatomy crop.','fixed':'SameNW F03 geometry,character design,targetcanvas,comparison thresholds,no pose fitting before raw observations.','attribution_limit':'Several input-role changes comprise one strategy revision; cannot attribute improvement to any single change.','reference_artifact_hashes':{'style_atlas':sha(atlas_path)}})
put(root/'contracts/followup-job-queue.json',{'jobs':jobs})
print(json.dumps({'targeted_retries':2,'doc_illustration':1,'jobs':jobs}))
