# Sprite Lab

白髮劍士的 2D 精靈圖方法研究：分層生成、骨架引導整圖、解剖參考、關鍵幀影片轉精靈圖與跨方法比較。

規範入口：[LAB_GOVERNANCE.md](LAB_GOVERNANCE.md) · [Lab 索引](lab-registry.json) · [工作規則](AGENTS.md) · [結構與遷移](docs/ARCHITECTURE_AND_FILE_MAP.md)。

整個專案的可轉移經驗放在根目錄 [evidence](evidence/README.md)：涵蓋各 Lab、美術流程、共用工具與治理；原始實驗仍在各 Lab。首批提煉為待審素材，不代表 Skill 已修改或通過行為驗證。

| 系列 | 實驗入口 | 獨立日誌網頁 |
| --- | --- | --- |
| 分圖層生成 | [layer](sprite-layer-lab/00_START_HERE.md) | [layer 日誌](sprite-layer-lab/devlogs/index.html) |
| 骨架引導整圖 | [pose](sprite-pose-lab/00_START_HERE.md) | [pose 日誌](sprite-pose-lab/devlogs/index.html) |
| 解剖結構與姿勢 | [anatomy](sprite-anatomy-lab/00_START_HERE.md) | [anatomy 日誌](sprite-anatomy-lab/devlogs/index.html) |
| 關鍵幀影片轉精靈圖 | [video](sprite-video-lab/00_START_HERE.md) | [video 日誌](sprite-video-lab/devlogs/index.html) |
| 方法比較 | [comparisons](comparisons/00_START_HERE.md) | [比較日誌](comparisons/devlogs/index.html) |

各系列日誌網頁可直接用瀏覽器開啟，篇數與草稿／發布狀態由各系列閱讀頁及 series.json 取得。pose 已開始 R001：同一 SE/F05 的骨架／骨架加體積參考，各生成一張完整人物；結果與限制見該 Lab，不等於人物驗收或動畫完成。anatomy、video 和 CMP001 目前只有初始結構，尚未執行新生成或方法驗證；video 沒有影片或 sprite 產物。共用輸入見 [shared](shared/README.md)。

- [專案入口與目前狀態](sprite-layer-lab/00_START_HERE.md)
- [實驗方法](sprite-layer-lab/METHOD.md)、[文件與證據治理](sprite-layer-lab/GOVERNANCE.md)
- [實驗歷史](sprite-layer-lab/evidence/experiments/)、[後續補充與更正](sprite-layer-lab/evidence/amendments/)
- [Facebook／Threads 日誌預覽](sprite-layer-lab/devlogs/index.html)：每個主題一份 TXT、六張 PNG。[發布紀錄](sprite-layer-lab/devlogs/發布紀錄.md)：01～06 的 Facebook、Threads 均已發布；其餘狀態依現行投影，不記錄發布時間與貼文連結。全部本機素材採統一系列主題，與線上貼文修訂分開。
- [後續研究與日誌規劃](docs/後續研究與日誌規劃.md)：分層效益、檢查漏報、遊戲尺寸、動作擴充，以及現有素材可寫的題目。
- [Git 納管與目錄更名紀錄](docs/repository-management.md)

在 `sprite-layer-lab` 內執行 `python serve_viewer.py`，再開啟 <http://127.0.0.1:8765/viewer/>，即可使用同一個網頁切換版本、方向、逐格、動畫與圖層。日誌的 `index.html` 可直接用瀏覽器開啟。

在 `sprite-video-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8766/viewer/> 查看關鍵幀、影片與抽幀研究流程；目前顯示初始化與未開始階段，尚無可播放成果。兩個服務各自只暴露自己的 Lab。

在 `sprite-pose-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8767/viewer/> 切換 R001 兩組的姿勢參考、原生完整人物、底色與骨架畫布對照。P 系列日誌使用自己的同一份閱讀頁。layer 研究目前依使用者要求暫緩，入口的後續規劃保留。

本倉庫保存正式實驗資料與日誌；瀏覽器快取、執行中的 PID／連線狀態與 Python 快取不納管。歷史記錄內的舊絕對路徑保留為當時的事實，未批次取代。封存與技術檢查通過不代表角色美術或整段動畫已獲使用者驗收。
