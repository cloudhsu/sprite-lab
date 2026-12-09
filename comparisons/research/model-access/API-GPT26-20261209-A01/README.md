# GPT Image 2.6 Sunburst：API 存取驗證

文件 ID：MODEL-ACCESS-GPT26-SUNBURST-A01｜版本 1.0｜2026-12-09｜root 整合、既有 Luna 執行、既有 Astra 唯讀預審｜狀態：API_IMAGE_RETURNED，基本 PNG 存取通過；其他功能未測。

目的：依使用者指示，用專案外指定金鑰檔測試 `gpt-image-2.6-sunburst` 是否能實際接受請求並回傳 PNG。本輪只有白底藍圓，不使用角色參照、不測人體、圖層、透明背景、GIF 或 SVG，不恢復 Layer 人物製作。

| 資料 | 原件 |
| --- | --- |
| 實際提示詞 | [prompt.txt](prompt.txt) |
| 精確命令、來源 hash、預算與停止條件 | [packet.json](packet.json) |
| A02 預審結論 | [review.json](review.json) |
| 初版被擋封包與程式 | [history/PREFLIGHT-A01](history/PREFLIGHT-A01) |
| 既有 hold 原始 bytes | [parent-hold-before.json](parent-hold-before.json) |
| 六項標準 unittest 實測摘要 | [guard-tests.json](guard-tests.json) |
| 第一次執行的前置權限失敗 | [preimage-permission-A01.json](preimage-permission-A01.json) |

## 逐步流程與改善

1. 確認專案根目錄、registry、原始 Luna／Astra 會話、SDK、原技能 CLI 與金鑰檔存在。金鑰未複製進專案，未寫入任何文件或 Git；不記金鑰 hash。
2. 固定一個非人物提示詞，選 Sunburst、1024×1024、quality low、opaque、PNG、n=1。CLI 與提示詞、執行器及原 hold 均綁定 SHA-256。這是存取驗證，不能推導一般精靈圖成功率。
3. 原 Astra 第一次預審擋下「日誌可覆寫」及「非 PNG 也會算成功」。原 A01 保留；A02 加上呼叫前檢查全部預定產物、日誌排他建立及真實 PNG 格式分類，再由原 Astra 核可。未因改案消耗圖片呼叫。
4. 測試器初版因 Windows 暫存路徑拼法未 resolve 出現兩個 fixture 錯誤；修 fixture 後六項 unittest 通過，包括拒絕未核封包、原圖與日誌保留、金鑰遮蔽、單次執行、逾時 hold 復原及非 PNG 分類。這些是程式防護檢查，不是實際產圖。
5. 原 Luna 第一次執行在建立 claim 前被本機寫入權限擋住，0 API、0 raw、未讀金鑰、未租用 hold。root 核對無 claim／結果／原圖後，沿用同一會話，改用已授權的提權執行方式；不是模型重試或替代角色。
6. 真正執行時，只有一個精確 job 的有界 hold allowance；active 保持 true，原始 hold 在 finally 逐位元復原。僅啟動一次原技能 CLI，300 秒外層逾時、無 root／Luna 自動重試及無模型降級。OpenAI SDK 可能自行重試，HTTP 實際次數未暴露，分母不能冒稱單次 HTTP 請求。

執行器只以環境變數將金鑰傳給子程序；標準輸出／錯誤保存前遮蔽可能的金鑰字串。原技能 CLI 保持不變，產物保存原回傳解碼的 bytes，不改尺寸或 Alpha。

## 結果與可支持範圍

正式結果、計時、HTTP 錯誤碼、PNG 格式／尺寸與 raw SHA-256 由 `result.json` 保存。`API_IMAGE_RETURNED` 才表示本次指定模型請求成功取得可解碼 PNG。非 PNG、API 拒絕、缺原圖及本機執行失敗分開，失敗也保留。

原 CLI 不匯出服務端完整 response、usage、request ID 或實付費用；未取得者明記 UNKNOWN／null。requested model 是精確送出的模型名稱，不冒稱看到了服務端未公開的 snapshot。成功存取不代表人物一致性、解剖或新功能已驗證，作者尚未驗收。

根目錄[模型資料入口](../../../../image-models/README.md)彙整官方來源與本次結果，這裡保留原始測試紀錄。

## 實際完成結果

- [result.json](result.json)：1 次原 CLI 啟動、1 張原始圖片；exact model request 為 `gpt-image-2.6-sunburst`。
- [raw.png](raw.png)：1024×1024 PNG／RGB，白底藍圓；SHA-256 `b6be2d2a4a9472b660fbd8d0873b22cdd2281473a984b219ae4564d95f7ce07d`。這是 opaque 控制圖，沒有驗證原生透明。
- [stdout.txt](stdout.txt)、[stderr.txt](stderr.txt)：CLI 生成階段 11.2 秒；執行器總耗時 12.08 秒。這兩個量測界線不同，不以總耗時冒稱模型純推論時間。
- [lease.json](lease.json)、[claim.json](claim.json)：原 hold 逐位元復原，active 保留。原 Luna 已回讀相同結果與 raw SHA。
- HTTP 實際嘗試次數、回應 snapshot、usage、request ID 與實付費用未由原 CLI 保存，均未冒稱已知。
- root 另開啟原 PNG，確認為白底單一藍圓；這是基本內容檢視，並非原 Astra 美術覆核或作者驗收。

下一步可以另立有界測試，先驗證透明背景或具有明確遮擋的單格人物；不能將本次一張基本圖擴大成這些能力已通過。Flare 尚未實際呼叫。

## 收尾覆核

[原 Astra 收尾覆核](final-review.json)已實看同一原圖並核對來源與 hold。另指出目錄欄位不能宣稱內建模型與 CLI 預設不同；root 已改為 `same_as_cli_default: UNKNOWN`，未重跑產圖。[環境版本](environment.json)及 [SDK 套件清單](requirements-observed.txt)是執行後唯讀觀測，不含金鑰。
