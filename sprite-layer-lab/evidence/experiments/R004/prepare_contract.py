from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
put(root/'feedback.json',{'source':'owner messages while R003 2D body jobs were running','quotes':[{'id':'FB-030','quote':'定義清楚這個動作後, 8個方向會用同樣的逐格主題,來產生每個方向各自需要的圖層'},{'id':'FB-031','quote':'你們對透視的理解夠嗎?'},{'id':'FB-032','quote':'3d物件,從不同視角去繪製出相對應2d'}],'interpretation':'A single3D character/action per phase viewed from eight angles. Use3D projection/occlusion to guide direction-specific2D assets, with shared phase semantics and anatomical identity. R0022D rotations and R0032D manual guides are not that foundation.'})
snap=root/'contracts/source-snapshots';snap.mkdir(parents=True,exist_ok=False)
(snap/'METHOD-before-R004.md').write_bytes((project/'METHOD.md').read_bytes())
phases=[
{'id':'F01','phase':'平常持劍','duration_ms':90,'focal':'握點在身側，低於肩；穩定站姿。'},
{'id':'F02','phase':'抬肘／蓄力','duration_ms':90,'focal':'拳由腰側升至頭側，肩背與髖預備，前腳卸重。'},
{'id':'F03','phase':'舉劍過頭','duration_ms':140,'focal':'右肘高於右肩，手／護手在3D中越過頭頂；軀幹蓄勢。'},
{'id':'F04','phase':'前踏／啟斬','duration_ms':65,'focal':'解剖學左前腳向角色前方跨出，手劍從高處向前行。'},
{'id':'F05','phase':'主斬／弓步承重','duration_ms':65,'focal':'前膝彎、後腿支撐，髖前移、肩腰扭轉；劍刃在角色面朝方向揮出。'},
{'id':'F06','phase':'隨揮／壓低收勢','duration_ms':95,'focal':'保留前腳落點，手與刃向前下方繼續；空手平衡。'},
{'id':'F07','phase':'回重心／收劍','duration_ms':110,'focal':'髖回支撐區，前腳回收、前膝漸伸，持劍手回身側。'},
{'id':'F08','phase':'回到原站姿','duration_ms':90,'focal':'共用F01完整3D姿勢，首尾銜接無幾何跳位。'}]
timeline={'id':'ACTION-OVERHEAD-SLASH-v1','status':'WORKING_POSE_DESIGN_NOT_OWNER_ART_ACCEPTANCE','purpose':'Shared phase authority for all eight directions; each phase is one whole-body3D pose, decomposition depends on view/occlusion.','axis_convention':{'f':'local forward','r':'anatomical right','h':'up'},'anatomical_weapon_hand':'RIGHT','leading_foot':'LEFT (trial choreography, not user-mandated universal leg rule)','frame_count':8,'frames':phases,'directions':['N','NE','E','SE','S','SW','W','NW'],'direction_specific':['foreshortened joint projections','visible faces/silhouette','occlusion and layer split/order','source views for hand and body'],'fixed_across_directions':['same3D pose at same frame','same3D limb and blade lengths','same right-hand weapon attachment','same timing','same camera pitch/scale/root convention'],'projection':{'type':'ORTHOGRAPHIC','pitch_degrees_above_horizontal':30,'note':'Orthographic projection still has axis foreshortening and depth occlusion. No distance-based perspective magnification is claimed.'},'limits':['Simplified geometry is a pose/depth guide, not finished sprite art.','Hand proxy has no anatomical finger rig; cannot certify thumb/palm from proxy alone.','Kinematic plausibility and animation readability still require visual review.','AI redraws require independent observed-image checks; guide coordinates are not automatically actual art landmarks.']}
put(project/'action-timeline.json',timeline)
method=project/'METHOD.md';text=method.read_text(encoding='utf-8').replace('版本：0.8','版本：0.9',1)
text+='''

## R004 共用3D動作與八視角導引（0.9）

八方向共用 action-timeline.json 的同一八格主題，以及每格同一個3D姿勢。右手、骨段、劍長與前腳身分在世界座標保持一致，只改相機方位，不為各方向各猜一套2D姿勢。先用簡化3D實體、兩段肢體IK與固定尺寸武器建立動作，再以固定30度俯角的正交相機渲染；正交仍有投影縮短與遮擋，不聲稱是近大遠小的透視相機。

既有 guide3d_project 的 y=-h+tilt*d 是仿射導引。R004 設 tilt=tan(alpha)，再將 y乘cos(alpha)，並用 cameraDepth=d*cos(alpha)+h*sin(alpha)，得到真正傾斜正交相機的螢幕Y與深度。保留原輸出與換算結果。既有 guide3d_render 用部件平均深度排序，無法當逐像素遮擋真值；本案另用三角形內插深度的Z-buffer渲染簡化實體，保存完整分件、深度、最近部件ID及可見遮罩。

3D導引是生成輸入，不等於生成後的人體觀測或最後美術驗收。手部目前是握持位置代理形體，不含正確手指／拇指的證明；仍需A04等可辨的解剖參考。R003已送出的2D姿勢探索另存，不追認為3D共同姿勢控制的產物。
'''
method.write_text(text,encoding='utf-8')
for name in ['METHOD.md','action-timeline.json','direction-layers.json','GOVERNANCE.md','ART_BRIEF.md']:(snap/name).write_bytes((project/name).read_bytes())
put(root/'contracts/guide3d-v1.json',{'id':'R004-GUIDE3D-v1','timestamp_utc':datetime.now(timezone.utc).isoformat(),'method_version':'0.9','method_sha256':sha(method),'timeline_path':'../../../action-timeline.json','timeline_sha256':sha(project/'action-timeline.json'),'deliverables':'One eight-frame3D action; eight camera directions,64 color/line/depth/part-source guide sets and retained meshes/rig. Not final AI sprites.','source_tools':['game-2d-art-pipeline guide3d_project.py','project-local triangle depth renderer'],'acceptance_checks':['3D bone lengths fixed across8 phases','F03 elbow above shoulder and grip/guard above head','F05/F06 same landed front foot','All64 projected segment lengths <=3D lengths*pixelScale','Crossed surface occlusion reverses correctly across intersection and is submission-order invariant','Actual layer masks reconstruct final RGBA','F08/F01 geometry and all per-view images identical','One pose per frame reused across all views'],'owner_acceptance':'PENDING'})
put(root/'00_README.md','# R004 同一3D動作的八方向導引\n\n輪次ID：R004｜版本：1｜狀態：IN_PROGRESS｜2026-11-18\n維護：主代理｜審查：沿用 Astra｜接受：使用者 PENDING\n\n以共同三維人體與劍完成八格，再用八個相機方位產2D線稿／色塊／深度／部件遮罩。這是3D姿勢導引，不是完成的白髮劍士美術。R003的2D探索保留，不當作3D控制成功。')
events=project/'evolution.jsonl';assert 'EV-018' not in events.read_text(encoding='utf-8')
with events.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'EV-018','type':'SHARED3D_ACTION_AND_EIGHT_CAMERA_FOUNDATION','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'feedback':'evidence/experiments/R004/feedback.json','before_method':'0.8','after_method':'0.9 PROPOSED','shared_phase_authority':'action-timeline.json','change':'Single3D action, true pitched orthographic projection, per-pixel depth and anatomical part IDs. Distinguish preliminary2D generations from3D-controlled output.','status':'IMPLEMENTATION_IN_PROGRESS','origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'},ensure_ascii=False)+'\n')
print('R004 shared3D action contract frozen; artwork acceptance pending.')
