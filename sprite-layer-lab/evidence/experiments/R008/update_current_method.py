from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
method=project/'METHOD.md';old=method.read_bytes();history=root/'contracts/source-snapshots';history.mkdir(parents=True,exist_ok=True)
(history/'METHOD-0.13-captured-after-trial.md').write_bytes(old)
baseline=json.loads((root.parent/'R006/checkpoints/REVIEW-AUDIT-C001/inventory.json').read_text(encoding='utf-8'))
prior=next(x for x in baseline['files'] if x['path']=='METHOD.md')
with (history/'capture-provenance.json').open('x',encoding='utf-8') as f:json.dump({'capture_timing':'POST_EXECUTION','current_sha256':sha(method),'matches_pretrial_audit_checkpoint':sha(method)==prior['sha256'],'earlier_checkpoint':'R006/REVIEW-AUDIT-C001','no_backdated_freeze_claim':True},f,indent=2)
text=old.decode('utf-8').replace('版本：0.13','版本：0.14',1)
start=text.index('當前否決與優先規則：');end=text.index('\n',start)
text=text[:start]+'''當前狀態：R008已完成一個F05的正向左臂／掌指模型、兩次真實回圖與V001/V002合成。左手手別、腕口連續與局部畫風得到root/Astra像素支持；原始BODY布局FAIL、後見全層校準、保留RIGHT劍軸REVIEW與alpha邊緣旗標均不清除。正式人物候選仍為0。R005/V004與R006否決及稽核原稿保留；R007是當時未實測的prompt草案，不回寫成已產圖。詳見[R008流程](evidence/experiments/R008/WORKFLOW.md)與[統計](evidence/experiments/R008/STATISTICS.md)。'''+text[end:]
text+='''

## 0.14 實際腕掌導引與局部畫風試產

完整手模從中立姿勢定義LEFT掌面、橈尺側、拇指根、指序與指甲，再以肩／肘正向旋轉建立單一姿勢，腕屈伸與額外前臂roll明列為0。伸直肘保留靜止軸，不能用不穩定叉積翻掌；反推既有點位亦不當作可達性證明。原F05手中心控制點C與真腕點W=C-.035d分開記錄。V01沿舊肘平面的肩軸轉過大已否決，V02的改動僅空左臂；主斬／身體／雙腳保留。

模型若放大整個BODY，可另存後見的全層等比scale與translation作診斷校準，原圖FAIL維持；不旋轉、鏡射或逐骨拉長。校準用少數圖像錨點，額外左臂點須另列檢查，不能把擬合點的接近當成驗證全部人體。

當實際回圖手別有足夠像素支持但過度複製簡模線條，可以該原生手為唯一手形target作一次表面風格修補。保持甲面、拇指根、指序及腕口，不為露虎口加旋轉。採用範圍／crop逆映射、區外像素及實際多層重組都要保存驗證。回圖再看，不能因正確來源就自動通過。

上述是單格局部成果，未驗證完整八格動力學或全部方向；亦不能單獨歸因prompt改字有效。兩次產圖的raw、實際prompt、模型可見資訊與未解問題皆保留。
'''
method.write_text(text,encoding='utf-8')
entry=project/'00_START_HERE.md';old=entry.read_bytes();(history/'ENTRY-before-R008.md').write_bytes(old)
text=old.decode('utf-8').replace('版本：0.8','版本：0.9',1)
lines=text.splitlines();lines[4:4]=['','最新真實新圖：[R008-V002／NW／F05](http://127.0.0.1:8765/viewer/#version=R008-V002&direction=NW&frame=0&inspection=final)。本輪實際回圖2次，最終三層均保留；LEFT像素與局部畫風有AI支持，仍為單格試產，未列正式候選。[流程與統計](evidence/experiments/R008/WORKFLOW.md)。','']
entry.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Current method0.14 records the actual trial;historical0.13andR007draft retained.')
