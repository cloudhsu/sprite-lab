# R003資料入口

本輪已完成：兩個本機CPU工作流、兩張512² RGB PNG、原Astra結果覆核，以及U001草稿。作者尚未驗收；實際worker逐次RAM峰值UNKNOWN。

| 要看什麼 | 檔案 |
| --- | --- |
| 結果、限制、下一步 | [RESULTS.md](RESULTS.md)／[statistics.json](statistics.json) |
| 做了哪些步驟、如何修正 | [WORKFLOW.md](WORKFLOW.md)＋[WORKFLOW-A01.md](WORKFLOW-A01.md) |
| 真正執行的版本 | [run_trial_v3.py](run_trial_v3.py)／[preflight-v3.json](preflight-v3.json)／[核准](astra-preflight-v3.json) |
| 兩張原圖及完整請求 | jobs/A01、jobs/A02；各含raw、request、API/UI JSON、history、events、result |
| 呼叫與時間的分母 | [execution-summary.json](execution-summary.json)；不把圖片檢查當美術接受 |
| RAM量錯程序的更正 | [memory-scope-amendment-A01.json](memory-scope-amendment-A01.json)；原收據保留 |
| 模型來源與轉接 | candidate-sources、model-download-A02、taesd-bridge及sources；權重在忽略的runtime |
| 原圖AI覆核 | [astra-results.json](astra-results.json) |
| 圖文與網站檢查 | astra-delivery系列／checks/BROWSER-A04/browser-delivery.json／checks/final-integration.json |

v1、v2預審被擋且未提交工作流，來源與阻擋收據保留。真正執行的是v3；兩件額度均已使用，不以原預審追加或重跑。新嘗試使用新具名工單與目的地。

最初build_devlog.py未執行；實際U001由build_devlog_v2.py產出，再依copy-amendment-A01收窄Threads／IG的RAM敘述。圖卡與原圖都不因修文而改動。所有社群平台仍未發布。

最初瀏覽器檢查有helper路徑、篇號假設及lazy圖片等待問題；A01–A03保留為失敗／中止，A04才是通過的實際讀回。這些軟體檢查不算產圖失敗或重試。

生成當時registry的exact SHA對應Git b679078f，事後狀態改成RESEARCH_ACTIVE；input-context保留生成時相同位元，避免拿現況投影冒充歷史輸入。
