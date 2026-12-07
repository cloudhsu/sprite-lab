# R015 最終實驗統計

文件狀態：TRIAL_COMPLETE／ART REVIEW｜日期2026-11-20

| 單位 | 實測 |
| --- | --- |
| 實際產圖呼叫 | 18＝14初輪＋4定向修正 |
| 有回原圖／無圖 | 18／0 |
| 原始相位來源格 | 101；不是101次call |
| 新方向 | 7向×8格＝56格／49unique PNG |
| 沿用NW | 8格／7unique PNG，不當本輪新產 |
| 最終整合 | 8向×8格＝64格／56unique PNG |
| 呼叫耗時合計 | 4234.9秒（非費用） |
| 機械重播與圖集 | 64/64 RGBA相同、正式讀導引0、8向APNG745ms |
| 瀏覽器 | 64格hash、436對照圖、8向各兩輪、手機不溢出 |
| 選版裁邊／碎片／底色 | 56unique各0旗標 |
| 選版邊緣 | 56/56unique有fringe旗標，保留REVIEW |
| 填色一致性 | 2向3格旗標；已逐格看圖並用獨立BODY白髮ROI複核，非缺平塗 |
| 通用bbox錨點 | 8/8方向旗標；pivot固定，不能當腳底／世界位移真值 |
| AI視覺／流程發現 | 15個議題組，見逐筆ledger；不等於15失敗call |
| 真人本輪新發現／正式接受 | 0／0，尚未收到本輪驗收 |

有回原圖是工具成功，美術接受仍NOT_REVIEWED；不計「18/18美術正確」。原圖全部保留；N錯向格與原投影、SE二元遮擋失敗、局部mask失敗、兩次瀏覽器檢查前置條件錯誤及未完成合成也都保留。

[實際呼叫與hash](checks/current-production-status.json) · [機械64格](checks/selected-set-A01/replay-and-atlas.json) · [機器旗標](checks/selected-set-A01/heuristic-report.json) · [填色／邊緣判讀](checks/selected-set-A01/QC-DISPOSITION.json) · [AI逐項發現](reviews/issue-ledger.json) · [瀏覽器](checks/browser-all-A02/report.json)
