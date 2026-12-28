# 實際目錄、來源與改名銜接

文件 ID：SPRITE-LAB-MAP-001｜版本 1.9｜2026-12-28｜狀態 CURRENT STRUCTURE｜分類：內部工程｜維護 root。

## 主入口與權威

2026-12-28新增 `sprite-mesh-lab`（mesh／M系列），權威仍由registry取得。來源圖只引用Pose Lab，對照只引用Layer Lab的R051；剪裁設定、零件與補畫遮罩、動作、輸出格、量測及判讀在該Lab的research。只需要Python、numpy、Pillow；影片另需ffmpeg；日誌影片以Git LFS保存在該Lab的devlogs，其他影片不進Git。日誌頁由該Lab的tools/devlog.py產生，不用共用的devlog_series.py。入口見[Mesh Lab](../sprite-mesh-lab/00_START_HERE.md)。

2026-12-17新增 `sprite-comfyui-lab`（comfyui／U系列），權威仍由registry取得。`runtime/ComfyUI`是忽略的官方checkout，`runtime/venv`是隔離依賴；實際版本／環境、workflow UI／API JSON、node schema、模型與自訂節點hash及所有實驗結果歸該Lab的research。新Lab沒有evidence目錄；軟體下載不等於模型可跑或人物方法通過。入口見[ComfyUI Lab](../sprite-comfyui-lab/00_START_HERE.md)。

整個 Sprite Lab 的經驗提煉統一保留於 repo 根目錄 `evidence/`，入口為 `evidence/README.md`。此處放跨 Lab 案例、去識別候選、來源 hash 與演化對照；原始 experiments、提示詞、原圖、圖層、檢查和製作來源保留在各 Lab 的 research/；日誌文圖仍在 devlogs/。各 Lab 不再建立 evidence/。原先混用名稱的 research/evidence 邊界依 ADR-004 更正；根 evidence 只管技能蒸餾。去識別候選、人工隱私審查、正式 Eval 與 Skill 採用分開記錄。

| 資料 | 當前權威與位置 | 相依投影／更新觸發 |
| --- | --- | --- |
| Lab、大主題、入口 | lab-registry.json；root 維護 | LAB_GOVERNANCE.md、各 Lab 入口；組織變更時核對 |
| 本機可複製文稿 | sprite-layer-lab/devlogs/Lnnn_主題/發文內容.txt；作者修改優先 | devlog_series.py 刷新網頁、manifest、metadata；不回寫 TXT |
| 本機配圖 | 同一篇資料夾的六張 PNG | 網頁連結與 SHA256SUMS；修改前保存原位元組 |
| 文章身分與來源 | devlogs/series.json、evidence/publications/LAYER-SERIES/posts/Lnnn/post.json | 單一 reader；不把內部製作欄位整份嵌進 HTML |
| 發布確認 | evidence/publications/DEVLOG-20261126/publication-status.json | 發布紀錄.md、manifest、HTML、private metadata；只依使用者確認 |
| 原始研究 | evidence/experiments/R000～R016、各自 frozen inventory | 不隨日誌搬動或更改；歷史路徑與 hash 保留原意 |

本節表內歷史 evidence 路徑現以 sprite-layer-lab/research 取代；物理權威見 registry 的 research_root，歷史資料字串不回寫。每篇只有一份 TXT 和六張 PNG，沒有 images/ 或其他附檔；各篇同層，實際篇數依 series.json。layer 日誌唯一網頁為 devlogs/index.html。其他 Lab 日誌各自獨立，未執行的系列維持零生成狀態。

## 工具責任與路徑消費者

- `python tools/devlog_series.py`：先檢查完整輸入，再更新單一閱讀頁、metadata、manifest、CSV、發布表、使用方式及校驗和。`--check` 唯讀檢查是否過期。TXT、PNG 不寫入。
- `python tools/validate_labs.py`：依 registry 檢查全部系列、共同對照草案及已採 flat 格式的完整投影；缺圖、重複身分、外部路徑、額外文章目錄會失敗。
- `python tools/initialize_labs.py`：只補缺少的初始結構；不再為完成文章補 README、post.json 或 images/。
- `python tools/devlog_format.py`：檢查當前文章的系列標題；須明確 --apply 才寫文，正文及 hashtags 保留。此次搬移未改任何 TXT。
- 兩個 publication job 的 `package.py` 與舊 `sync_publication.py`：相容入口，轉呼叫統一刷新，不回寫歷史製作收據，也不重建日期批次或 ZIP。
- DEVLOG-20261126 的 build/compile/prepare/finalize：歷史一次性初始化器保留程式，但明確拒絕執行；改用統一刷新。舊作者基準與來源仍由 Git 及原收據追溯。
- DEVLOG-20261127-LAYER/build.py：保留唯讀重查與作者保護函式；--write 已退役，避免逐篇覆寫與更動歷史收據。
- 兩個 `render-cards.mjs`：產出到同層文章資料夾，覆寫前先備份原 PNG 和 SHA；本次未執行重繪。Node renderer 從 layer 根目錄執行。
- `node tools/qa_layer_series.mjs <新收據目錄>`：實際瀏覽器檢查全部圖片、複製、搜尋及手機寬度；`qa_multilab.mjs` 依 registry 檢查全部系列標題。舊 qa-package 轉呼叫前者。
- `tools/repository_audit.py`：由 registry／series 動態取篇數，核對實驗凍結檔、日誌 hash 與納管位元組；不是美術驗收。

## Pose Lab（2026-11-30 開始研究）

`sprite-pose-lab` 的 R001 在同一 SE/F05 比較骨架與骨架加體積圖，兩組均生成完整人物；不是跨 Lab 的 CMP001。現行方法／計畫為 METHOD-P／PLAN-P，實際原圖、prompt、參考 hash、preflight、失敗與覆核保存在 evidence/experiments/R001。原 Luna／Astra 繼續沿用；兩個 pose-only allowance 使用後關閉並逐位元恢復父 hold，layer 研究仍暫緩。

viewer/index.html 配同一 catalog.json，8767 只服務 pose Lab（含自己的 research，舊 /evidence 路由限定到同一 Lab）。日誌採 flat-post-files-v1，由 `tools/devlog_series.py --lab pose` 刷新單一 reader；P001 起編，發布 ledger／metadata 在 evidence/publications/POSE-SERIES。舊空系列的 series.json 與 index.html 位元組留在該處 initialization-before，不回寫為曾有研究成果。P001 的文章／六圖生成器是 evidence/publications/POSE-R001-P001/build.py，真實原圖與固定展示裁窗另列，不用產圖模型假造證據。

## Video Lab（2026-11-30 新增）

`sprite-video-lab` 管關鍵幀控制影片與原始 PTS 抽幀，入口為 00_START_HERE.md、METHOD.md、EXPERIMENT_PLAN.md。R001 只是未凍結首幀／首尾幀對照，沒有生成；templates 保存關鍵幀與逐格契約。初始化過程、檢查及 Astra 意見在 evidence/initialization/VIDEO-INIT-20261130。組織決策見 [ADR-003](decisions/ADR-003-video-lab.md)。

研究閱讀頁是 viewer/index.html，服務 127.0.0.1:8766 且僅暴露本 Lab；不影響 layer 8765。獨立日誌 devlogs/index.html 沿用 `tools/devlog_series.py --lab video` 產生，V 系列從 001 起、目前零篇。metadata 與發布 ledger 在 evidence/publications/VIDEO-SERIES，路徑權威為 registry。共用產生器依系列產生使用說明，layer 文圖及原投影不變。下面各 R 輪段落仍是當時歷史紀錄，非目前總數。

## 遷移與恢復

MLAB-001 記錄第一次搬目錄與統一大主題；當時的 22 張封面曾重繪，歷史收據維持原樣。

MLAB-002 記錄同層文圖整合，before.json 保存來源 commit、原路徑、新路徑與 231 份受保護檔案的 SHA。33 TXT、198 PNG 全部只搬移，位元組不變。原日期批次的輔助檔移到 evidence/publications/DEVLOG-20261126/layout-archive-MLAB-002，以 .snapshot 標示當時投影。詳見 [流程紀錄](migrations/MLAB-002/WORKFLOW.md)。

恢復時先按 before.json 的 commit/path 讀取原始物件，另開可審閱變更，不直接 reset／clean 工作目錄。組織規則見 [ADR-001](decisions/ADR-001-multi-lab-and-devlogs.md)；其日期批次布局由 [ADR-002](decisions/ADR-002-flat-layer-devlogs.md) 取代，其他多 Lab 邊界維持。

## R017現行研究與流程閱讀

METHOD0.17新增警示定位解讀，R017保留四格實圖、人工已知答案與覆核紀錄。R017-DIAG僅為新增診斷入口，顯示的64格仍是原R016試作。日誌增至L034，發布仍依原ledger。

`tools/build_workflow_report.py`的歷史一輪初始化副作用已移除，現在只讀`evidence/workflows/report-sources.json`列出的Markdown，更新既有workflow-content.html／workflows.html。來源文件不寫入；R017保存舊工具快照。`build_stage_board.py`仍按逐步事件產生階段投影。

R018～R021的固定來源對照與局部材質候選均未取代A，方法0.18管理病灶覆蓋、造型與當次配方的真實hash/read-list。L035將四輪合成一篇案例；凍結的renderer版本存evidence/publications/shared-renderers/<sha>.js，current render.js仍是唯一維護來源，快照不是另一份可編輯規格。

R022新增完整持劍臂的上下文對照，2call／2raw、兩組來源退回。METHOD0.19管代理點語義、來源先驗與計算／採用分欄；L036記錄本格結果。viewer的source_only與primary_label只區分來源預覽與最終合成，不授予美術接受；同一catalog仍為入口。角色會話保持原ID，CLI writer衝突改經同一GUI writer恢復；兩個實際imagegen程式與模型配置留在各attempt的selected-execution-evidence.json，不複製整份私人會話。


R023／R024保留四張完整來源原圖，全部未採用；METHOD0.20管理輸入呈現、同軸刃柄比例診斷與實際JS loader映射，沒有新美術升格。L037合一篇，系列37篇／222圖、01～06已發布不變；viewer同入口可選R023-A/C與R024-A/D，只顯示單格失敗來源及參考／三底／量測，不冒充新動畫。流程來源77份，凍結輪次C001不回寫。


R025完整來源視窗對照未採用，METHOD0.21只採固定逆映射與未知點依賴處理。L038為38篇／228圖中的新草稿；01～06發布紀錄不變。原生source-only入口與canonical固定單位診斷分開，輸入ROI與展示裁窗分開；V的null袖根不會被展示裁窗或bbox補造。

## Pixel Lab 與工具調查（2026-12-15）

`sprite-pixel-lab` 的原始研究在 `research/`；共用工具調查整合於 `docs/pixel-art-tools/`，不保留根 `doc/`。X 系列使用 registry、flat-post-files-v1 與單一 devlogs/index.html。R001 重用 Pose 來源做固定像素轉換，0 次新 API；原生 headless 擷取與網頁投影分開。研究頁由 serve_viewer.py 在 127.0.0.1:8769 服務，只暴露本 Lab。新 Lab 沒有歷史 evidence 路徑，不增加舊路徑解析授權。

同日使用者澄清主線為AI搭建／操作像素工具直接繪製，不限產圖模型。`EXPERIMENT_DEFINITION.md`管研究定義，`STYLE_TARGET.md`是待選角色樣式草案：先正面候選與細緻度，再四方向動作，穩定才八向。R001／X001保留其原方法，舊入口／METHOD／PLAN／registry／治理／viewer hash與快照在 `research/amendments/PIXEL-SCOPE-20261215`。NES／SNES／後期的共用範例在 `docs/pixel-art-tools/`，正式繪圖來源和修訂仍留Lab/research。
