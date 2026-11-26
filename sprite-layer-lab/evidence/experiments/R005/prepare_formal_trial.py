"""Freeze two-keyframe formal2D layered trial and its step-by-step evidence plan."""
from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
from PIL import Image
root=Path(__file__).resolve().parent;project=root.parents[2];g3d=root.parent/'R004/variants/V05'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=lambda:datetime.now(timezone.utc).isoformat()
steps=[
{'id':'S01','title':'凍結試驗契約','input':'使用者需求、METHOD0.11、R004V05、ART_BRIEF','operation':'選NW F03/F05；凍結風格、相機、輸出尺寸、四次呼叫與門檻','output':'contracts/formal-trial-v1.json、來源快照','status':'COMPLETE','evaluation':'可追溯的基準；不等於美術通過'},
{'id':'S02','title':'準備3D導引與預期控制點','input':'同一3D動作的完整BODY/R_ARM、全圖線稿和相機','operation':'按固定512→1254整張映射製作導引，不逐部件自動fit','output':'inputs、guides、guide-map.json','status':'COMPLETE','evaluation':'幾何與視角已知；手代理無完整手指／腕掌骨'},
{'id':'S03','title':'Luna產正式2D來源','input':'每工作固定prompt、有序參考與hash','operation':'沿用既有Luna session，逐次一張raw；不自動後製','output':'四個attempt的prompt/request/events/raw/response','status':'NOT_STARTED','evaluation':'檢查有無返回、來源映射及引導遵循，不把工具exit0算美術成功'},
{'id':'S04','title':'從實際圖片獨立觀測','input':'未改raw、caseID、hash、尺寸和點定義','operation':'Astra標實際可見點/鏈/握持，遮住或不確定留unknown；不供expected座標','output':'observations原始回覆與derived JSON','status':'NOT_STARTED','evaluation':'Astra曾見3D姿勢概念，expected_pose_seen如實true，不冒充盲測'},
{'id':'S05','title':'比較姿勢、投影長度與解剖','input':'相同image綁定的expected/observed','operation':'用既有guide3d_pose_compare及源圖檢查，保留FAIL/REVIEW及overlay','output':'checks與reviews','status':'NOT_STARTED','evaluation':'比較投影控制鏈，手指/虎口另看；不把代理手錨點當精確腕關節'},
{'id':'S06','title':'整層對齊與深度合成','input':'原BODY/完整ARM、觀測錨點及方向深度','operation':'只做可記錄的整層平移；不縮短刀/換手/逐關節fit；NW先手劍後BODY','output':'所有實際圖層/alpha/recipe/unoccluded/composite','status':'NOT_STARTED','evaluation':'對齊前後分別記錄；不掩蓋源圖不合格。失敗來源只可做標明診斷合成'},
{'id':'S07','title':'逐格視覺與機械檢查','input':'兩格來源/最終/色塊/線稿/比較overlay','operation':'查持劍、腳、握持、遮擋與邊界；同一網頁展示全部中間產物','output':'review與QC日誌、viewer版本','status':'NOT_STARTED','evaluation':'兩格非相鄰，不以播放兩圖宣稱完整8格連續性'},
{'id':'S08','title':'分步結論與後續決策','input':'各步實際結果、耗時、失敗與使用者回饋','operation':'標改善/不足/未測與證據強度，保存全部檔案與checksum','output':'WORKFLOW.md、step-assessment.json、outcome、checkpoint','status':'NOT_STARTED','evaluation':'沒有同預算對照不報因果效益/一般成功率；正式Skill尚未修改'}]
feedback=[('FB-037','問題是直接喧染怎麼做?我還是要2d圖'),('FB-038','那2d圖出來,產生骨架pose,然後透視比較原3d色塊的骨架?圖層比較看骨架長度?'),('FB-039','試試正式產人物圖吧,並將工作流程詳細記錄清楚'),('FB-040','每個實驗做的工作流程都請詳記'),('FB-041','第一步做甚麼,第二步做甚麼'),('FB-042','然後評估哪一個步驟有了改善,哪一步步奏是不足的')]
put(root/'feedback.json',{'source':'owner messages in ongoing session','feedback':[{'id':a,'quote':b} for a,b in feedback],'scope':'Formal2D character trial with fully recorded steps and per-step assessment; output remains2D. Initial representativeNW F03/F05 sample, no full8frame or64art delivery claim.'})
snap=root/'contracts/source-snapshots';snap.mkdir(parents=True,exist_ok=False)
(snap/'METHOD-before-R005.md').write_bytes((project/'METHOD.md').read_bytes())
method=project/'METHOD.md';text=method.read_text(encoding='utf-8').replace('版本：0.10','版本：0.11',1)
text+='''

## 0.11 正式人物圖：分步觀測、比較及改善評估

每次實驗在開始前凍結有序步驟：契約→3D導引→原始產圖→實際圖像觀測→投影/解剖比較→整層對齊與深度合成→視覺/QC→分步評估封存。各步保留輸入、操作、輸出、執行狀態、失敗及後續，不只留提示詞與最後好圖。改善要連到實際證據，沒有匹配對照不報因果或一般正確率。

第一輪正式人物樣本R005選NW F03過頭及F05主斬，身體與完整持劍右臂/劍各一張來源。使用共同1254畫布的3D導引；實際原圖保持不變，先觀測再比較。既有guide3d_pose_compare不自動辨骨，expected和observed綁同一圖片SHA/尺寸。Astra沿用既有角色，雖不給預期座標，它已看過3D姿勢概念，因此如實標expected_pose_seen=true，工具REVIEW不改成PASS。

簡化人偶的Rwrist同時是手塊/握點中心，沒有分開的腕掌指骨。R005將此比較點明確命名Rhand（握柄手中心），肩肘手鏈長是導引控制鏈投影，不當作精確人體前臂骨長。另獨立觀測真正腕口、拇指、虎口與柄的合理關係。被遮住或無法辨認的關節保持unknown；合成前先驗完整部件，成圖只驗可見部分和遮擋。

允許一次整層平移登錄來源錨點，但保留對齊前誤差，不逐關節挪點或動態縮放來達標。AI畫錯尺度、換手或握持不通過時，回到該來源重做；失敗來源若需合成供診斷，標明DIAGNOSTIC_ONLY。兩個非相鄰關鍵格不證明完整8格動作連續性。
'''
method.write_text(text,encoding='utf-8')
for name in ['METHOD.md','ART_BRIEF.md','action-timeline.json','direction-layers.json','GOVERNANCE.md','actors.json']:(snap/name).write_bytes((project/name).read_bytes())
camera=json.loads((g3d/'projection/camera.json').read_text(encoding='utf-8'));projection=json.loads((g3d/'projection/true-orthographic.json').read_text(encoding='utf-8'))['views']['NW']
size=1254;factor=size/512;guide_map={};jobs=[]
for key,index,body_pose in [('F03',2,'RAISE'),('F05',4,'LUNGE')]:
    folder=root/'guides'/key;folder.mkdir(parents=True,exist_ok=False)
    files={}
    for name in ['color-shading','lineart','complete-body','complete-right-arm-sword','xray-complete']:
        src=g3d/f'renders/NW/{key}/{name}.png';dst=folder/(name+'.png');Image.open(src).resize((size,size),Image.Resampling.NEAREST).save(dst);files[name]={'path':str(dst),'sha256':sha(dst),'source_path':str(src),'source_sha256':sha(src)}
    # No fitting to the later AI outputs; only known whole-canvas scale.
    points={name:[(p[0]*camera['scale_px_per_unit']+camera['origin'][0])*factor,(p[1]*camera['scale_px_per_unit']+camera['origin'][1])*factor] for name,p in projection[index]['joints'].items()}
    for side in ['L','R']:
        world=json.loads((g3d/'model/rig-v5.json').read_text(encoding='utf-8'))['frames'][index]['joints'][side+'ankle']
        f,r,h=world;f+=.025;h-=.11;yaw=math_yaw=135*3.141592653589793/180
        import math
        dep=r*math.cos(yaw)-f*math.sin(yaw);xp=f*math.cos(yaw)+r*math.sin(yaw);yp=-h*math.cos(math.pi/6)+dep*.5
        points[side+'plant']=[(xp*camera['scale_px_per_unit']+camera['origin'][0])*factor,(yp*camera['scale_px_per_unit']+camera['origin'][1])*factor]
    guide_map[key]={'images':files,'points':points,'scale_from512':factor,'camera_sha256':sha(g3d/'projection/camera.json'),'point_semantics':'Rwrist model node is compared asRhand/grip center, not exact anatomical carpal joint. Plant is center of bottom boot contact approximation.'}
    identity=project/f'evidence/experiments/R003/attempts/R003-NW-{body_pose}-BODY-A01/raw.png'
    hand=project/'evidence/experiments/R002/attempts/R002-RIGHT-CONTEXT-CALIB-A04/raw.png'
    for part in ['BODY','RIGHT-ARM']:
        name=f'R005-NW-{key}-{part}-A01';job=root/'attempts'/name;job.mkdir(parents=True,exist_ok=False);jobs.append(name)
        specific=files['complete-body' if part=='BODY' else 'complete-right-arm-sword']
        references=[{'role':'character clothing,hair,palette,finish ONLY; NOT canvas layout or pose','path':str(identity),'sha256':sha(identity)},{'role':'same phase/camera full3D context ONLY; no proxy styling','path':files['color-shading']['path'],'sha256':files['color-shading']['sha256']},{'role':'exact requested complete part pose,canvas placement,projected scale','path':specific['path'],'sha256':specific['sha256']},{'role':'same phase clean line/silhouette reference, not artist finish','path':files['lineart']['path'],'sha256':files['lineart']['sha256']}]
        if part=='RIGHT-ARM':references.append({'role':'RIGHT-hand anatomy only,not front-camera pose or sword length','path':str(hand),'sha256':sha(hand)})
        role_text='\n'.join(f"REFERENCE {i+1} [{r['role']}]: {r['path']}" for i,r in enumerate(references))
        contents=('Head with short silver-white hair,neck,navy coat,gray shoulder armor,brown belt,BOTH full legs and boots,COMPLETE near LEFT arm with empty hand. Preserve the far RIGHT shoulder armor but OMIT the far anatomical RIGHT sleeve below that shoulder, its entire arm/hand and sword; those are a separate layer. Keep torso silhouette underneath clean. Do not omit either leg or the empty left arm.' if part=='BODY' else 'ONLY the complete anatomical RIGHT upper sleeve from shoulder,elbow,armored forearm,RIGHT hand gripping a single sword,guard,hilt and FULL blade. No body,head,legs or left hand. Retain all lengths that will later be behind the body. Right shoulder armor is on BODY, so no duplicate shoulder plate here. Render continuous natural cloth/elbow anatomy, not separate cut cylinders.')
        coordinates={k:guide_map[key]['points'][k] for k in (['head','Rshoulder','Lshoulder','Lelbow','Lwrist','Lplant','Rplant'] if part=='BODY' else ['Rshoulder','Relbow','Rwrist','guard','tip'])}
        prompt=f'''Create ONE final-style2D character source layer for a layered game sprite experiment, NW {key}, part {part}.

{role_text}
Inspect all actual reference images before generating. These roles are distinct: first image supplies the WHITE-HAIRED swordsman identity and cel-art finish; the3D images supply the new camera,whole-body pose and relative projected anatomy. Render refined2D artwork, never the block mannequin itself.

ART IDENTITY: the same silver-white layered hair,navy fitted short coat,cool-gray simple shoulder/forearm armor,brown belt,dark trousers and boots. Crisp dark outlines,complete flat fills,two-step cel shading. Match one consistent cartoon game-sprite style,not painterly. Anatomical RIGHT hand is the weapon hand,LEFT is empty. The guide's blue/orange part codes are diagnostics,not costume colors.

POSE: {'real overhead windup: raised right elbow and gripping hand ABOVE the hair crown,weight on support leg,torso twisted in preparation' if key=='F03' else 'forward overhead slash toward NW: front anatomical LEFT foot planted forward,front knee bent,rear RIGHT leg supports/extends,torso leans and turns into the cut; hand and blade in front-facing NW space'}.
Camera is fixed30deg above horizontal,orthographic,NW back/oblique view. Respect the guide: do not redraw the old identity-reference stance. Keep the same boot side,foot positions,shoulder line,hip turn and complete weapon projection. One correct right hand: thumb root,web,index and four curled fingers must belong to an unmirrored RIGHT hand. Reference5 (when present) is anatomy only; rotate naturally for this camera,do not copy its front-facing body.

LAYER CONTENT: {contents}

CANVAS/GEOMETRY: one truly transparent1254x1254 image. The supplied part guide has ALREADY been mapped to this same1254 canvas. Preserve its relative locations and projected part lengths with transparent unused space. The character is deliberately smaller than the identity-only reference to allow the whole sword path; do NOT auto-center,enlarge to fill canvas or crop to content. Approximate design anchors (not text to draw): {json.dumps(coordinates)}. The proxy hand point is a grip-center guide; create a plausible real wrist/palm/finger connection around it. Complete blade length comes from this view's guide,not the visible fragment after occlusion. Do not shift hand to left-hand side or shorten arm/sword for occlusion.

FINAL DEPTH: for this NW study complete right arm/weapon will be placed first,then BODY/near LEFT arm. This source still includes its complete required parts. No slash effect,glow,shadow,floor,background,text,guide line,joint dot,proxy cube or second character. One raw source only.'''
        put(job/'prompt.txt',prompt);put(job/'inputs.json',{'round_id':'R005','method_version':'0.11','method_sha256':sha(method),'frame':key,'part':part,'ordered_references':references,'target_canvas':[size,size],'guidance_policy':'Reference images+prompt only; no hard pose/depth control exposed.','expected_points_role':'design only,not observed image landmarks.'})
put(root/'contracts/guide-map.json',guide_map)
put(root/'contracts/formal-trial-v1.json',{'id':'R005-FORMAL-v1','created_at_utc':now(),'method_version':'0.11','method_sha256':sha(method),'direction':'NW','frames':['F03','F05'],'generation_jobs':jobs,'initial_calls':4,'targeted_retry_limit':2,'expected_observation_policy':'Astra source-only landmark pass with no expected coordinates; prior guide concepts seen,expected_pose_seen=true honestly.','position_threshold_px':36,'angle_threshold_deg':18,'min_confidence':.6,'threshold_status':'Provisional exploratory thresholds fixed before outputs,not universal acceptance. Pose observations and proxy definitions have uncertainty. Do not tune after seeing errors to forcePASS.','guide_control_links':'Shoulder-elbow-hand-center,not exact wrist/palm bones. Compare projected distances,never3D length directly.','alignment_policy':'Raw comparison first. Then at most whole-layer translation using observed anchors. No per-joint fit,mirror or per-frame scaling. Registration failure/size drift are findings.','anatomy_gate':'Separate thumb/web/finger and grip inspection; model node labels do not prove anatomy.','source_gate':'Invalid sources do not become approved after hiding. Diagnostic composites explicitly labeled if source failed.','scope_limits':['Two nonadjacent keyframes,not complete8frame continuity','SingleNW direction,not all8direction art','No causal superiority claim overR003/no-guide because budgets and poses are not matched'],'steps':steps,'owner_acceptance':'PENDING'})
put(root/'workflow.json',{'id':'R005-WORKFLOW-v1','steps':steps,'actual_events':'workflow-events.jsonl','assessments':'step-assessment.json (created after execution)'})
with (root/'workflow-events.jsonl').open('x',encoding='utf-8',newline='\n') as f:
    for sid in ['S01','S02']:f.write(json.dumps({'timestamp_utc':now(),'step':sid,'status':'COMPLETE','artifacts':'contracts/source-snapshots and guides/inputs'},ensure_ascii=False)+'\n')
put(root/'00_README.md','# R005 正式2D人物分層試產\n\n輪次ID：R005｜版本：1｜狀態：IN_PROGRESS｜2026-11-18\n維護：主代理｜產圖：沿用Luna｜觀測/審查：沿用Astra｜接受：使用者PENDING\n\n先試NW F03過頭、F05弓步主斬兩個非相鄰關鍵格。每格BODY與完整RIGHT-ARM來源各一張。先觀測原圖，再比較3D投影，再登錄整層平移及NW合成。全部S01至S08步驟、輸入/操作/輸出/評估標準見workflow.json；實際事件逐筆追加workflow-events.jsonl。未執行不寫成已改善。')
put(root/'contracts/job-queue.json',{'jobs':jobs})
with (project/'evolution.jsonl').open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'EV-021','type':'FORMAL2D_LAYER_TRIAL_WITH_STEPWISE_EVALUATION','recorded_at_utc':now(),'round_id':'R005','method':'0.11 PROPOSED','feedback':'evidence/experiments/R005/feedback.json','steps':'S01-S08','scope':'NW F03/F05 BODY and completeRIGHT-ARM;four initial calls','outcome':'PENDING'},ensure_ascii=False)+'\n')
print(json.dumps({'round':'R005','jobs':jobs,'steps':8,'canvas':size}))
