"""Record bounded findings and update working documents without rewriting history."""
from pathlib import Path
import json,hashlib,sys,platform,importlib.metadata
from datetime import datetime,timezone
from PIL import Image,ImageDraw
import numpy as np
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
baseline=root/'working-baselines';baseline.mkdir(exist_ok=False)
for name in ['METHOD.md','EXPERIMENT_PLAN.md','00_START_HERE.md']:
    (baseline/name).write_bytes((project/name).read_bytes())
(baseline/'R002-README-before-review.md').write_bytes((root/'00_README.md').read_bytes())
method=project/'METHOD.md';text=method.read_text(encoding='utf-8');assert '版本：0.6' in text
text=text.replace('版本：0.6','版本：0.7',1)
text += '''

## R002 實測後的方法候選（0.7）

本節整理已發生的試驗與下一步，並不回寫產圖時的 0.6 契約。校準 A02 的掌面拇指側寫反是提示詞作者錯誤；A04 才作為右手解剖參考。掌面朝向觀者、腕在下、指軸朝上且不鏡像時，右拇指根在畫面右側。手背或其他腕角不得套用同一畫面側口訣。

三張完整 NW 手劍來源仍有尺度漂移，K01 的手形無足夠可見證據；K02、K03 的右手特徵較可讀。來源還沒通過同尺度檢查，就不能以整層平移當成已解決臂長。

另行實施 FP01 固定部件試驗：從 K02 原圖保留上臂、前臂、右手／握柄／護手、完整劍刃，部件各校準一次；八格只旋轉與平移，不鏡射、不逐格改尺度。186／143 px 的臂段目標來自可見左臂人工估點；430 px 劍刃是試驗設定，並非量測的三維真值。所有擺位後 RGBA 圖層與有效 alpha 另存，重新疊回與成果逐像素核對。

FP02 僅修肘部遮罩，尖角減少但仍有圓凸、凹口與平切邊，故保留為候選，尚不把固定部件旋轉當成正式生產方法。它只測同一平面視角；不證明三維縮短、腕部轉面或其他方向正確。身體未連動，也不代表完整揮劍的重量感已通過。

下一步優先比較「同一完整骨架底稿，生成完整連續袖肘的整臂來源」與本固定部件試驗。必要時多產候選；先驗完整手臂、手形與劍長，再平移擺位並覆身體。不要為藏住接縫而把有問題的來源判為通過。方向由各自契約決定疊序，NW 與 SE 不能共用一份全局順序。詳見 [R002 結果](evidence/experiments/R002/00_README.md)。
'''
method.write_text(text,encoding='utf-8')
plan=project/'EXPERIMENT_PLAN.md';text=plan.read_text(encoding='utf-8').replace('版本：0.6','版本：0.7',1).replace('[METHOD.md](METHOD.md) 0.6','[METHOD.md](METHOD.md) 0.7',1)
text+='''

## R002 本次已執行與下一次比較

已執行：七個原始產圖工作，其中五個返回圖片、兩個工具拒絕且無圖；A02 左手淘汰、A04 解剖參考；三個 NW 完整來源保留。K02 經一次部件尺度校準後產出 FP01／FP02，各八格；兩版只有肘部遮罩不同。這是明確標示的新增試驗，並非原 0.6 只平移方法已成功。

兩版已審查完整來源與最終遮擋，仍有肘縫，等待使用者觀察；不擴寫為八方向成功率。各版逐格圖層、遮罩、合成、GIF、診斷與配方均保留。下一次以 F01、F04、F06 為接縫對照，先凍結新的整臂生成條件，驗完整尺度與右手，再比較原圖可用性、合成正確性與呼叫投入。未開始的生成不寫成結果。

再擴方向前，至少確認這套手形／尺度與遮擋檢查可用。SE 先身體後持劍臂已由使用者指定，尚無 SE 產圖；N／NE／E／S／SW／W 的部件切法與疊序尚未驗證。逐方向、必要時逐相位分開決定，保留所有完整來源及最終成果。
'''
plan.write_text(text,encoding='utf-8')
entry=project/'00_START_HERE.md';text=entry.read_text(encoding='utf-8').replace('版本：0.4','版本：0.5',1)
text=text.replace('方法尚未試產；畫風、鏡頭與動作細節仍待確認。','已完成兩輪探索；畫風、鏡頭與動作美術接受仍待使用者確認。')
text=text.replace('目前 **R002 正在修正右手解剖、完整臂長與 NW 遮擋**。','目前 **R002 已提供 NW 八格 FP01／FP02 固定部件試驗**，可切換最終圖、未遮擋來源、尺度參考與右手近圖；肘部仍有接縫、身體姿勢固定，等待使用者審閱。')
text=text.replace('尚非完整六／八格動作或八方向交付。','NW 已有八格部件循環，尚非完成美術驗收的動作或八方向交付。')
text=text.replace('#version=R001-V003&direction=NW&frame=0','#version=R002-FP02&direction=NW&frame=3')
entry.write_text(text,encoding='utf-8')
comparisons=[]
for i in range(1,9):
    a=root/f'composites/R002-FP01/NW-F{i:02}.png';b=root/f'composites/R002-FP02/NW-F{i:02}.png'
    comparisons.append({'frame':f'F{i:02}','final_pixels_identical':bool(np.array_equal(np.asarray(Image.open(a)),np.asarray(Image.open(b)))),'FP01_sha256':sha(a),'FP02_sha256':sha(b)})
put(root/'checks/FP01-FP02-final-comparison.json',{'scope':'Only final RGBA comparison. Hidden elbow-source improvements can exist with identical final composites.','frames':comparisons})
for bg in ['dark','blue']:
    contact=Image.new('RGB',(512*4,560*2),'#202d35')
    for i in range(8):
        p=root/f'previews/R002-FP02/NW-F{i+1:02}-{bg}.png'
        contact.paste(Image.open(p).resize((512,512),Image.Resampling.LANCZOS),((i%4)*512,(i//4)*560))
        ImageDraw.Draw(contact).text(((i%4)*512+16,(i//4)*560+526),f'F{i+1:02} / {bg}',fill='#ffffff')
    contact.save(root/f'previews/R002-FP02/NW-contact-{bg}.png')
put(root/'reviews/NW-source-selection.json',{'selection_scope':'Root recorded Astra visible anatomy review; does not constitute owner acceptance.','A04':'Right hand anatomy reference, not NW scale or blade-length reference.','K01':'Hand anatomy UNKNOWN; wrist/back-of-hand insufficiently readable. Do not promote by filename.','K02':'Selected as fixed-module pixel source; thumb/web/four-finger relation supports right hand. Raw segment scale drift still requires calibration.','K03':'Right-hand evidence more readable than K01, lower confidence than K02; retained unused in fixed-module renders.','FP01':'Fixed part feasibility candidate with elbow seams.','FP02':'Elbow mask refinement candidate; defects remain.','owner_acceptance':'PENDING'})
planner=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-2d-art-pipeline\scripts\sprite2d\sprite2d_cell_from_extent.py')
put(root/'checks/execution-environment.json',{'timestamp_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'python_executable':sys.executable,'platform':platform.platform(),'pillow':importlib.metadata.version('pillow'),'numpy':importlib.metadata.version('numpy'),'extent_planner':{'path':str(planner),'sha256':sha(planner)},'model_registry_path':'../../../actors.json','visible_generation_cost':None,'generation_billing_status':'not exposed; no estimate invented'})
evolution=project/'evolution.jsonl';events=[json.loads(x) for x in evolution.read_text(encoding='utf-8').splitlines() if x.strip()];assert not any(x['event_id']=='EV-016' for x in events)
event={'event_id':'EV-016','type':'FIXED_PARTS_FEASIBILITY_AND_ELBOW_MASK_REFINEMENT','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'round_id':'R002','origin_kind':'MODEL_EXPERIMENT','origin_basis':'DOCUMENTED','generated_with_method':'0.6 plus separately frozen fixed-parts variants','current_method_after_review':'0.7 PROPOSED','source':'R002-NW-K02-ARM-A01','variants':['R002-FP01','R002-FP02'],'controlled_delta':'Only elbow masks between FP01 and FP02; hand pixels, scale calibration, poses and depth order fixed.','observed':'NW depth/readability improved in F04. Triangular sleeve artifacts reduced by FP02; elbow seams remain. Body is static.','actual_layers_preserved':80,'actual_effective_alpha_masks_preserved':80,'recomposition':'All16 frames pixel-exact from retained transformed layers.','reviews':['evidence/experiments/R002/reviews/R002-FP01-ASTRA.md','evidence/experiments/R002/reviews/R002-FP02-ASTRA.md'],'owner_acceptance':'PENDING','skill_adoption':'NOT_PROPOSED','next':'Review evidence, then test complete continuous arm sources against fixed guides rather than hiding elbow defects.'}
with evolution.open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps(event,ensure_ascii=False)+'\n')
print(json.dumps({'recorded':'EV-016','working_method':'0.7','final_comparison_identical_count':sum(x['final_pixels_identical'] for x in comparisons)}))
