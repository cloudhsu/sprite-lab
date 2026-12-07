# Pose 首輪交付與重播

文件 ID：POSE-R001-DELIVERY｜版本 1.0｜2026-11-30｜狀態 RESEARCH_STAGE_DELIVERED／作者尚未驗收｜維護 root。

- [同一研究頁](http://127.0.0.1:8767/viewer/#version=R001&direction=SE&frame=F05&arm=A)：切A／B、原生完整人物、底色與骨架畫布對照。
- [流程圖與逐步紀錄](http://127.0.0.1:8767/viewer/workflows.html)：6份Markdown來源，2圖、16節點、14連線；重用既有read-only引擎。
- [P001日誌草稿](http://127.0.0.1:8767/devlogs/index.html)：FB＋3段Threads，一份TXT及六張PNG同層；未發布。
- [統計](../../experiments/R001/STATISTICS.md)、[結果](../../experiments/R001/ASSESSMENT.md)、[原Astra最後覆核](../../experiments/R001/reviews/astra-closeout.md)。

兩組各1次，2原始完整人物、0重試；兩張空手相位皆偏離，未採用。程式問題影像2／2（edge-fringe），不當解剖診斷。B刀尖只在這一對較近；手別、掌向、靴別、承重與短柄軸均有未知。動畫0、作者審閱0；不報一般成功率或layer／pose工時優劣。

R001 C001凍結111檔，3,462,971 bytes；inventory SHA-256：`ebc4e6e53cc6ee25b239f96d3854b929da6e3cdff5fcb2bed5b04d668db870e8`。原prompt、refs、原生raw、exact artifact來源、導引、失敗與前版本、31檔預審、檢查及覆核皆保留。P001作者文稿／六圖另由series與build receipt追溯，不混入研究原圖。

在pose根目錄執行，輸出必須是新的直接runtime/REPLAY-*目錄：

```powershell
python evidence/experiments/R001/reproduce.py --output runtime/REPLAY-MY-R001
```

這會核凍結111檔，再由保留原圖精確輸出兩張診斷候選；本次新目錄重播收據為 replay.json。它不再呼叫模型，也不證明人物正確。原hold在兩次回圖後逐位元恢復，layer研究仍暫緩。

下一輪僅提案同相機空手臂局部上下文，須新契約／判準／預算及原Astra預審；本輪不擴八格或八向。後續回饋修正以新實驗或追加amendment保存，不能回寫C001。
