from pathlib import Path
import json,hashlib
from datetime import datetime,timezone
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
quotes=[('FB-033','色塊跟稿線也讓我能看到,第二版那個透視圖也是'),('FB-034','動作看起來是對了,為何第一與第八的劍的角度感覺好像是對外面歪那種感覺?通常持劍下垂不會拿那麼歪'),('FB-035','你是用甚麼方法讓3d色塊正確的呢?'),('FB-036','現在這樣看,3d色塊反而姿勢跟踩出去的腳沒有錯, 那以此為基準產圖,是否能確保正確?如果用來做跑步的姿勢,或是衝刺的姿勢,也能確保正確嗎')]
put(root/'feedback-followup-001.json',{'source':'owner messages in this active session','feedback':[{'id':i,'quote':q} for i,q in quotes],'affected_rest_pose':'R004V03/V04 family; exact browser-selected version not independently observed','motion_feedback':'Positive owner feedback on visible guide motion and stepping. Does not constitute final-art acceptance or all-view anatomical certification.','rest_correction':'Required: natural hanging blade, not lateral splay forNW visibility. ImplementedV05, owner review pending.','guarantee_answer':'Shared3D geometry can be tested deterministically. Pose naturalness and AI adherence are separate; current imagegen reference-image path does not expose hard skeleton/depth lock. Running/sprinting need separately validated support/flight,planting,COM/lean and joint-motion cycles before art redraw.','second_version_view':'Most recent2D FP02 xray retained and browser-tested; all prior versions remain selectable.'})
snap=root/'history';snap.mkdir(exist_ok=True)
(snap/'METHOD-v0.9-before-guarantee-clarification.md').write_bytes((project/'METHOD.md').read_bytes())
method=project/'METHOD.md';text=method.read_text(encoding='utf-8').replace('版本：0.9','版本：0.10',1)
text+='''

## 0.10：自然姿勢、幾何可驗證與產圖跟隨分開

使用者對共同3D動作與踏步給予正向回饋，並指出F01/F08劍向外歪。V03/V04為增加NW待機刀刃可見度而向角色右側張開，犧牲了自然低位持劍；這是姿勢設定偏差。V05恢復3D刀軸[0,0,−1]、降低並內收持劍腕點、調整待機／回收肘部pole；F02–F06的全部40張八方向攻擊圖及3D網格與V04逐檔相同。自然姿勢與真實遮擋優先，不能為露出完整刀刃強迫外張、縮短刀或換手。NW待機可能被身體／腿遮住，完整來源仍保留。

本輪3D色塊由程式建立簡化三角網格，固定骨長與劍長、手工每相位目標、兩段IK求肘膝，再由相機投影和Z-buffer渲染。Python／NumPy計算幾何和深度，Pillow保存圖與導引線；網頁WebGL展示同一網格，可旋轉與看網格線。表面方向與簡化光源產生明暗，不是AI模型猜出的3D，也不是完整材質、關節限制或人體動力學模擬。

三個不同問題分開驗證：①共同3D幾何／相機／遮擋是否一致；②該3D動作本身是否自然；③AI美術重繪是否忠實跟隨。前者的可重現數值不能保證後兩者。本次image_gen參考圖介面沒有暴露強制骨架／深度鎖定，AI仍可能改腳、手形、透視或遮擋；每格要以實際圖像獨立觀測和比對，失敗重做該部件。沒有實驗數據便不報遵循率或成功保證。

跑步、衝刺可沿用同一方法，但要先有各自正確3D動作：跑步檢查支撐／騰空、左右交替、反向擺臂、腳底滑動；衝刺另外檢查前傾、蹬地、重心轉移和起步／高速銜接。8格不是所有動作固定適用的採樣數；需按動作相位和循環長度決定。若需要逐格嚴格遵循已驗證的幾何，直接渲染綁定好的角色最可控；AI外觀重繪需要另外的遵循度驗證。本案尚未製作跑步／衝刺，也尚未執行R004導引→AI的受控重繪試驗。
'''
method.write_text(text,encoding='utf-8')
plan=project/'EXPERIMENT_PLAN.md';text=plan.read_text(encoding='utf-8').replace('版本：0.8','版本：0.9',1).replace('[METHOD.md](METHOD.md) 0.9','[METHOD.md](METHOD.md) 0.10',1)
text+='\n\nR004追加回饋：動作／踏步看起來正確；待機劍外歪須修正。V05只改F01/F07/F08自然垂劍，攻擊相位40張圖與網格未改。當前方法0.10補上幾何、自然度與AI遵循三個驗證層次；下一次應先取少量舉劍／主斬格做3D導引重繪比對，再擴方向，不直接承諾跑步／衝刺或任何AI全正確率。\n'
plan.write_text(text,encoding='utf-8')
entry=project/'00_START_HERE.md';text=entry.read_text(encoding='utf-8').replace('版本：0.6','版本：0.7',1).replace('最新為R004-G3D-V04','最新為R004-G3D-V05（依回饋修正自然垂劍）').replace('R004-G3D-V04&direction=NW&frame=2&inspection=lineart','R004-G3D-V05&direction=E&frame=0&inspection=lineart')
entry.write_text(text,encoding='utf-8')
old=root/'outcome.json';previous_sha=sha(old);(snap/'outcome-before-FB034.json').write_bytes(old.read_bytes());outcome=json.loads(old.read_text(encoding='utf-8'))
outcome.update({'record_revision':2,'supersedes_sha256':previous_sha,'supersedes_snapshot':'history/outcome-before-FB034.json','revision_reason':'Open round received further owner feedback before checkpoint; source artifacts immutable, previous summary bytes retained.','latest':'R004-G3D-V05','variants_retained':5,'all_variant_guide_sets':320,'method_used_for_generation':'0.9 plus V05 separately frozen rest-pose correction','current_method_after_discussion':'0.10 PROPOSED','owner_motion_feedback':'POSITIVE_ON_GUIDE_MOTION_AND_STEP','owner_acceptance':'PENDING_FINAL_ART; V05 rest correction pending review','owner_followup':'feedback-followup-001.json','rest_change_validation':'checks/V05-isolated-rest-change.json','browser_report':'checks/browser-A04.json','browser_result':json.loads((root/'checks/browser-A04.json').read_text(encoding='utf-8')),'full_stage_browser_report':'checks/browser-A03.json','local_url':'http://127.0.0.1:8765/viewer/#version=R004-G3D-V05&direction=E&frame=0&inspection=lineart','AI_redraw_adherence':'NOT_RUN; no hard skeleton/depth conditioning interface exposed','running_sprinting':'NOT_CREATED_OR_VALIDATED'})
old.write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
events=project/'evolution.jsonl';assert 'EV-020' not in events.read_text(encoding='utf-8')
with events.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'EV-020','type':'OWNER_NATURAL_REST_CORRECTION_AND_GUARANTEE_BOUNDARY','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'round_id':'R004','feedback':'evidence/experiments/R004/feedback-followup-001.json','source_method':'0.9','current_method':'0.10 PROPOSED','owner_motion_feedback':'Looks correct;step looks correct','cause':'Optimizing blade visibility led to unnatural lateral resting angle.','change':'V05 restores vertical hanging blade and relaxed arm; genuineNW occlusion accepted.','controlled_evidence':'All40 attacking-view PNGs and five attacking meshes byte-identical toV04; only rest/recovery altered.','guarantee_boundary':'3D geometry consistency does not guarantee human-motion naturalness or AI redraw adherence. Running/sprinting not implemented.','owner_acceptance':'PENDING_FINAL_ART','origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'},ensure_ascii=False)+'\n')
print('Owner feedback retained; V05 current; method0.10 clarifies guarantee limits.')
