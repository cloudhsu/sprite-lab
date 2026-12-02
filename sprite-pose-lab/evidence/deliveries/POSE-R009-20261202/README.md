# R009：W 遮擋線對照交付

文件 ID：POSE-R009-DELIVERY-20261202｜版本 1.0｜日期 2026-12-02｜狀態 診斷與未發布日誌草稿交付；美術未接受｜維護 root｜覆核 原 Astra｜分類 內部研究。

原Luna同一UUID執行2次內建產圖，2張1254² RGBA原圖／16原生候選格；原Astra核可精確preflight、成圖與三底判讀、P005草稿及root封存。TUI入口本次未提供，已安裝Codex resume回原UUID且實際thread.started一致，並未換角色或image API executor。底層圖片模型與seed未暴露，UNKNOWN。

A全線、B只還原BODY遮擋線1051像素，其他生成輸入相同。F01/nativeF08錯接與F02遮擋未解；B F07近側空手改善但遠手握柄未知，B F04新增刀角偏差。A F04側5低alpha點、最高14，B7點alpha1，嚴格零越界均未過。完整[結果](../../experiments/R009/outcome.json)與[分母統計](../../experiments/R009/statistics.json)保留，不把16候選或64mode檢查當獨立生成數或接受率。

同一viewer選ATLAS-W-A009／B009，B可與A同格左右看；逐格、745ms once、原生8／播放F08copyF01、全圖／底稿分開。原ATLAS-V001/V002資料完整保留。瀏覽器已實測2版本16格及各8相位、原SW對照、原生／全圖、1280/390；5草稿30PNG、搜尋與20份複製文案一致。26份MD來源與7張SVG流程可讀。

P005一TXT（FB+3Threads）及六PNG1080×1350同層，25來源hash、來源誤標修正、原卡及檢查歷史留publications。原Astra已核可為本機草稿；第2卡圖說句號單獨折行為非阻擋排版瑕疵。發布ledger未更動，5篇均draft，新sprites/動畫作者尚未驗收。

guard標準unittest8項、exporter6項含同向雙job來源／guide配對及目的地保護通過。兩張模型raw、實際call script與exact tool artifact byte-copy均保存；hold active且原bytes99aae已恢復，layer持續暫緩。臨時CLIstreams與重播輸出忽略，必要來源／原圖／收據均在正式evidence。

封存後的C001及52張PNG／兩APNG逐位元重播結果見 [最終核對](final-verification.json)。這是確定性抽格重播，不是未知模型seed下的重新生成。後續固定W導引、比較身份參照中的姿勢資訊，另立contract／預審／allowance；本輪不提升新配方。
