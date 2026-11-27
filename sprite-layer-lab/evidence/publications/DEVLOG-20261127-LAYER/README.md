# Layer 日誌第二批：L023～L033

狀態：11 篇文稿與 66 張配圖的 COMPLETE_DRAFT，未發布。系列大主題：2D 精靈圖研究｜分圖層生成實驗。

文稿／配圖在各自 `sprite-layer-lab/devlogs/L023_*`～`L033_*`；本目錄保存作者來源、實際輸入斷言、來源與處理器 hash、圖表、原生 HTML 渲染結果及檢查。共用 renderer 位於第一批來源目錄，只新增通用圖表及標籤 fallback，未重繪首批素材。

本次使用保留的真實開發圖與先前已標示的概念插畫，另以 HTML 產生流程／數據圖；沒有新增 AI 角色圖或概念圖呼叫，沒有執行骨架或解剖學新實驗。圖片尺寸統一 1080×1350。

範圍：先前文章略提的節奏、重用、殘邊、刃柄、修補範圍、交付恢復、模型未知、配方重播、圖集、手改稿與資料體積；不寫成方法普遍成功率。每個公開段落保留其必要的試作界線，技術來源／私有路徑放在 sources.json。

2026-11-27 MLAB-002：原批次 `build.py --write` 已退役，避免逐篇覆寫文章與歷史 receipt。唯讀重查可省略 --write；日常刷新於倉庫根目錄執行 `python tools/devlog_series.py`，只讀目前 TXT／PNG。每篇文圖同層，來源與製作 metadata 已移到 evidence/publications/LAYER-SERIES/posts/Lnnn。

配圖：先確認 8765 和隱藏 QA 9228 就緒，執行 `node evidence/publications/DEVLOG-20261127-LAYER/render-cards.mjs`，可加單一篇序如 23。整理：`python evidence/publications/DEVLOG-20261127-LAYER/package.py`。公開閱讀使用 layer/devlogs/index.html，保持每系列單一入口。

既有 Astra 會話後續成功恢復，未建立替代。A01 讀全文／卡文、看 66 張縮覽並核對來源；修正其指出的條件過度宣稱、換層範圍、證據歸屬和放大可讀性後，A02 回查未發現新阻擋。回查的公開故事內容以 hash 綁定；仍為草稿，發布由使用者決定，不作遊戲美術驗收，未重新逐張放大 66 卡或重跑歷史像素測試。

版本保存限制：初次針對性重繪前漏存部分 A01 PNG；原渲染報告和審查 hash 保留，現已恢復與該 hash 完全一致的 A01 JSON。history/reconstructed-A01 是由精確輸入和原始渲染文字核對的 24 張視覺重建，明確不稱為原 PNG 位元組恢復。後續 render-cards.mjs 在覆寫前自動將上一版 PNG、路徑及 SHA 存入 history/before-render-*。
