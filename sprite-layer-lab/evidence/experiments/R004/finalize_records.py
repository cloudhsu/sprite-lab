from pathlib import Path
import json,hashlib,math,shutil
from datetime import datetime,timezone
import numpy as np
root=Path(__file__).resolve().parent;project=root.parents[2];r3=root.parent/'R003'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat();latest=root/'variants/V04'
qa=json.loads((root/'checks/browser-A03.json').read_text(encoding='utf-8'));assert qa['status']=='PASS'
legacy=json.loads((latest/'projection/legacy-oblique.json').read_text(encoding='utf-8'))
corrected=json.loads((latest/'projection/true-orthographic.json').read_text(encoding='utf-8'))
rig=json.loads((latest/'model/rig-v4.json').read_text(encoding='utf-8'))
errors=[]
for view,frames in corrected['views'].items():
    for i,fr in enumerate(frames):
        old=legacy['views'][view]['frames'][i]['joints']
        for key,p in fr['joints'].items():
            x,y,d=old[key];h=rig['frames'][i]['joints'][key][2];converted=[x,y*math.cos(math.radians(30)),d*math.cos(math.radians(30))+h*math.sin(math.radians(30))]
            errors.append(float(np.max(np.abs(np.asarray(converted)-p))))
assert max(errors)<.001
put(root/'checks/legacy-orthographic-equivalence.json',{'status':'PASS_NUMERICAL_EQUIVALENCE','max_error_scene_units':max(errors),'allowed_error':.001,'reason_for_tolerance':'Legacy projector rounds output coordinates to3 decimals. New mesh renderer evaluates the analytically equivalent true orthographic formula directly at full precision.','points_compared':len(errors),'scope':'Guide projection math only, not generated-image landmarks.'})
attempts=[]
for folder in sorted((r3/'attempts').iterdir()):
    response=(folder/'response.txt').read_text(encoding='utf-8');parsed=json.loads(response[response.index('{'):response.rindex('}')+1]);raw=folder/'raw.png';source=Path(parsed['raw_source']);assert source.is_file() and sha(source)==sha(raw)
    attempts.append({'id':folder.name,'raw_sha256':sha(raw),'exact_call_source_sha256_matches':True,'call_source':str(source),'execution':json.loads((folder/'execution.json').read_text(encoding='utf-8'))})
assert len(attempts)==4
put(r3/'outcome.json',{'round_id':'R003','timestamp_utc':now,'status':'GENERATED_2D_EXPLORATION_NOT_ASSEMBLED','owner_acceptance':'PENDING','actual_image_calls':4,'raw_images':4,'attempts':attempts,'result':'Raised-shoulder,stepping,lunging,recovery body sources returned and are visible in same viewer. No complete eight-frame final composition produced for this2D exploration.','method_change':'Owner clarified common3D pose viewed from different angles while calls were running. These2D manual-guide images are retained without attributing them to R0043D control.','models':'Same Luna session/requested agent gpt-6-luna; actual image_gen__imagegen backing image model not exposed.','cost':None,'next':'Use selected3D action guide for later AI layered art tests.','source_mapping_verified':True})
(r3/'00_README.md').write_text('''# R003 全身姿態2D探索

輪次ID：R003｜版本：2｜狀態：GENERATED_EXPLORATION／SUPERSEDED_METHOD｜2026-11-18
維護：主代理｜產圖：沿用Luna｜接受：使用者PENDING

依使用者指出前版沒有抬手與全身揮砍，產出RAISE、STEP、LUNGE、RECOVER四張身體原圖，實際提示詞、2D導引、輸入、呼叫、raw及來源雜湊皆保留；四圖已在統一網頁的R003版本可看。完整8格合成沒有執行，不補假圖。

工作期間使用者進一步明確要求：同一3D物件／動作從不同視角對應2D。方法轉入R004共同3D動作；本批只算手工2D導引探索，不追認為3D控制成功。白髮服裝風格可作後續參考，姿勢和相機仍須依新的3D基準重新比對。

四次呼叫均返回圖片，已將各raw與工具明確來源路徑逐檔比對相同sha256。實際底層影像模型／費用未提供，保持未知。詳見outcome.json；C001保存本次截點，後續以新資料追加。
''',encoding='utf-8')
entry=project/'00_START_HERE.md';text=entry.read_text(encoding='utf-8').replace('版本：0.5','版本：0.6',1)
start=text.index('目前 **R002');end=text.index('\n\n本機入口',start)
text=text[:start]+'''目前 **R004已建立同一3D人體／劍的八格動作、八方向導引**，同頁可旋轉模型，並切換線稿、色塊陰影、半透明身體、完整手劍、深度、ID與實際圖層。最新為R004-G3D-V04。這批是幾何與動作底稿，尚非完成的白髮劍士美術；手指解剖與正式尺寸自然度仍待產圖驗收。R003四張2D身體探索保留，R002動作被使用者否定，R001手形／短臂／深度失敗也完整保留。''' + text[end:]
text=text.replace('#version=R002-FP02&direction=NW&frame=3','#version=R004-G3D-V04&direction=NW&frame=2&inspection=lineart')
text=text.replace('已完成兩輪探索','已執行R001至R004的探索')
text=text.replace('| 本輪產圖實驗資料夾 | [R002](evidence/experiments/R002/00_README.md) | 手形、完整尺度校準與方向深度修正；[前輪 R001](evidence/experiments/R001/00_README.md) 保留 |','| 本輪與前輪 | [R004](evidence/experiments/R004/00_README.md)／[R003](evidence/experiments/R003/00_README.md)／[R002](evidence/experiments/R002/00_README.md) | 共同3D動作／2D身體探索／分層失敗對照；R001亦保留 |\n| 八方向共用逐格主題 | [action-timeline.json](action-timeline.json) | 同一3D相位，方向各自投影／切層；不是八套獨立猜測 |')
entry.write_text(text,encoding='utf-8')
plan=project/'EXPERIMENT_PLAN.md';text=plan.read_text(encoding='utf-8').replace('版本：0.7','版本：0.8',1).replace('[METHOD.md](METHOD.md) 0.7','[METHOD.md](METHOD.md) 0.9',1)
text+='''

## R003／R004：動作主題與共同3D基準

使用者否定R002的揮砍：手臂沒有真正舉過頭，身體沒有連動。R003實際產四張全身姿態探索，保留2D導引及全部原圖，不作3D控制成果。使用者進一步要求同一3D物件經不同視角對應2D、八方向用同樣逐格主題；R004以action-timeline.json為共同相位，建立實體3D代理、真實正交相機及逐像素深度。

R004 V01至V04均保留。V02調整主斬握點及低守，V03解決NW低守方向過度縮短／遮擋，V04補頸部體積；各版本都含八方向八格。最新幾何檢查與網頁驗證已完成，不代表全部美術或人體動力學通過。看過線稿／色塊與動態後，後續才把選定基準送給Luna生成各方向、各相位所需完整部件。沒有執行的3D導引AI重繪保持NOT_RUN，不因本輪有幾何PNG便報AI成功率。

後續生成提示詞應分別標角色風格、相機／全身姿勢、完整未遮擋部件、手部解剖參考與遮擋導引的角色；避免把代理手塊、導引配色或預期坐標當作實際美術證據。身體角度與前踏先符合共同相位，再驗每一格的完整部件尺度／右手／握持，最後按該方向的深度合成。
'''
plan.write_text(text,encoding='utf-8')
geometry=json.loads((latest/'checks/geometry-validation.json').read_text(encoding='utf-8'))
for key in ['constant3d_bone_lengths','F03_elbow_above_shoulder','F03_grip_above_head','F05_F06_left_foot_same','F08_F01_same_3d_pose','all_view_loop_images_identical']:assert geometry[key]
events=project/'evolution.jsonl';assert 'EV-019' not in events.read_text(encoding='utf-8')
with events.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'EV-019','type':'SHARED3D_GUIDE_IMPLEMENTED_AND_REFINED','recorded_at_utc':now,'round_id':'R004','variants':['V01','V02','V03','V04'],'changes':['Single3D8phase action rendered from8 yaw angles','True orthographic camera and triangle Z-buffer with source/visible/depth/ID records','NW low-guard visibility and main-cut grip/head separation improved via shared3D changes','Neck volume completed without changing joint poses','Same-page WebGL3D orbit,wireframe,seven inspection modes and second-version xray retained'],'validation':'Latest64 frames: constant3D bone lengths,projected contraction,no edge touch,pixel-exact retained-layer recomposition,eight identical first/last view pairs. Standard depth/projection unittest2 cases passed. Browser448 guide images and WebGL tested.','limits':['Proxy fingers not modeled','E low-guard blade still close to shin','No AI art generated with3D guides yet','No whole-body collision/dynamics certification'],'owner_acceptance':'PENDING','origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED'},ensure_ascii=False)+'\n')
put(root/'outcome.json',{'round_id':'R004','timestamp_utc':now,'production_state':'GENERATED_GEOMETRY_GUIDES','latest':'R004-G3D-V04','variants_retained':4,'latest_view_count':8,'latest_frames_per_view':8,'latest_guide_sets':64,'all_variant_guide_sets':256,'artifact_kind':'SIMPLIFIED_3D_POSE_GUIDE_NOT_FINAL_GAME_ART','method_version':'0.9 PROPOSED','owner_acceptance':'PENDING','actual_AI_image_calls_in_R004':0,'R003_AI_body_calls_retained_separately':4,'guide_outputs':['color/shading','lineart','complete unoccluded right arm+sword','complete body','xray','depth16','semantic partID16/preview','per-pixel floating depth/IDs NPZ','actual composition layers/alpha masks','OBJ/mesh JSON/rig','per-viewGIF/contact'],'geometry_validation':'variants/V04/checks/geometry-validation.json','depth_unit_tests':{'framework':'Python unittest','tests':2,'status':'PASS','scope':'Crossed surfaces and submission order invariance; orthonormal projection and NW/SE heading','evidence_source':'Root exec output during prepare_contract.py invocation; test file and renderer hashes frozen in checkpoint.'},'browser_report':'checks/browser-A03.json','browser_result':qa,'past_browser_failure':'checks/browser-A02-failure.json','review':'reviews/ASTRA-review.md','remaining_limits':['Hand proxy has no fingers/thumb, not anatomical grip certification','E view resting blade close to shin; actual art/size legibility pending','No full-body collision solver or dynamics/COM physical simulation','NoAI redraw conditioned on these3D guides yet'],'camera_variant_note':'Each variant shares one pitch/scale/root across64 images. Auto-fit framing may differ betweenvariants; V02-V04 have the same actual scale/origin, V01 differs. Pose world units never stretched for view.','image_model':None,'image_model_note':'NoAI generation inR004. R003/R002 actual tool did not expose backing image model.','formal_skill_changes':False,'formal_skill_exchange_export':'NOT_EXPORTED','local_url':'http://127.0.0.1:8765/viewer/#version=R004-G3D-V04&direction=NW&frame=2&inspection=lineart'})
print(json.dumps({'R003_raw_sources_verified':4,'R004_latest_guide_sets':64,'browser':'PASS','projection_max_numeric_error':max(errors)}))
