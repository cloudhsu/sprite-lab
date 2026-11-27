# Sprite Lab

白髮劍士的 2D 八方向分層精靈圖實驗。保存方法演化、提示詞、原始回圖、完整圖層、定位與遮擋配方、合成結果、逐格動畫、失敗案例、程式檢查與人工回饋。

- [專案入口與目前狀態](sprite-layer-lab/00_START_HERE.md)
- [實驗方法](sprite-layer-lab/METHOD.md)、[文件與證據治理](sprite-layer-lab/GOVERNANCE.md)
- [實驗歷史](sprite-layer-lab/evidence/experiments/)、[後續補充與更正](sprite-layer-lab/evidence/amendments/)
- [Facebook／Threads 日誌預覽](實驗日誌_FB_Threads_20261126/index.html)：22 個主題，每個主題一份 TXT、六張 PNG。[發布紀錄](實驗日誌_FB_Threads_20261126/發布紀錄.md)：01～06 的 Facebook、Threads 均已發布，還有 16 篇草稿；不記錄發布時間與貼文連結。
- [後續研究與日誌規劃](docs/後續研究與日誌規劃.md)：分層效益、檢查漏報、遊戲尺寸、動作擴充，以及現有素材可寫的題目。
- [Git 納管與目錄更名紀錄](docs/repository-management.md)

在 `sprite-layer-lab` 內執行 `python serve_viewer.py`，再開啟 <http://127.0.0.1:8765/viewer/>，即可使用同一個網頁切換版本、方向、逐格、動畫與圖層。日誌的 `index.html` 可直接用瀏覽器開啟。

本倉庫保存正式實驗資料與日誌；瀏覽器快取、執行中的 PID／連線狀態與 Python 快取不納管。歷史記錄內的舊絕對路徑保留為當時的事實，未批次取代。封存與技術檢查通過不代表角色美術或整段動畫已獲使用者驗收。
