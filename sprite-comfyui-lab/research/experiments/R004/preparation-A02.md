# 預審修正 A02

保留 v1 候選、原腳本與 Astra 的 BLOCKED 審查，不回寫它們。實際擬用工具改為 `sprite-comfyui-lab/tools/face_trial_v2.py`；候選改 `candidate-v2.json`。

1. `open` 在任何 hold 改寫前排他建立一次性 intent 與 lease。已有 intent／lease／close 一律拒絕重開。還原接受已簽署 leased hash 或原 baseline hash，其他變更不盲目覆蓋。
2. 只接受逐字相同的 inline `direct-call.js`，不再接受 AsyncFunction／store／load 替代。host 的 opaque flag 必須明確為 false；缺欄位不補值。必須觀測同一完整回合的 task_complete，才核對單一影像事件及其 artifact。
3. 候選、綁定圖與 UI 檔都從驗過 hash 的同一份 bytes 解析；實際 POST payload 由這份快照組成並另存 SHA。
4. 新標準 unittest 加入 open→close→open 不得重啟額度，以及已有 intent 不得改寫 hold。首次沙箱暫存目錄寫入遭 PermissionError，未碰真實 hold；以相同測試在獲准執行環境重跑，5/5 通過（0.109秒）。暫存目錄明確限制在 Lab/runtime。

尚未提交任何 R004 graph 或 imagegen call。待原 Astra 審核 v2 後再校正及開具名額度。
