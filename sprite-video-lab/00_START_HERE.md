# 2D 精靈圖研究｜關鍵幀影片轉精靈圖

文件 ID：VIDEO-ENTRY-001｜版本 0.1｜2026-11-30｜狀態 INITIALIZED_NOT_RUN｜分類：內部工程｜維護 root｜美術接受：使用者。

研究「關鍵幀 → 影片模型補出連續動作 → 依原始時間戳抽幀 → 去背與定位 → 精靈圖動畫」。影片流暢、單格可用與整段遊戲動畫可用，分開判定。

[方法](METHOD.md) · [首輪計畫](EXPERIMENT_PLAN.md) · [研究流程網頁](viewer/index.html) · [獨立日誌](devlogs/index.html) · [治理規範](../LAB_GOVERNANCE.md) · [初始化紀錄](research/initialization/VIDEO-INIT-20261130/WORKFLOW.md)

目前只有研究環境與方法草案：新圖片呼叫 0、影片呼叫 0、原始影片 0、輸出 sprite 0。方法尚未驗證，作者尚未驗收。尚未選定影片模型，也未指定影片執行角色；原 Luna 圖片角色不自動成為影片角色。

首輪 R001 擬比較同一短動作的「起始關鍵幀」與「起始＋結束關鍵幀」，先處理 SE、atk01 的 F03 → F05。輸入版本、hash、模型能力及量化門檻仍待凍結；目前不能執行。既有 layer 圖仍有缺陷，引用時須攜帶原接受狀態。

在本目錄執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8766/viewer/>。8766 只服務本 Lab，不影響 layer 的 8765。閱讀頁也可直接開啟本機 HTML；目前沒有可播放的實驗影片。

正式影片、失敗、原始抽幀與取樣證據進版控；快取及服務 PID 不進。每輪可重現性、品質缺陷與接下來為何改案，都留在本 Lab。跨方法結論另歸 comparisons。
