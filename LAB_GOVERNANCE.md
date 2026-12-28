# Sprite Lab 多系列實驗與日誌規範

文件 ID：SPRITE-LAB-GOV-001｜版本 1.11｜2026-12-28｜狀態 ACTIVE／組織與紀錄規則｜維護 root｜方法與美術接受：使用者。

本文件管理跨 Lab 分工、命名、來源、日誌與檢視政策。各 Lab 的 METHOD、實驗契約及凍結證據繼續管各自方法；建立目錄不代表方法已驗證。實際目錄與大主題唯一索引為 [lab-registry.json](lab-registry.json)。

## Lab 與資料歸屬

| Lab | 責任 | 日誌前綴 |
| --- | --- | --- |
| layer／sprite-layer-lab | 分層生成、定位、遮擋與合成 | L |
| pose／sprite-pose-lab | 骨架／姿勢導引的完整人物及圖集 | P |
| anatomy／sprite-anatomy-lab | 解剖參考、掌向、左右腳與檢查方法，供各生成方法引用 | A |
| video／sprite-video-lab | 關鍵幀控制影片、原始時間戳抽幀、去背及 sprite 動畫驗證 | V |
| pixel／sprite-pixel-lab | AI操作像素工具繪製角色，正面選風格、四向動作穩定再擴八向 | X |
| comfyui／sprite-comfyui-lab | 節點工作流、模型／軟體版本鎖定、參照控制與可重現精靈圖製作 | U |
| mesh／sprite-mesh-lab | 單張現成完整圖剪件、補被遮住的部分、關節轉動與網格變形做動作，不呼叫圖片模型 | M |
| comparison／comparisons | 固定案例、跨方法比較與統計 | C |

實驗與文章分別以 `(lab_id, experiment_id)`、`(lab_id, post_id)` 識別。每項資料有一個主要歸屬，跨 Lab 用路徑、版本及 hash 引用；shared 管共用來源和格式，不抄出另一份可漂移的當前規格。

pixel 於 2026-12-15 建立，同日依使用者澄清，主線為AI搭建並操作像素工具直接繪製完整美術，不以產圖模型為必要條件。先驗工具及同角色正面候選，再選傳統像素風格／原生細緻度，之後做N/E/S/W四向動作，穩定後才擴八向。Pyxel供繪圖API與顯示驗證，與雲端PixelLab分開。R001重用Pose素材縮圖是已完成的前處理實驗，凍結結果和X001文圖不改寫；AI直接繪圖、產圖模型、像素轉換、靜態／headless／實機驗證分別記錄。固定畫布、錨點與時間軸，不能逐格置中消除漂移。共用工具和NES／SNES／後期參考集中既有 `docs/pixel-art-tools/`；定義與選風格紀錄在pixel Lab，不另設根 `doc/`。

專案根目錄 `image-models/` 保存共用產圖模型名稱、價格、使用條件、官方能力及本地存取狀態；它不是新 Lab。API 存取測試的提示詞、原始回圖／失敗及收據放在 `comparisons/research/model-access/`，人物方法實驗繼續歸各 Lab/research。官方支援、離線封包有效、實際回圖、特定功能驗證及作者接受分層；金鑰只從使用者授權的專案外來源讀取，不納入 Git、提示詞或收據。

2026-12-17新增ComfyUI Lab（U系列）。ComfyUI是工作流執行器，實際影像模型另記；每輪固定ComfyUI版本號／Git commit／dirty、frontend、Python／Torch與依賴lock、硬體／backend、UI workflow與API prompt／node schema的hash，以及所有模型／自訂節點的版本、來源與授權。下載程式、環境可啟動、graph可執行、產圖及美術接受是不同階段。`runtime/`放可重建的第三方程式、依賴、權重與快取且忽略版控；正式版本／執行／失敗收據與實驗原圖保存本Lab/research。新Lab不解除generation-hold，不把Luna內建產圖冒稱ComfyUI結果。跨Lab結論歸comparisons，共用來源只引用不搬走。

2026-12-28新增Mesh Lab（M系列）。每個方向先只用自己那一張現成圖剪件做動作，補畫由程式完成並另存遮罩；借用其他方向或加圖時另立組別與分母。不換手、不鏡像、不縮短劍或手臂、不逐格縮放。產圖不屬於本Lab現行方法，generation-hold不變。與Layer的優劣結論歸comparisons。M系列依使用者2026-12-28指示以720p影片當日誌，不寫TXT長文，可附直式Reels與六張圖；影片只在本Lab用Git LFS，日誌頁與發布紀錄由該Lab的tools/devlog.py產生，發布狀態仍只依使用者確認。

## 實驗紀錄

原始研究保存在各 Lab 的 `research/`：包含 experiments、原圖、失敗、prompt、圖層、mask、座標、配方、檢查、reviews、checkpoints、日誌來源與製作紀錄。物理路徑唯一權威為 registry 的 `research_root`。根目錄 `evidence/` 只放技能演化蒸餾的案例、去識別候選、來源版本／hash 對照及其審查；原始研究中的佐證檔不因名稱含 evidence 就搬進蒸餾區。

2026-12-07曾誤把全部研究搬到根 evidence，當日已在未提交狀態更正，原始資料歸回各 Lab 的 research。各 Lab 的舊 evidence 名稱移除；內容、凍結收據及作者文圖不改，舊 path 字串由限定範圍的讀取解析器和本機 HTTP 路由相容。新產圖仍須綁定實際存在的本輪物理參照及新目的地，不能沿用舊字串冒充。決策與逐檔清單見 [ADR-004](docs/decisions/ADR-004-evidence-and-research.md) 及 [遷移紀錄](docs/migrations/EVIDENCE-001-20261207/WORKFLOW.md)。

每輪在呼叫前凍結 contract、固定與改動因素、角色／姿勢／相機輸入、判準、呼叫預算、重試及停止條件。每步完成、失敗或改案即記 workflow event，連到實際 prompt、原圖、圖層、mask、座標、合成、檢查和回饋。

方法提案、執行、機械檢查、AI 判讀、使用者接受、封存及 Skill 採用分欄。未知或正確遮住不冒充已觀測解剖通過；骨架底圖正確不等於生成的人物正確。固定案例、候選格、產圖呼叫、圖層、獨立 PNG、方向動畫和接受次數分開計。

video 另存實際影片呼叫／原片／失敗、模型可取得資訊、關鍵幀來源與 hash、原始 PTS、解碼幀、mask、選格、定位及遊戲曝光時間。影片順暢不等於 sprite 可用，多個抽幀不當成多次獨立生成成功；修補前後分欄。影片角色與模型未確認時只建立草案，不藉新 Lab 繞過既有保護。詳見 [ADR-003](docs/decisions/ADR-003-video-lab.md)。

凍結 experiments、checkpoints、raw 及歷史 receipt 不覆寫、不因目錄更名批次換字；更正以 amendment 追加。新 Lab 不自動取得產圖執行能力，也不繞過 generation-hold、既有角色會話及輸出目的地保護。

## 日誌與統一大主題

每個 Lab 的日誌放自己的 devlogs，跨方法結論放 comparisons/devlogs。每個系列有獨立 index.html；一個系列內維持一個入口，不為每篇／每版再建立獨立預覽網站。實驗動畫檢視仍沿用共同入口的設計方向，與社群日誌網頁分開。

系列大主題由 lab-registry.json 定義。Facebook 文稿開頭、Threads 主文及封面均顯示同一大主題；每篇保留自己的子標題。此格式適用全部本機素材，包含已發布的本機文稿與封面。原角色圖及原始研究證據不為排版改動。

2026-12-09 起，Facebook 文稿及 Threads 主文的標頭統一為 `【系列大主題-篇號】`，例如 Layer 第 11 篇為 `【2D 精靈圖研究｜分圖層生成實驗-11】`；篇號依各系列 post_id 的數字部分，不補前導零。閱讀網頁每篇也顯示此標頭。registry 的大主題、子標題及既有封面保持各自用途；本次授權只改本機文稿標頭與網頁投影，不代表線上已發布貼文同步變更。批次變更及逐稿前後 hash 見 [標頭調整紀錄](docs/migrations/DEVLOG-HEADINGS-20261209/README.md)。

每篇新成稿為一份 UTF-8 TXT（給作者閱讀的實驗敘事／Facebook、Threads主文及回覆、可選Instagram貼文文案）、六張1080×1350 PNG；不另為Muse新增Markdown。來源和檢查留research。真正研究圖與概念插畫標示清楚；尚未製作的初始目錄標NOT_WRITTEN，不當完成稿。

2026-12-13 起，各系列封面（01_主題封面.png）右上角附 CloudBox logo（`shared/brand/`），由 `tools/add_cover_logo.py` 就地合成、不另存副本；新封面產生後執行同一工具。已發布篇的本機封面因此與線上不同，線上貼文不同步。見 [封面 logo 紀錄](docs/migrations/COVER-LOGO-20261213/README.md)。

每篇日誌的 Facebook 文稿及 Threads 最後一則回覆，文末各附一行 `Sprite Lab：https://github.com/cloudhsu/sprite-lab`。此為倉庫入口，並非發布紀錄的貼文連結；本機文稿補連結不表示同步已發布貼文。

發布狀態只依使用者確認；不追蹤發布時間及貼文連結。01～06 已確認 Facebook、Threads 均已發布。本機統一格式不代表線上貼文已同步，修訂前素材由 Git 及遷移收據可追溯。

layer 日誌統一放在 sprite-layer-lab/devlogs，各篇採 Lnnn_主題資料夾。其他 Lab 依 registry 前綴各自從001起，video使用Vnnn。核心為發文內容.txt與六張PNG，文圖同層，不設images。2026-12-15使用者允許Muse既有／後續自行改寫的具名MD保留同層，供作者或代發代理讀：threads-rewrite／instagram-copy／dynamic-reel-caption／group-post-draft-YYYYMMDD.md與publishing-agent.md。它們只列來源連結／hash，不自動取代TXT或取得發布授權；其他製作資料仍歸research。每系列一份devlogs/index.html；篇數由series.json與實際素材取得。

series.json 管篇號及路徑；來源、審查與製作 metadata 放 sprite-layer-lab/research/publications/LAYER-SERIES/posts/Lnnn，不混入發文資料夾。現行刷新工具為根目錄 tools/devlog_series.py，只讀 TXT、PNG 與既有發布 ledger，生成網頁、目錄及狀態投影；不改文圖。舊 20261126-fb-threads 已整合移除，原批次輔助檔以 .snapshot 封存於該 Lab 的 research，見 [ADR-002](docs/decisions/ADR-002-flat-layer-devlogs.md) 及 [MLAB-002](docs/migrations/MLAB-002/WORKFLOW.md)。歷史證據繼續描述當時路徑。

上述 metadata 路徑為 layer；其他系列依 registry 的 post_metadata_root／publication_register。刷新 video 使用 `python tools/devlog_series.py --lab video`。新系列在有實測發現前維持零文章，不將初始化當成果日誌。

人手 TXT 是目前可複製文案來源。狀態同步不回寫 TXT，不重設作者基準；舊產生器尚未採納的手改須被重建保護攔住。固定 hashtag 沿用使用者稿件，不因套系列主題而改寫正文、作者改字或 hashtags。

## Git 與文件權威

正式實驗、日誌、失敗、來源及檢查進版控；瀏覽器快取、PID、連線狀態、Python 快取及可再建 ZIP 忽略。使用原始位元組，不對凍結檔換行正規化。目錄變動先記 before inventory，更新可執行消費者，核對移動與保留範圍後再提交。

本規範落實使用者對多 Lab、分系列日誌、全部素材統一大主題及 commit/push 的指示。原[規劃稿](docs/多Lab研究與日誌分流規劃.md)保留為設計輸入；目錄與日誌網頁分流以本規範為準。骨架、解剖學及 CMP001 的方法效果仍待實驗，不因規範生效而成為成功結論。

## 2026-12-15 Threads 新稿格式與協作

依使用者指定，新草稿可參照 Muse 的三段改寫：首段先放發現與小結論、具體問題，系列編號放段尾；第二段說方法並附倉庫連結；第三段寫必要限制、心得及一個主題 hashtag。新稿 metadata 使用 `threads_copy_format=muse-three-part-v1`，首段仍保留 `【系列大主題-篇號】 · 1/3`。舊格式繼續有效，reader 不改作者 TXT，既有 Muse 改寫稿與研究修改不當作可丟棄的生成快取。這是文案形式採用，不自動採納舊稿內容、發布狀態或方法驗收。

## 2026-12-15 三平台與發布紀錄

新稿的IG文案放同一TXT的Threads第三段之後，以22個═、`Instagram：貼文文案`、22個═分隔；舊篇沒有IG稿仍有效，不代作者批次補寫。Muse可在同篇持續改寫，當前作者TXT與具名草稿各自保留，不讓重建覆寫未採納手改。

全部Lab的發布紀錄MD／CSV以Facebook、Instagram、Threads三欄，✓表示已確認發布、-表示未發布；舊紀錄平台從未補明才顯?，不把未知算發布。已補明平台的後續事件可解決早先泛稱「已發布」的未知旗標，不能憑有IG稿就勾IG。網站checkbox是本機暫選，正式狀態只讀ledger；沒有發文或永久儲存作用。

ledger保留原事件，使用者可明示unpublished撤標，或具名三平台reset_all_platforms重設待重發。2026-12-15使用者要求Pose全系列待Muse重發，追加POSE-PUB-RESET-001，當時18篇三平台皆未發布；不代表撤下線上舊文。使用者另要求Pixel操作教學放第一篇，原未發布縮圖稿順延第二篇；舊稿與metadata保存在該系列history/RENUMBER-20261215，原始研究與既有收據不改寫。
