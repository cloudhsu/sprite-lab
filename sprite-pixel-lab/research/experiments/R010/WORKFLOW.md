# R010 工作流程

日期：2026-12-16。執行角色：沿用 pixel 工具研究角色。範圍：唯讀兩組歷史raw／BOX；新產物只在R010，一支新診斷工具在`tools/diagnose_r009_parts.py`。新產圖0次。

| 步驟 | 做了什麼／實際產物 | 改善什麼 | 仍不足／下一步 |
|---|---|---|---|
| 1 讀規範與回饋 | 讀AGENTS、治理、registry、OWNER-20261216-01原話與decision；讀四張原PNG及歷史receipt。 | 確定只有原B／BOX接受、重產1／BOX拒絕；不把raw或其他候選一起判退。 | 原圖美術偏好尚未驗收；下一步只作差異定位。 |
| 2 凍結診斷輸入 | 寫`contract.json`、`inputs.json`、`rois.json`，綁9個來源hash與工具hash／快照；手動標4個半開ROI。 | 來源、裁切位置和顯示倍率可追溯；不以改部件位置消除差異。 | ROI不是語意分割，含相鄰背景；先保存再產裁切。 |
| 3 實際裁切與回溯 | 執行單一工具。按各自sourcebbox、resized size、origin回算raw涵蓋區；保存16張native crops與5張首版板。 | 能分別看同個部位的raw與BOX，原尺寸不被強制改成128²。 | 不同raw的數值變換不相同，不能作孤立因果比較。 |
| 4 技術讀回 | 對16張裁切與來源矩形逐像素比較；讀回PNGhash、尺寸與9個來源hash，保存`checks/output-readback.json`。 | 排除這輪裁切誤改來源或偷偷warp；確認只做顯示衍生。 | 技術PASS不代表美術接受。執行時有Pillow getdata棄用提示，未升級依賴或改凍結工具。 |
| 5 實際看板與追加版面更正 | 檢視四張部位板與總覽；發現空手板末欄文字被截短。追加`DISPLAY-LAYOUT-A01`、較寬板及獨立讀回，保留首版。 | 尺寸／倍率標籤可完整閱讀；四個顯示內容像素相符。 | 只加顯示留白，沒有改善或修補人物本身。 |
| 6 記觀察與交付 | 寫RESULTS、observations、statistics、viewer接入建議及最後讀回。 | 將使用者判斷、AI觀察、未知及下一輪假設分欄。 | 新成果作者尚未驗收、Astra尚未覆核；root整合檢視器及後續決策。 |

首版執行：於專案根目錄執行 `python -B -X utf8 sprite-pixel-lab/tools/diagnose_r009_parts.py`。既有輸出會拒絕覆寫；讀回可用 `python -B -X utf8 sprite-pixel-lab/tools/diagnose_r009_parts.py --verify-only`。

A01顯示追加的執行程式保存於`amendments/DISPLAY-LAYOUT-A01.py.snapshot`，其source hash在追加收據內；使用專案根目錄作cwd，以Python讀入該快照並執行。它會再驗初版來源與產物，只建立新名稱的空手板和追加收據。任何再次產出需另留版本，不改寫本輪已凍結內容。

未執行整個專案build／測試、未產圖、未讀key、未寫viewer／日誌／其他輪次或根evidence、未commit／push。這份工作流程只描述本輪實際執行；歷史收據的作者狀態不回寫。
