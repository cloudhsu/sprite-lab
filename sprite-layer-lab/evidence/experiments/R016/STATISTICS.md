# R016 實際統計

文件ID：DOC-R016-STATS｜版本1｜2026-11-20｜維護root｜狀態TRIAL_COMPLETE／ART REVIEW｜使用者接受NOT_REVIEWED。

| 單位 | 實測 |
| --- | --- |
| 實際產圖呼叫 | 7＝六向初輪6＋NE定向修正1 |
| 工具回原圖／工具無圖 | 7／0；不等於美術7次成功 |
| 首次正確存檔／錯誤存檔 | 6／1；NW exact artifact恢復，不新增call |
| 最終採用來源call／未選 | 6／1；NE/A01錯側保留拒選 |
| 生成相位來源格／採用來源格 | 49／42；不是49次call |
| 最終整合 | 64 logical／56 unique PNG；六向48格修正，W/SW16格byte相同 |
| 呼叫耗時合計 | 1722.9秒；費用未公開，不換算費用 |
| 程式發現議題 | 4個議題組；詳ledger，不把每次traceback當一張美術失敗 |
| root／Astra實圖發現 | 9個議題組；不冒充真人檢視 |
| 真人原話／缺陷組／正式接受 | 2則／1組／0；六向48格是製作範圍，不是48筆真人缺陷 |
| RGBA重播／mask外變更／正式guide讀取 | 64/64相同／0／0 |
| 原生4×2圖集／每向APNG | 8向裁格一致；745ms、固定1254畫布及pivot，F08精確複用F01 |
| 網頁 | 64格hash、724次對照圖decode，8向各實播兩輪，手機無溢出、JS錯誤0 |
| 初選游離碎片／最終 | 2格旗標／0；每格清13個新增像素、主輪廓RGBA0異動 |
| 最終裁邊／底色／fringe | 0／0／56 unique旗標；fringe保留REVIEW |

[原始呼叫與分母](statistics.json) · [逐筆議題](reviews/issue-ledger.json) · [最終機械驗證](checks/selected-set-A02/replay-locality-export.json) · [機器原始旗標](checks/heuristics-A02/report.json) · [旗標判讀](checks/heuristics-A02/DISPOSITION.json) · [網頁驗證](checks/browser-all-A02/report.json)。

NE/A02雖RGBA，原alpha僅1..254且帶白陰影，未符合完全透明要求；保留raw與隔離步驟，不當作原圖透明合規。最後PNG由新透明畫布輸出。底層image model未公開；gpt-6-luna是請求的協作模型。圖像來源採用與使用者接受分開，不能報「7/7美術正確」。
