# Sprite Lab

白髮劍士的 2D 精靈圖方法研究：分層生成、骨架引導整圖、解剖參考、關鍵幀影片轉精靈圖與跨方法比較。

**授權範圍：** [MIT License](LICENSE) 只適用於 Cloud Hsu 有權授權的程式碼，例如檢視器程式、腳本和測試。角色圖、精靈圖、動畫、影片、參考素材、提示詞、研究紀錄與開發日誌均不在 MIT 授權範圍內；同一檔案內嵌的文章與素材也不因此取得 MIT 授權。第三方內容依其原授權。未另行標示的非程式內容，公開供閱讀，不在此授予額外重用權限。

規範入口：[LAB_GOVERNANCE.md](LAB_GOVERNANCE.md) · [Lab 索引](lab-registry.json) · [工作規則](AGENTS.md) · [結構與遷移](docs/ARCHITECTURE_AND_FILE_MAP.md)。

共用[產圖模型資料](image-models/README.md)：模型差異、價格、帳號／API 條件及本專案實際存取驗證，與各 Lab 的方法驗證分開。

整個專案的可轉移經驗放在根目錄 [evidence](evidence/README.md)：只放技能演化蒸餾案例、來源對照與待審資料；原圖、提示詞、圖層、實驗配方和檢查等原始研究都留在各 Lab 的 research/。首批提煉為待審素材，不代表 Skill 已修改或通過行為驗證。

| 系列 | 實驗入口 | 獨立日誌網頁 |
| --- | --- | --- |
| 分圖層生成 | [layer](sprite-layer-lab/00_START_HERE.md) | [layer 日誌](sprite-layer-lab/devlogs/index.html) |
| 骨架引導整圖 | [pose](sprite-pose-lab/00_START_HERE.md) | [pose 日誌](sprite-pose-lab/devlogs/index.html) |
| 解剖結構與姿勢 | [anatomy](sprite-anatomy-lab/00_START_HERE.md) | [anatomy 日誌](sprite-anatomy-lab/devlogs/index.html) |
| 關鍵幀影片轉精靈圖 | [video](sprite-video-lab/00_START_HERE.md) | [video 日誌](sprite-video-lab/devlogs/index.html) |
| AI 像素繪圖與動作驗證 | [pixel](sprite-pixel-lab/00_START_HERE.md) | [pixel 日誌](sprite-pixel-lab/devlogs/index.html) |
| ComfyUI 工作流與版本驗證 | [comfyui](sprite-comfyui-lab/00_START_HERE.md) | [ComfyUI 日誌](sprite-comfyui-lab/devlogs/index.html) |
| 單張原圖拆件動畫 | [mesh](sprite-mesh-lab/00_START_HERE.md) | [mesh 日誌](sprite-mesh-lab/devlogs/index.html) |
| 方法比較 | [comparisons](comparisons/00_START_HERE.md) | [比較日誌](comparisons/devlogs/index.html) |

各系列日誌網頁可直接用瀏覽器開啟，篇數與草稿／發布狀態由各系列閱讀頁及 series.json 取得。pose 正在製作八動作八方向；2026-12-07補齊受擊東向，受擊已有八向診斷動畫。跑步四欄兩圖試驗保住完整靴刃，但跨來源接點仍須核人物尺度及步態，見 [MOTION-004](sprite-pose-lab/research/production/MOTION-004-20261207/WORKFLOW.md)。可選診斷槽包含已知失敗，不能當作合格動畫數；64段尚未完成，作者尚未驗收新批次。anatomy、video 和 CMP001 尚未執行獨立方法驗證；video 沒有影片或 sprite 產物。共用輸入見 [shared](shared/README.md)。

pixel先研究AI搭建／使用像素繪圖工具；R002一般比例與R003 Q版已有原生正面候選，樣式待選，再做N/E/S/W四向動作，穩定後才八向。見 [實驗定義](sprite-pixel-lab/EXPERIMENT_DEFINITION.md) 與 [紅白機／超任／後期參考](docs/pixel-art-tools/PIXEL_ART_REFERENCES.md)。操作教學排X001，R001縮圖日誌順延X002，保留原稿與編號對照，不把縮圖當直接繪製。

2026-12-17建立 `sprite-comfyui-lab`，官方ComfyUI釘選v0.49.0、commit `81ede5430d11d1b4020e8bf0d84fbf990896696e`，隔離CPU環境。研究頁 <http://127.0.0.1:8770/viewer/>；R003以SDXS完成兩張512²原圖，服務端5.320／3.634秒，使用者均因臉部歪斜不採用，素材接受0/2；逐次RAM量錯程序已留更正。U001一篇草稿、六圖，已補回饋且未發布。程式／權重／環境不進Git；i7-1165G7／約32GB RAM／Iris Xe的GPU／FLUX仍未實測。[最新使用者回饋](sprite-comfyui-lab/research/reviews/OWNER-20261217-01/RESULTS.md) · [imagegen局部修圖技能查證](image-models/IMAGEGEN_LOCAL_EDIT_CAPABILITIES.md)。

2026-12-28建立 `sprite-mesh-lab`：每個方向只用一張現成待機圖，剪開後繞關節揮砍，不呼叫圖片模型。R002八方向為3可用、4可用但有瑕疵、1（西）單張圖做不到；AI看圖判讀，作者尚未驗收。[M001](sprite-mesh-lab/devlogs/index.html)以影片當日誌（Git LFS，未發布）。研究頁 <http://127.0.0.1:8771/viewer/>。[結果與Layer逐格並排](sprite-mesh-lab/research/experiments/R002/RESULTS.md)。同日加做多張關鍵圖（M002／R003）和[換圖會不會跳](sprite-mesh-lab/research/experiments/R004/RESULTS.md)（M003／R004）：三張整張圖各自剪開再接，會跳的換圖從16次降到1次，只看8格沒有比Pose原本的8格好。再做[肩甲怎麼貼著身體轉](sprite-mesh-lab/research/experiments/R005/RESULTS.md)（M004／R005）：照畫好的肩甲量出來的角度轉最貼。又做[原本8格當關鍵圖、只補中間](sprite-mesh-lab/research/experiments/R006/RESULTS.md)（M005／R006）：56個空檔補了54個，畫好的手、肩甲、頭都留著；和[手臂抬起來誰蓋住誰](sprite-mesh-lab/research/experiments/R007/RESULTS.md)（M006／R007）：照原圖讓前臂蓋住肩甲。

- [專案入口與目前狀態](sprite-layer-lab/00_START_HERE.md)
- [實驗方法](sprite-layer-lab/METHOD.md)、[文件與證據治理](sprite-layer-lab/GOVERNANCE.md)
- [實驗歷史](sprite-layer-lab/research/experiments/)、[後續補充與更正](sprite-layer-lab/research/amendments/)
- [Facebook／Threads 日誌預覽](sprite-layer-lab/devlogs/index.html)：每個主題一份 TXT、六張 PNG。[發布紀錄](sprite-layer-lab/devlogs/發布紀錄.md)依使用者確認投影，不記錄發布時間與貼文連結。全部本機素材採統一系列主題，與線上貼文修訂分開。
- [後續研究與日誌規劃](docs/後續研究與日誌規劃.md)：分層效益、檢查漏報、遊戲尺寸、動作擴充，以及現有素材可寫的題目。
- [Git 納管與目錄更名紀錄](docs/repository-management.md)

在 `sprite-layer-lab` 內執行 `python serve_viewer.py`，再開啟 <http://127.0.0.1:8765/viewer/>，即可使用同一個網頁切換版本、方向、逐格、動畫與圖層。日誌的 `index.html` 可直接用瀏覽器開啟。

在 `sprite-video-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8766/viewer/> 查看關鍵幀、影片與抽幀研究流程；目前顯示初始化與未開始階段，尚無可播放成果。兩個服務各自只暴露自己的 Lab。

在 `sprite-pose-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8767/viewer/> 切換動作、版本、八方向、原生格、來源圖集、底稿與動畫，亦可查看實際產圖次數與工具耗時。P 系列日誌使用自己的同一份閱讀頁。layer 研究目前依使用者要求暫緩，入口的後續規劃保留。

本倉庫保存正式實驗資料與日誌；瀏覽器快取、執行中的 PID／連線狀態與 Python 快取不納管。歷史記錄內的舊絕對路徑保留為當時的事實，未批次取代。封存與技術檢查通過不代表角色美術或整段動畫已獲使用者驗收。

2026-12-15：[GPT 2.6 兩難格十二候選結果](sprite-pose-lab/research/experiments/R040/RESULTS.md) · [Pixel art／2D 遊戲工具調查](docs/pixel-art-tools/README.md)。兩者分開記錄：R040 有實際回圖，工具調查尚未測新服務。
