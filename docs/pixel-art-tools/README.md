# Pixel art／2D 遊戲美術工具調查

文件 ID：SPRITE-PIXEL-TOOLS-001｜版本 1.0｜查證日：2026-12-15（Asia/Taipei）｜狀態：官方文件調查完成、尚未實測候選服務｜維護：root 整合／pixel_tools_research 調查｜分類：內部參考資料，非採用決策或美術驗收。

這份資料初次調查回答「Python 能接什麼 pixel art 工具、哪些服務值得做下一輪 sprite 對照」。初次未具名時PixelLab列為候選，並非已確認的唯一工具；該次文件調查沒有安裝、登入、讀取金鑰、建立帳號、付費或產圖。

本目錄依使用者更正，整合在既有 `docs/pixel-art-tools/`。既有 GPT／Gemini 共用模型與實測狀態仍以 [image-models](../../image-models/README.md) 為準；此處不複製另一份當前價格表。原始人物實驗依 [Lab registry](../../lab-registry.json) 留在各 Lab/research，技能蒸餾才進根 evidence。

遊戲製作工具見 [GAME_TOOLS.md](GAME_TOOLS.md)；最新免費網頁／API 條件見 [FREE_TRIALS.md](FREE_TRIALS.md)。[AI像素製作流程](AI_PIXEL_WORKFLOWS.md)整理一般2D／像素參照、轉換、局部修繪、原生生成及直接繪圖的差別；[工作流選項與下一輪](WORKFLOW_OPTIONS.md)另列本專案已測、作者回饋及待測方法。這些是追加查證，若本文件較早的摘要不同，以各文件的官方來源與限制為準；尚未登入驗證任何候選服務帳號。

使用者後續明確要研究 **AI搭建並操作像素工具直接繪製**：先同角色正面決定樣式／細緻度，再做四向動作，穩定後八向。主線以 [Pixel Lab實驗定義](../../sprite-pixel-lab/EXPERIMENT_DEFINITION.md) 為準；[紅白機／超任／後期範例](PIXEL_ART_REFERENCES.md) 供選風格。Pyxel已在Lab隔離環境安裝並完成R001原生渲染，與初次調查的未安裝狀態分開；雲端AI候選目前仍未測。

## 先辨認 Python 工具

| 可能指的工具 | 它實際是什麼 | Python 關係與本輪確認範圍 |
| --- | --- | --- |
| **PixelLab／`pixellab`** | 雲端 AI pixel art 服務，含 PixFlux、BitForge 等工具／模型系列 | 官方提供 Python SDK，README 示範 `generate_image_pixflux`，列骨架動畫、文字動畫、旋轉和 inpainting。SDK 接遠端服務，不是下載模型離線跑。[官方 SDK](https://github.com/pixellab-code/pixellab-python) |
| **Pyxel／`pyxel`** | Python 復古遊戲引擎 | 適合把 sprite 放進實際遊戲看節奏；不是 AI 產圖模型。[官方介紹](https://kitao.dev/pyxel/) |
| **Pillow／`PIL`** | Python 點陣影像處理函式庫 | 適合 RGBA 合成、切格、調色及匯出檢查；不會自行理解姿勢並生成角色。[Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html) |

PixelLab SDK 的官方倉庫 `pyproject.toml` 本次讀到版本 **1.0.8**、Python `^3.8`；這是倉庫宣告，**不是已安裝版本或已確認的 PyPI 最新版本**。SDK README 連到 v1 API 文件；官網另示範 v2 路徑，不能假設 SDK 已涵蓋全部新功能。[版本來源](https://github.com/pixellab-code/pixellab-python/blob/master/pyproject.toml)、[SDK README](https://github.com/pixellab-code/pixellab-python)、[官網 v2 範例](https://www.pixellab.ai/)

## 五個 AI 服務候選：能力與呼叫入口分開看

以下「有文件」只表示供應商明示支援。**這五個服務本輪都沒有在本機呼叫，也沒有產出可認證的八方向或完整動作。** UNKNOWN 表示本次未找到足夠文件，不表示功能一定不存在。

| 候選／可選模型線索 | 官方明示能力 | Python／API 可用性 | 對本專案的重點與缺口 |
| --- | --- | --- | --- |
| **PixelLab**：PixFlux、BitForge；不同工具有 Pro／New 分支 | 角色參考、骨架／文字動畫、旋轉。八方向 Pro 工具可出 3×3 圖集、透明背景；每方向上限 168×168。[使用方式](https://www.pixellab.ai/docs/ways-to-use-pixellab)、[八方向 Pro](https://www.pixellab.ai/docs/tools/create-8-rotations-pro) | 有官方 Python SDK；骨架、旋轉列在 SDK 功能。**八方向 Pro 這篇文件只明示 Creator／editor extensions；該功能的 SDK／REST 等價入口仍待核對。**[SDK](https://github.com/pixellab-code/pixellab-python) | 最貼近 pose-lab。先驗小尺寸、武器手別與遮擋；不要把八個面向當成八方向完整動畫，也不能假設可補全被遮住的整臂圖層。 |
| **Retro Diffusion**：`rd_lite`／`rd_core`／`rd_pro` 等，由 style selector 指定 | API 列參考圖、調色盤、透明去底、動畫 GIF 或 PNG sprite sheet；動畫 style 含 `8_dir_rotation`。[API 文件](https://retrodiffusion.ai/app/guide/api) | 有 REST v2、官方 Python 範例；不必有專用 Python SDK 才能呼叫。style 的尺寸／參考圖限制須逐項查 selector。[範例倉庫](https://github.com/Retro-Diffusion/api-examples) | 適合比較原生低解析像素輸出與一般插畫縮小。`8_dir_rotation` 是旋轉輸出，不能推成每個方向都支援指定的 atk01 八相位。 |
| **Ludo.ai**：Sprite Generator 列 Hydra、Ignis、Ignis Pixel | 參考圖、文字／關鍵幀／影片動作導引、sprite sheet；另有「同一 3D 模型渲染至最多八方向」的 Directional Sprites 流程。[Sprite Generator](https://ludo.ai/docs/sprite-generator)、[Directional Sprites](https://ludo.ai/docs/directional-sprites) | 有 REST／MCP／CLI，API 需 Pro 或 Studio。Python 可走 HTTP；本次未確認官方 Python SDK。Directional Sprites 文件另列 API／MCP 指引。[API 入口](https://ludo.ai/developers/api) | 兩條方法要分開：影片／關鍵幀轉 sprite 可歸 video；3D 渲染八向是另一條研究，不可混成 pose 整圖生成的同方法結果。 |
| **Scenario**：平台內建／自訓模型，逐模型選擇 | 提供自訂風格模型與通用美術生成、工作流程；官方展示 sprite sheets，但本次未找到能據以承諾「原生八方向全動作」的專用契約。[官方 API](https://docs.scenario.com/)、[平台說明](https://www.scenario.com/pricing) | 有 REST API；本次讀到的官方 SDK Helpers 是 **TypeScript**，不能寫成官方 Python SDK 已確認。[SDK](https://docs.scenario.com/sdk-helpers) | 較適合風格／角色一致性研究。參考圖、alpha、動畫與拆層要按選中的實際模型查，不把平台總能力套到每個模型。 |
| **Layer.ai**：多供應商模型平台，逐次選模型 | 可上傳參考／mask／pose，串工作流程；編輯器可匯出 PSD、拆出 PSD 圖層或將 MP4 轉 PNG 序列。[API 概念](https://layer.ai/docs)、[匯出說明](https://help.layer.ai/articles/6488399938-download-and-export-assets) | 有 REST；官方 SDK 文件列 JS／TS。本次未確認官方 Python SDK。**PSD 編輯／匯出不等於每個底層模型原生會產完整人體部件。** | 先不排入可直接執行的 benchmark：其 2026-10-08 平台條款 §7.8(iv) 明列 benchmarking 要事先書面核准，適用該平台而非所有產圖模型。[條款](https://layer.ai/terms-of-service) |

### PixelLab 的骨架控制值得先看什麼

官方骨架動畫文件支援 16／32／64／128／256 方形畫布，允許凍結既有格、生成其他格及局部 inpainting；文件也要求檢查／修正估計骨架。此工具至少要 Tier 1。這和本專案「保留姿勢依據、補相鄰格」接近，但不證明左右手、劍長與連續性一定正確。[骨架動畫文件](https://www.pixellab.ai/docs/tools/animate-with-skeleton)

## 費用、免費範圍與商用條件

金額皆為本次官方頁面所見的 USD 標價，非本帳號可用額度或實際帳單；各站 credits／Creative Units 不是同一貨幣。方案、API 權限和輸出授權分欄，不由「可免費註冊」推論「免費 API 可商用」。

| 服務 | 2026-12-15 官方可確認的費用／免費條件 | API 條件 | 商用與特定使用限制 |
| --- | --- | --- | --- |
| PixelLab | 官網有免信用卡試用；本次讀到的訂閱區只有動態載入提示，**月費／API 單價 UNKNOWN**，不把第三方的舊方案數字當當前報價。[官網](https://www.pixellab.ai/) | SDK／API 需服務金鑰；骨架與八方向 Pro 文件要求至少 Tier 1。免費試用是否含所需 API：UNKNOWN。 | FAQ 說可商用，但要求不要拿輸出圖片訓練新模型。這是輸出圖用途條件，不能逕自延伸為禁止一般實驗紀錄或文字技能整理。[FAQ：Commercial use](https://www.pixellab.ai/docs/faq) |
| Retro Diffusion | Lite $0.05／圖、Core $0.10／圖、Pro $0.18／圖；新帳號 FAQ 列 $0.50 試用、不需卡。API 使用同一預付餘額；`check_cost` 可先免費估價。[官方 FAQ](https://retrodiffusion.ai/)、[API 計費](https://retrodiffusion.ai/app/guide/api) | REST 可使用網站餘額；不是每項動畫同價。官方範例目前列 `8_dir_rotation` $0.25／次，實際以前置估價為準。[費用表](https://github.com/Retro-Diffusion/api-examples) | 官方 FAQ 說輸出可用於個人及商業專案；本次未對另簽合約作確認。[FAQ](https://retrodiffusion.ai/) |
| Ludo.ai | Pro $50／月、1,000 credits；Studio $350／月、10,000 credits。圖片典型 0.5 credits；動畫依秒數及模型計費，不能用「一張圖」估整段成本。[Developer pricing](https://ludo.ai/developers) | API／MCP／CLI 不含於免費試用，需 Pro／Studio；網頁免費額度不能直接用來保證程式呼叫。[REST 條件](https://ludo.ai/developers/api) | 官方資產 FAQ 表述各方案輸出可個人／商用；此處記的是服務授權說明，不代表已逐資產驗證。[資產 FAQ](https://ludo.ai/docs/game-asset-generation) |
| Scenario | Starter $15／月、1,500 credits；Pro $45／月、5,000 credits。免費 50 credits／日但註冊要卡；不同模型成本不同。[價格](https://www.scenario.com/pricing) | 條款說 API 適用 eligible plans；本次未確認免費 API 資格，不把免費網站額度當 API 承諾。[Terms §7.1](https://www.scenario.com/terms-and-conditions) | 價格 FAQ：付費可商用，免費限個人／評估。2026-07-16 v2.1.1 Terms §4.3 有一般商用授權，§3.1／§7.4 又連回方案範圍；本次記錄兩處文字，不自行判定免費商用許可。[價格 FAQ](https://www.scenario.com/pricing)、[Terms](https://www.scenario.com/terms-and-conditions) |
| Layer.ai | 以 CU 計量、模型及輸出尺寸各異；官方頁的零用量計算器顯示 $0 不等於免費無限額度。本次不記未確認的免費配額或固定月費。[價格](https://layer.ai/pricing) | 有 API；可先 estimate。具體方案權限／本帳號餘額未查。[API 概念](https://layer.ai/docs) | 平台允許依法個人／商用，仍受所選模型條款限制；§7.8(iv) 的 benchmark 書面核准要求須先釐清。[商用摘要](https://help.layer.ai/articles/3357964685-commercial-use-and-ownership)、[Terms §7.8](https://layer.ai/terms-of-service) |

## 三個非 AI 工具：可補哪一段工作

| 工具 | 可做的事 | 費用與軟體授權 | 與本次候選實測的關係 |
| --- | --- | --- | --- |
| **Pyxel** | Python 遊戲程式與復古顯示環境；官方基本規格為 16 色、4 聲道 | 免費、MIT；散布軟體時依 MIT 保留聲明。[官網](https://kitao.dev/pyxel/)、[LICENSE](https://github.com/kitao/pyxel/blob/main/LICENSE) | 適合之後放入小遊戲驗落腳／位移；本次未安裝、未跑。不是產生姿勢的模型。 |
| **Pillow** | RGBA 合成、調色、縮放、切格及檔案處理 | 開源 MIT-CMU；這是程式庫授權，與輸入美術來源授權分開。[授權](https://pillow.readthedocs.io/en/stable/about.html#license)、[Image API](https://pillow.readthedocs.io/en/stable/reference/Image.html) | 既有 Layer 管線已使用；本輪只查文件，沒有升級。官方 stable 頁目前是 13.0.0，不自動代表本專案套件版本。 |
| **Pixelorama** | 像素編輯器：圖層、逐格、洋蔥皮、sprite sheet／GIF 匯出；可命令列批次匯出 | 免費開源版、MIT；特定商店版本價格另查。[官網](https://pixelorama.org/)、[LICENSE](https://github.com/Orama-Interactive/Pixelorama/blob/master/LICENSE) | 可作人工修補／檢查器；不是 Python 套件，也不是本身自帶免費 AI 模型。PixelLab 整合版的雲端 AI 另依 PixelLab 條件。 |

## 本專案先驗證哪兩項

以下是根據文件的研究排序，**尚未採用、尚未實測、未新增付費呼叫授權**。

1. **PixelLab：先驗骨架與旋轉的實際 Python 入口。** 先核 SDK／API 版本與功能是否等價，再固定同一角色、64 或 128 方形畫布，試 W 遠側持劍遮擋與 SE 彎肘兩個難格。若 API 確認支援，再比較一方向八格及固定／非等速時序。八方向 Pro 上限與現有 1024／1254 插畫畫布不同，不能直接把縮圖後的視覺差當模型優劣。
2. **Retro Diffusion：先驗小尺寸原生像素輸出。** 使用同一角色與固定條件，查 style selector／免費估價，保留參考轉換、調色盤和原尺寸輸出，再比較透明邊、輪廓像素、武器手別與修補成本。旋轉 style 和動作動畫分開統計。

Ludo 的關鍵幀／sprite 動畫是之後 video-lab 的候選；其 3D 多視角渲染另立方法契約。Scenario 可排風格一致性探索。Layer 先釐清平台 benchmark 條款，不自動啟動對照。

各輪仍需固定提示詞、來源版本／hash、模型或 style ID、種子是否公開、預算與停止條件；保留全部候選、原始尺寸、alpha、逐格時間、耗時、可取得用量及費用。服務回圖、程式檢查、AI 覆核與作者接受分開；官方「一致」文案不替本專案通過左右手、劍長、肩臂接合、錨點或跨格檢查。

## 來源與後續更新

機讀索引見 [sources.json](sources.json)，記錄官方頁、適用章節、取用限制與未實測狀態。動態 API 文件有些無可讀正文，已記為缺口；沒有藉未讀內容填功能。

本文件是 2026-12-15 的資料調查；再次付費測試前重查價格、API schema 與條款。既有帳號／額度及使用者具名工具仍待確認。後續實測原件留在所屬 Lab，這份參考文件只連回結果。

使用者追加詢問實際做pixel art遊戲的工具，見 [畫圖／地圖／遊戲引擎工具](GAME_TOOLS.md)。此附錄與主表有重疊工具，不是新增模型實測。
