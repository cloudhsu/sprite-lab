"""Freeze frame-first full-body motion requirements and author Luna body jobs."""
from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(value,str):f.write(value)
        else:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
quotes=[
('FB-025','這一版雖然已經有元件組合,還有圖層組合概念,而且也明確身體在這個角度有遮住手跟劍,但是揮劍動作,應該是通常第一張是平常持劍,然後接下來是手將劍舉過頭,然後往前揮砍的動作,8張播完後,可以回到第一張的站姿'),
('FB-026','現在並沒有看到揮砍的動作'),
('FB-027','揮砍中,可能因為手舉高劍,往前揮,會有相對的其他身體肢體動作的改變,例如前踩弓步之類,也請注意符合人體的運動動作'),
('FB-028','或著身體姿勢也會隨出劍調整角度斜側身'),
('FB-029','我先前說每一格,是因為每一格有他的動作要點,但是每一格的組成,可以透過圖層,來表達他的動作要點,然後組成的逐格動畫,再來表達這一串動作的要點')]
put(root/'feedback.json',{'round_id':'R003','source':'owner messages in current local session','affected_preview':'R002-FP02 (last shared URL; exact selected browser state not observed)','feedback':[{'id':i,'quote':q} for i,q in quotes],'interpretation':'Frame/action first. Layer decomposition serves each whole-body pose; lifted blade tip alone is not raised arm or a readable overhead forward slash.','previous_disposition':'Motion failed owner review; retain R002 technical layer/recomposition evidence without implying motion acceptance.'})
snap=root/'contracts/source-snapshots';snap.mkdir(parents=True,exist_ok=False)
for name in ['METHOD.md','EXPERIMENT_PLAN.md','00_START_HERE.md']:(snap/(name+'.before-R003')).write_bytes((project/name).read_bytes())
method=project/'METHOD.md';text=method.read_text(encoding='utf-8').replace('版本：0.7','版本：0.8',1)
text+='''

## R003 每格動作先於拆層（0.8）

使用者確認前版有分層和遮擋，但看不到揮砍。每格先定義全身動作要點，再選來源、切層與層序；最後用逐格動畫檢查整串動作，不能用劍尖角度有變代替攻擊動作。F01 正常持劍，F02 抬肘蓄力，F03 握拳／護手越過頭頂，F04 前踏啟斬，F05 向 NW 主斬，F06 隨揮，F07 回收，F08 回 F01。身體需配合側身／肩腰扭轉、重心與前腳弓步，空手用於平衡。F08 與 F01 共用相同姿勢，避免接縫跳位；兩格待機停留合計一次曝光。

R002 上臂八格均朝下且身體固定，是動作設計失敗；機械重組通過不提供動作有效性的證據。R003 保留已辨認的右手來源與尺度參考，重新製作身體姿勢並重新標右肩接點。每格上臂、前臂與握柄劍三軸分別設計；刀與柄保持同軸，腕角不靠反折達標。過頭判斷看握點／護手及肘部，不只看劍尖。

比較完整未遮擋來源與最終剪影。NW 原則仍先持劍臂後身體，不為露出手而放到背面。前腳相對其起點往地面左上跨出，主斬與隨揮保留同一落點；軀幹角度和骨盆跟進，但不把整張平移當作踏步。完整序列與首尾銜接需另外看動畫。姿勢導引是設計輸入，不是生成後偵測或人體動力學驗證。
'''
method.write_text(text,encoding='utf-8')
for name in ['METHOD.md','GOVERNANCE.md','direction-layers.json','ART_BRIEF.md']:(snap/name).write_bytes((project/name).read_bytes())
body=project/'evidence/experiments/R001/layers/R001-BODY-A01.png'
phases=[
{'id':'F01','phase':'平常持劍','body':'IDLE','duration_ms':90,'focal':'握點低於肩，站姿穩定，持劍側與空左手可辨。'},
{'id':'F02','phase':'抬肘／蓄力','body':'RAISE','duration_ms':90,'focal':'拳由腰側升到頭側，肘離開身體，肩與骨盆蓄勢。'},
{'id':'F03','phase':'舉劍過頭','body':'RAISE','duration_ms':140,'focal':'肘高於肩，拳／護手越過髮冠輪廓，身體略側轉。'},
{'id':'F04','phase':'前踏／啟斬','body':'STEP','duration_ms':65,'focal':'前靴向地面左上跨出，握點由高處往面朝方向移動。'},
{'id':'F05','phase':'NW主斬／弓步承重','body':'LUNGE','duration_ms':65,'focal':'前膝彎、後腿伸、軀幹側轉前傾；可見劍刃明確伸出頭肩左上方。'},
{'id':'F06','phase':'隨揮／壓低收勢','body':'LUNGE','duration_ms':95,'focal':'保留主斬前腳落點，握點與劍刃下降，力道沿刀路延續。'},
{'id':'F07','phase':'回重心／收劍','body':'RECOVER','duration_ms':110,'focal':'骨盆回兩腳間，前膝漸伸，手劍靠近身側。'},
{'id':'F08','phase':'回到原站姿','body':'IDLE','duration_ms':90,'focal':'身體、腳、握點、劍向與F01相同；F08到F01無跳位。'}]
designs={
'RAISE':{'head':[590,155],'neck':[580,305],'LS':[455,370],'RS':[680,285],'hip':[565,655],'LH':[505,690],'RH':[605,665],'LK':[440,920],'RK':[710,835],'LF':[350,1200],'RF':[765,1090],'LE':[420,555],'LW':[405,720],'prose':'Anticipation and overhead preparation: shift weight subtly toward the rear/right support boot; keep front/left boot ready to step. Lift the FAR RIGHT shoulder with the future raised weapon arm. Turn upper torso about 10-15 degrees away from the eventual slash, while hips still face NW. Lean back only slightly. Empty near LEFT arm bends gently for balance; do not keep the previous straight dangling arm unchanged.'},
'STEP':{'head':[500,200],'neck':[510,350],'LS':[390,415],'RS':[625,330],'hip':[535,700],'LH':[475,720],'RH':[585,710],'LK':[330,915],'RK':[705,875],'LF':[250,1100],'RF':[765,1090],'LE':[365,590],'LW':[435,690],'prose':'Beginning the forward step and overhead downstroke: front/left boot travels NW in the ground plane (up-left in the picture) relative to its own idle start, halfway to the lunge landing. Rear/right boot retains support. Hip follows forward. Torso starts turning into the stroke, with an oblique side/back angle and a modest forward lean. Near EMPTY LEFT elbow bends and the open hand counterbalances near the waist, clearly empty.'},
'LUNGE':{'head':[420,260],'neck':[450,410],'LS':[340,450],'RS':[565,410],'hip':[510,735],'LH':[440,735],'RH':[570,750],'LK':[255,855],'RK':[690,900],'LF':[140,1030],'RF':[765,1090],'LE':[340,610],'LW':[420,715],'prose':'The forward slash and follow-through: front/left boot has landed NW from its idle position, clearly farther up-left. Bend that front knee substantially in the same direction as its foot; rear/right leg lengthens with rear foot still grounded. Lower the pelvis into a stable fencing lunge. Rotate shoulders and ribs into a slightly more side-on oblique NW view, and lean upper torso toward NW from hips, maintaining a believable spine and neck. Empty near LEFT arm bends/backbalances, with its palm visibly empty. Face remains NW, visible surface is mostly back/left side; do not turn to SE or front portrait.'},
'RECOVER':{'head':[480,190],'neck':[500,345],'LS':[380,405],'RS':[625,345],'hip':[535,680],'LH':[475,710],'RH':[585,690],'LK':[370,925],'RK':[705,865],'LF':[260,1150],'RF':[765,1090],'LE':[350,590],'LW':[365,740],'prose':'Recover from the lunge toward the reference idle pose: draw the front/left boot partway back, straighten its knee, bring pelvis toward the support area between both feet, unwind the oblique shoulders toward the original NW back-three-quarter angle. Rear/right boot maintains its support location. Empty left arm lowers again. This is an actual recovery pose, neither the original static stance nor an attack lunge.'}}
font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',21)
jobs=[]
for key,design in designs.items():
    guide=Image.new('RGB',(1254,1254),'#f0f3ef');draw=ImageDraw.Draw(guide)
    draw.text((30,25),key+' NW BODY POSE DESIGN / not observed anatomy',font=font,fill='#26463d')
    hx,hy=design['head'];draw.ellipse((hx-112,hy-130,hx+112,hy+130),outline='#536c66',width=5)
    for chain in [('neck','hip'),('LS','RS'),('LH','RH'),('hip','LH','LK','LF'),('hip','RH','RK','RF'),('LS','LE','LW')]:draw.line([tuple(design[k]) for k in chain],fill='#708d86',width=11,joint='curve')
    draw.polygon([tuple(design[k]) for k in ['LS','RS','RH','LH']],outline='#a9bab3',width=4)
    for name,point in design.items():
        if not isinstance(point,list):continue
        x,y=point;draw.ellipse((x-7,y-7,x+7,y+7),fill='#c45f45');draw.text((x+10,y+6),name,font=font,fill='#5a5d52')
    for foot in ['LF','RF']:
        x,y=design[foot];draw.ellipse((x-42,y-10,x+42,y+10),outline='#5c8a77',width=3)
    gp=root/'guides'/f'{key}-body-design.png';gp.parent.mkdir(exist_ok=True);guide.save(gp)
    name=f'R003-NW-{key}-BODY-A01';folder=root/'attempts'/name;folder.mkdir(parents=True,exist_ok=False);jobs.append(name)
    prompt=f'''Create ONE transparent modular BODY layer for a 2D game's eight-frame overhead-sword animation, pose {key}. This is a new WHOLE-BODY action pose, not moving a sword on an unchanged torso.

REFERENCE 1, CHARACTER IDENTITY / MATERIALS / BODY SCALE / BASE NW CAMERA ONLY: {body}
REFERENCE 2, POSE DESIGN ONLY (joint markers and lines are guides, never output): {gp}
Inspect both images. Match the same short silver-white hair, navy fitted short coat, cool gray shoulder/forearm armor, brown belt, dark trousers and boots; consistent crisp dark outlines, flat complete color fills, two-step cel shading, same light. Same anatomical proportions, head size and approximate pixel scale as reference1. Do not shrink the person to fit or enlarge the head. Preserve a comfortable transparent margin around every boot and hair strand.

POSE PURPOSE: {design['prose']}
The moving front boot is the anatomical near LEFT leg, the boot that was lower-left in the idle reference. Its foot points with the knee along NW. The far RIGHT leg is rear support. Do not cross or swap legs. Pelvis lowers when lunging; keep believable femur, shin, spine and neck lengths. Torso angle must visibly change with the pose, not just rotate the entire reference bitmap.

MODULAR LAYER CONTENT: show head, neck, torso, coat, belt, BOTH COMPLETE legs and boots, and the COMPLETE near anatomical LEFT arm with an EMPTY left hand in its appropriate balancing gesture. Keep both shoulder armor plates, including the raised/rotated far RIGHT shoulder plate. The far anatomical RIGHT upper sleeve, right arm, right forearm, right hand and weapon are intentionally supplied in a separate complete layer: OMIT those from this BODY image below the far right shoulder plate, like reference1. Keep the torso edge under that shoulder clean for overlap. No severed-limb imagery; this is a conventional modular game animation asset, no injury or combat target. Do not invent a substitute right arm or hand. No sword in the empty left hand.

FINAL COMPOSITION CONTEXT: camera sees NW back three-quarter/oblique side-back. The right weapon arm will act on the chest-front FAR side and be placed first; this BODY with its near left arm is overlaid afterward. Do not put a frozen far arm in this BODY. Do not redraw the original idle pose when the pose guide differs.

Output one RGBA artwork on genuinely transparent background, target1254x1254 at reference character scale. Guide coordinates are approximate pose design, not hard typography. No text, labels, skeleton lines, guide markers, grids, floor, cast shadow, background, aura, slash trails or glow. One character-body layer only.'''
    put(folder/'prompt.txt',prompt)
    put(folder/'inputs.json',{'round_id':'R003','method_version':'0.8','method_sha256':sha(method),'pose_key':key,'ordered_references':[{'role':'identity_material_scale_not_pose','path':str(body),'sha256':sha(body)},{'role':'whole_body_motion_design_not_observation','path':str(gp),'sha256':sha(gp)}],'expected_artifact':'one transparent body excluding far right weapon arm','source_gate':'Independently inspect body facing, actual leg step/weight, anatomy, alpha and label observed shoulder before composing.'})
put(root/'contracts/motion-v1.json',{'id':'R003-MOTION-v1','created_at_utc':datetime.now(timezone.utc).isoformat(),'method_version':'0.8','method_sha256':sha(method),'source_feedback':'../feedback.json','direction':'NW','frames':phases,'whole_body_pose_designs':designs,'generation_budget':{'initial_body_jobs':4,'optional_complete_arm_jobs':2,'targeted_retry_limit':2},'complete_source_before_occlusion':True,'layer_count':'variable, chosen to express each pose; no fixed-count acceptance rule','depth_order_bottom_to_top':['COMPLETE_RIGHT_ARM_HAND_SWORD','BODY_WITH_EMPTY_LEFT_ARM'],'motion_review_required':['Idle not already overhead','Elbow above shoulder and fist/guard above/outside hair at F03','Front left boot moves NW relative to its own idle position; support right boot remains grounded','Torso/shoulder/pelvis angles change for lunge and recovery','Visible blade in head-facing NW space at main slash','F05-F06 landing fixed','F08 matches F01 and no loop jump'],'source_points_are_not_measured_anatomy':True,'owner_acceptance':'PENDING'})
put(root/'contracts/body-job-queue.json',{'jobs':jobs,'runner':'../../../tools/invoke_luna.py','session_reuse':True})
put(root/'00_README.md','# R003 全身動作與分層揮砍\n\n輪次 ID：R003｜版本：1｜狀態：IN_PROGRESS｜2026-11-18\n維護：主代理｜審查：沿用 Astra｜產圖：沿用 Luna｜接受：使用者，PENDING\n\n每格先定義動作要點，再拆層。由待機、抬肘、過頭、前踏、主斬、隨揮、回收，回原站姿。新身體需包含側身轉肩、腰髖、前踩弓步與空手平衡；完整手劍先驗再依NW遮擋合成。生成中，不預先宣告正確。\n\n所有回饋、分格契約、提示詞、原圖、圖層、遮罩、合成與審查保留於本輪；R002-C001不改寫。')
events=project/'evolution.jsonl';assert 'EV-017' not in events.read_text(encoding='utf-8')
with events.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'EV-017','type':'OWNER_MOTION_REJECTION_AND_FRAME_FIRST_REDESIGN','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'source_ref':'evidence/experiments/R003/feedback.json','before_method':'0.7','after_method':'0.8 PROPOSED','actual_new_generation_contract':'R003-MOTION-v1','previous_motion_disposition':'REJECTED','cause':'R002 upper arms all pointed downward and body remained static; tip rotation did not express overhead slash.','change':'Define per-frame whole-body focal points; generate raised/stepping/lunging/recovery bodies with changed torso angles, then align complete right arm sources.','result':'PENDING','origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'},ensure_ascii=False)+'\n')
print(json.dumps({'round':'R003','body_jobs':jobs,'frames':8,'method':'0.8'}))
