# R009：拿掉隱藏線後，W 仍會換手

文件 ID：POSE-R009-ENTRY｜版本 1.0｜日期 2026-12-02｜狀態 完成診斷／未採納預設方法｜維護 root｜覆核 原 Astra｜美術接受 使用者｜分類 內部研究。

[流程](WORKFLOW.md) · [契約](contract.json) · [實際預審](contracts/preflight-v1.json) · [結果](outcome.json) · [分母與統計](statistics.json) · [Astra覆核](reviews/astra-results.md)。

原Luna兩次內建呼叫，各產一張新W圖集。A全線，B只去BODY遮住的線，差1051像素；同prompt／身份參照／相機／相位。兩圖各1254² RGBA、alpha0..255，實際執行packet從原會話記錄核對，exact artifact逐位元複製。角色名稱不是底層圖片模型名稱，未暴露記UNKNOWN。

F01與原生F08兩組仍錯接，B F02未改善且露更多前臂、F04刀角新增偏差。B F07近側空手改善，但遠手握柄未知。兩組的可辨F05刀尖在本格，仍有極淡像素越F04，不通過嚴格零越界。新圖與動畫作者尚未驗收；不以QC或AI代替接受。

兩次呼叫／兩張圖集／16原生候選／16播放曝光分開計；播放F08重用F01。64項mode檢查17旗標，不是17張失敗圖；機械旗標、AI覆核、作者接受分列。原圖／原生第8格／第9格alpha1殘留均保留，不鏡像、不逐格縮放或置中、不清碎片。

檢視同一viewer的 `ATLAS-W-A009` 與 `ATLAS-W-B009`；B左欄可切A同格。原八向ATLAS-V002保留，不把新W覆蓋進去。[P005](../../publications/POSE-R009-P005/WORKFLOW.md)已保存一TXT＋六張真實對照圖卡，原Astra核可為本機未發布草稿。第二卡正確標示程式導引，另五卡及TXT保留。

從原圖重播用 `python -X utf8 sprite-pose-lab/evidence/experiments/R009/replay.py --output sprite-pose-lab/runtime/REPLAY-R009-FRESH`，必須是全新輸出目錄。它核對C001（若存在）、pinned exporter、raw SHA後重建固定格及APNG，不重新呼叫模型。封存後驗證收據另外保存於[交付紀錄](../../deliveries/POSE-R009-20261202/README.md)，不回寫凍結資料。
