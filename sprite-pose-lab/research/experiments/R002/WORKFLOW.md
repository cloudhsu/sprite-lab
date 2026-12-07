# R002 逐步工作紀錄：由已接受單格接完整動作

文件 ID：POSE-R002-WORKFLOW｜版本1.0｜2026-11-30｜狀態 IN_PROGRESS｜維護root；接受使用者。

流程：作者綁定A/B與偏好B → 固定SE八曝光與F05原圖 → 同源3D投影建立六相位導引 → 各格prompt／refs與hash → 原Astra精確預審 → 原Luna分批各一次 → 原生檢查／相鄰動作覆核 → 原圖直接組動畫 → 網頁逐格／連播 → 日誌與後續方向。

|步驟|已做事項／證據|改善|不足／下一步理由|
|---|---|---|---|
|1|讀作者回饋並綁定兩張hash，選B作F05；inputs/owner-binding.json|不再拿舊AI未知覆蓋作者確認|接受只有單格，須看完整動作|
|2|[PLAN](PLAN.md)、[contract](contract.json)：F01～F08，F05原圖、F08重用F01、745ms；6新圖／0重試|明定起劍、舉劍、前踏、主斬、隨揮、回收與回站姿|其餘七向另審預算，並未完成|
|3|prepare.py；inputs/source-index.json、checks/guide-build.json；512導引共同轉1254，未變換人物原圖|相機、根點、右肩肘握點同源可查|參考遵循是軟限制；左空手可自然平衡，不強迫舊骨架角度|
|4|六份prompt、tool-packet、inputs與單格wrapper；3份雙請求batch|每格原樣文字、有序refs、獨立呼叫及產物映射|並行不代表統計獨立，姿勢相位本來就不同|
|5|8項標準unittest；[原Astra預審](reviews/astra-preflight.md)，61候選bound檔相符；最終62檔|限制目的地、hash、hold、一次性claim；root只開當批2格|跨批先後由root控制，不冒稱guard自動查先後|
|6|F04/F06交原Luna；checks/hold-batch-01.json保存active額度|先查已接受F05兩側，避免直接展七向|產圖收據未到前不宣稱成功；每張需原生及目視檢查|

研究型態是小批連續動作可行性試產，並非新的單一因素A/B。原R001凍結資料不改；骨架偏差、可用性、作者接受與整段連續性分列。模型未暴露資訊UNKNOWN。Layer保持暫緩。

每批回傳、檢查、改善與不足繼續追加於本文件及checks；失敗不移除，精確prompt不回寫。

## 第一批結果與改案

兩次呼叫、兩原圖，皆1254² RGBA且exact artifact hash相符；0重試。原生edge-clip、stray-fragment、matte-residue無旗標，edge-fringe三格（含沿用F05）均有旗標，明暗預覽與原log保留checks/NATIVE-A01。這些不是解剖或美術接受。

原Astra發現F04→F05尺度／後靴位置跳動，後兩批4次未執行；hold已逐位元恢復。改善：F06能保留主斬弓步作隨揮候選。仍不足：F04較大，不能靠縮放／置中補救。下一輪R003僅增加原座標後靴尺度參照，先驗相鄰3格，再決定是否恢復其餘相位。失敗F04完整保留。
