# R004 讀取順序與版本地圖

本輪已完成：兩種修臉輸入、兩張固定遮罩合成、原 Astra 覆核、統一檢視器與U002草稿。兩張新圖及文章均為**作者尚未驗收**。原R003退回狀態保留。

1. [結果與數量](RESULTS.md) → [AI可見改善／不足](RESULTS-AI-A01.md) → [17步實際流程](WORKFLOW-A03.md)。
2. [統計](summary.json)：3次影像工具請求／2回圖；另1次產圖前reader失敗，影像工具0；10個Comfy graphs（8校正＋2合成）。
3. 同一 [本機網頁](http://127.0.0.1:8770/viewer/#round=R004&stage=heads) 可切原始回圖、映射、mask與最終合成，A/B固定標籤。
4. 成功原生回圖在 `attempts/COMFY-R004-FACE-A03/` 與 `...B03/`；兩者1254²原檔位元保持。每個資料夾有prompt、packet、inputs、direct/loader、派送與source授權、host事件、實際呼叫、時間與gui-result。
5. `mapped/A/`、`mapped/B/` 是固定畫布映射的衍生；最終圖在 `comfy-v3/COMPOSITE-A/result.png`、`...B/result.png`。頭窗比較在 `diagnostics/`，模型輸出與後製勿混淆。

| 檔案／版本 | 用途與狀態 |
| --- | --- |
| contract.json / candidate.json | 原固定假設；原預審BLOCKED，保留 |
| candidate-v2 / preflight.json | 修租約及驗證；舊L8四校正執行、COLOR精確FAIL |
| mask-reader-probe / calibration-recovery-A03 | L8白0.9961與RGB白1的實讀；RGB編碼不改support |
| comfy-v3 / preflight-v3 | 四新RGB校正PASS，後續兩final仍沿此配方 |
| checks/calibration-v3-direct-comparison | 新版COLOR A/B及expected均0差，修正冗餘欄誤讀舊圖的scope |
| attempts/A01 / B01 | A01手抄路徑工具失敗1、回圖0；B01取消 |
| candidate-v4 / preflight-v4 | byte-bound loader；A02寫收據被唯讀權限擋下，工具0；B02取消 |
| candidate-v5 / preflight-v5 | 最終呼叫保護版；root寫票據／Luna唯讀載入，A03/B03各一次成功 |
| checks/close-A05 | 原hold逐位元還原；先前兩次close也各自保存 |
| astra-results.json | 原角色成果覆核，沒有代替使用者美術接受 |
| checks/BROWSER-A02 | 明確1280px三欄與390px手機、五階段／日誌驗證 |

圖表配方v3與執行保護v5是不同事物；A03/B03是最終成功工單，不把A01失敗刪掉或改成成功。同一角色持續會話，不宣稱獨立盲測。所有一次性工單已結束，不可直接重開來重產。

U002公開發文資料在Lab的 `devlogs/U002_修臉前先驗遮罩_白色不一定是1/`，一TXT與六PNG同層；來源、製作與原Astra審查在 `research/publications/COMFYUI-SERIES/posts/U002/`。三平台未發布，歷史副本只在private posts中。
