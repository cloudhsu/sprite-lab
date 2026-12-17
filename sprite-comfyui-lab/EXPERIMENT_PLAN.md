# 初始實驗計畫

文件ID：COMFY-PLAN-001｜v0.1｜2026-12-17｜PLANNED_NOT_RUN。

| 順序 | 問題 | 固定／對照 | 門檻 |
| --- | --- | --- | --- |
| 環境驗證 | 官方版本與本機服務是否相符？ | 下載tag／commit、依賴lock、CPU啟動、GET system_stats/object_info | 只做啟動與讀取，0graph／0模型／0人物圖 |
| R001 | 圖片讀入、alpha與輸出能否保留？ | 同一張既有128² RGBA，原檔vs ComfyUI讀入／重組alpha／儲存 | workflow／版本先凍結；比尺寸與逐像素差，不自動接受圖片 |
| R002 | ComfyUI後製是否能對應既有Python基準？ | 同raw／固定bbox尺寸origin／色盤／alpha，節點或既有Python配方 | 先驗節點實際取樣規則；不同algorithm不能假稱BOX一致 |
| R003 | 一個小型開放模型在此CPU環境能否完成？ | 固定512級小案例，明列model/encoder/VAE/licence、seed、執行上限 | 另選模型並凍結預算；未下載／未執行，不直接上FLUX大量產圖 |
| R004 | 參照／姿勢控制與workflow拆分 | 在能完成的模型／硬體上，一次只比較一項context或控制訊號 | 根據R001–3與作者結果再排；跨Lab結論歸comparisons |
| 後續 | 同風格四向與完整動作 | 先同題正面／單向代表格，再四向；穩定後才八向 | 不從軟體下載或單格好看推成動作產線驗證 |

本次安裝不執行R001–R004，也不下載FLUX權重。已觀測Iris Xe與約32GB系統RAM，CPU／量化模型能否載入及速度仍需實測。較大的FLUX不作本機主線；可先在此設計工作流／後製，之後依可用backend另鎖環境。不同backend是不同實驗條件。

各輪先保存本機確切版本與模型、workflow／node schema及輸入hash，不自動沿用v0.49.0到未來輪次。原active generation-hold和目的地保護繼續有效。
