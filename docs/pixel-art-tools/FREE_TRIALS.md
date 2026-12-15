# Pixel art／2D 遊戲 AI：免費實驗通道

文件 ID：`SPRITE-PIXEL-FREE-001`｜版本：1.0｜查證：2026-12-15（Asia/Taipei）  
狀態：公開官方文件調查；本機帳號、領額度及生成皆未實測。作者尚未驗收。  
範圍：PixelLab、Retro Diffusion、Ludo.ai、Scenario、Layer.ai；補充 [工具總覽](README.md)，本頁不修改既有調查。逐項來源及缺口見 [free-trial-sources.json](free-trial-sources.json)。

**有免費試用，但免費網頁操作與免費 API 必須分開。最適合先驗證腳本的是 Retro Diffusion；想先人工試 sprite 動畫，可以用 Ludo 的網頁試用。** 這是文件支持的試用可行性，尚不是本專案的實測結果。

| 服務／適用方案 | 免費人工操作 | 免費程式生成 | 卡片／付款條件 | 公開額度與期限 |
|---|---|---|---|---|
| **Retro Diffusion：新帳號 balance** | 有 | **有文件支持**：API 共用帳號 balance；仍須實際取得額度和 key | 新帳號 US$0.50 不需卡 | US$0.50 一次性起始餘額，例：10 張 RD Lite 或 5 張 RD Core；官網稱 balance 不到期。**daily free usage 是另一種網站限定額度，API 不用它**。[官方價格](https://retrodiffusion.ai/pricing)、[API 計費](https://retrodiffusion.ai/app/guide/api) |
| **PixelLab：Free trial** | 有，但工具受限 | **UNKNOWN**：有 API／Python SDK，尚無官方資料證明 trial 可直接透過 API 消耗 | 首頁寫免卡；FAQ 要看教學片尾取得 trial code | 有限次數；本次未確認確切次數、期限、重置規則。[首頁](https://www.pixellab.ai/)、[試用 FAQ](https://www.pixellab.ai/docs/faq) |
| **Ludo.ai：Free Trial** | 有，可試少量 sprite 動畫 | **無此方案權限**：生成用 API／MCP／CLI／Unity 整合須 Pro 或 Studio | 30 點試用免卡 | 註冊時一次給 30 credits；1 seat／1 project／同時 1 generation。**試用點數到期時間 UNKNOWN**。[資產試用說明](https://ludo.ai/docs/game-asset-generation)、[方案表](https://ludo.ai/docs/account)、[開發者方案](https://ludo.ai/developers) |
| **Scenario：Free** | 有 | **無此方案權限**：Free 的 API key 不能用，須 Starter 起 | 可免卡註冊；**領每日免費點前，管理員須加入付款方式**，官方說此步不收費 | 每 organization 每天 50 CU；1 seat／1 project／同時 2 generation。00:00 UTC 重置（台灣 08:00），當日未用不累積。[Free 詳細規則](https://help.scenario.com/articles/4276871610-pricing-plans)、[API 權限](https://help.scenario.com/articles/7934059476-api-usage-and-credits-compute-units) |
| **Layer.ai：無訂閱／Rewards／促銷** | **未確認有普遍免付款的生成額度**；官網有 Start for free 入口 | **UNKNOWN**：API 存在且用 workspace CU，未證明新帳號有免費可用 CU | 無訂閱也可買 CU；**achievement units 領取須 workspace 已買過 units**。一般註冊需卡與否 UNKNOWN | 公開固定新戶試用數量 UNKNOWN；Rewards 數量及可用期限在登入後視窗顯示。不能把 $0／seat 或零用量 $0 算成免費生成額度。[方案](https://help.layer.ai/articles/4837944856-plans)、[CU 規則](https://help.layer.ai/articles/5688880891-creative-units)、[Rewards](https://help.layer.ai/articles/2034065165-earn-free-creative-units) |

## 免費能否測到我們要的功能？

| 服務 | 官方明示的功能 | 免費方案對該功能的證據 | 尚未驗證 |
|---|---|---|---|
| Retro Diffusion | 專用 pixel art；Advanced Animations 的 walking／idle／attack 等，以及 `rotate` 八方向視圖。`rotate` 是八個朝向，**不等於八方向各自一整段動作**。[API：Advanced animations](https://retrodiffusion.ai/app/guide/api) | 這些 API 從共用 balance 扣款；公開 API 價目 `rotate` US$0.10、一般 Advanced animation US$0.14，文件未另列付費訂閱門檻。起始 US$0.50 理論上能涵蓋小試。[價格及計費](https://retrodiffusion.ai/app/guide/api) | 免費新戶實際可用 style／provider、八方向手性、連續動作與 alpha 品質；本次未找到可據以承諾的骨架關節控制免費契約。 |
| PixelLab | 骨架動畫、八方向 Pro。[骨架](https://www.pixellab.ai/docs/tools/animate-with-skeleton)、[八方向 Pro](https://www.pixellab.ai/docs/tools/create-8-rotations-pro) | **這兩個具名工具都要求至少 Tier 1**；不能用首頁的免費標語推論它們可免費試。其他 trial 工具清單不完整。[試用限制](https://www.pixellab.ai/docs/faq) | trial 可否試舊版旋轉／文字動畫／pose-to-image；新 Pro 功能與 Python SDK 的完整對應；API 試用權限。 |
| Ludo.ai | Sprite Generator 可從參考圖、關鍵幀及動作參考製作動畫；Directional Sprites 可由 rigged 3D 產多方向 sheet。[Sprite](https://ludo.ai/docs/sprite-generator)、[Directional Sprites](https://ludo.ai/docs/directional-sprites) | 官方直接說 30 點 trial 能做少量 sprite 動畫或 3D 模型；這支持先試網頁動畫。**未因此保證每個骨架／八方向工具都向 trial 開放**。[試用起點](https://ludo.ai/docs/game-asset-generation) | 指定模型及設定是否開放；3D→rig→animate→八向的全流程是否能在 trial 權限與 30 點內完成；逐項 UI 成本。 |
| Scenario | Free 可跑平台各生成模型；但 pixelating、背景移除工具、texture、匯入模型等需 Starter；Canvas／自訓需 Pro。[Free 與付費工具邊界](https://help.scenario.com/articles/4276871610-pricing-plans) | 能免費做網頁模型輸出比較；**免費 pixelating 工具或免費 API 不成立**。Free 輸出僅 personal／evaluation；升級不追溯授權，商用需在付費時重生。[同篇：Commercial use](https://help.scenario.com/articles/4276871610-pricing-plans) | 專用骨架／八方向 sprite 完整動作契約；所選模型每次 CU、透明輸出與實際效果。 |
| Layer.ai | 平台提供多模型生成、reference／pose／mask 引導及工作流程 API；能力依所選模型。[API](https://layer.ai/docs) | 無明確免費額度，故不能承諾免費測拆層／pose／動畫。Rewards 也不等於無付款門檻。[CU](https://help.layer.ai/articles/5688880891-creative-units) | 免費促銷資格、可否用於 API、固定數量／到期日、具體模型能力。**此外，做本專案這類對照 benchmark 前，需處理其平台條款的書面許可要求**，見下文。 |

## 建議先怎麼試

1. **優先：Retro Diffusion 的有界 API 小試。** 若之後使用者建立帳號且確認真的領到 US$0.50，先讀實際餘額，再以 `check_cost=true` 查同一 payload 的費用；它是免費估價，**不產生圖片**。可規劃 RD Lite 單張 US$0.05 → `rotate` US$0.10 → `idle` US$0.14，按公開價合計 **US$0.29**，留下約 US$0.21 緩衝。實跑仍以 estimate 與回傳扣款為準，不能預設重試或自動儲值。[官方 API：Pricing & Budgeting](https://retrodiffusion.ai/app/guide/api)
2. **次選：Ludo 網頁 30 點試用。** 先拿同一角色參考圖做一小段 idle，確認選定模型、秒數和顯示點數，再考慮方向擴充。試用能做少量 sprite 動畫有官方依據；**不把這 30 點拿來規劃自動 API 批量實驗**。[官方試用說明](https://ludo.ai/docs/game-asset-generation)、[開發者門檻](https://ludo.ai/developers)

PixelLab 可先免卡人工看基本工具，骨架／八向 Pro 若是主要目標，先確認 Tier 1 成本與實際入口。Scenario 適合願意綁付款方式後做每日少量網頁評估；Layer 暫先查清促銷額度及對照研究許可。

## 需保留的限制與來源差異

- **Scenario 的「免卡註冊」與「領點需付款方式」是兩個步驟。** Pricing 首頁簡寫成 sign-up 需卡；較詳細的官方 help 分別描述註冊與啟用每日免費點。本文保存此差異，不把免卡註冊寫成免卡生成。[定價 FAQ](https://www.scenario.com/pricing)、[詳細規則：The Free plan](https://help.scenario.com/articles/4276871610-pricing-plans)
- **Retro Diffusion 有兩種不同表述：起始 balance 與 daily free usage。** 查證當日官網及 pricing 都明示 US$0.50 起始 balance，API 可花共用 balance；API 同時明示每日免費用量只限網站。**每日額度大小／重置時間未確認**，不能把它當每日免費 API 額度，也未驗證某特定帳號能領到兩者。[首頁 FAQ](https://retrodiffusion.ai/)、[價格](https://retrodiffusion.ai/pricing)、[API：Plans on the API](https://retrodiffusion.ai/app/guide/api)
- **Layer Rewards 不保證零付款開始。** Rewards 教學說明領取程序及登入後顯示的期限，CU 詳解補上先買 units 才能領 achievement units；未觀測帳號或活動，其他促銷屬 UNKNOWN。條款 §5.5 也將免費促銷 CU 列為平台自行決定。[Rewards](https://help.layer.ai/articles/2034065165-earn-free-creative-units)、[CU：Earned units](https://help.layer.ai/articles/5688880891-creative-units)、[Terms §5.5](https://layer.ai/terms-of-service)
- **Layer 平台的對照研究條件：** 查證當日 Terms §7.8(iv) 要求 benchmarking 有事先明確書面許可。此處只記該平台條款與本專案用途的關聯，不擴張為其他模型的通則；本次未聯絡或索取許可。[Terms §7.8(iv)](https://layer.ai/terms-of-service)
- **時間缺口保留 UNKNOWN。** PixelLab trial 與 Ludo 的一次性試用點到期條件未找到；付費訂閱／加購點的期限不能套用到 trial。Layer Rewards 的期限要求看帳號視窗；未登入不代填。RD 官網明示 balance 不到期，但本次沒有帳號收據。[PixelLab FAQ](https://www.pixellab.ai/docs/faq)、[Ludo 方案](https://ludo.ai/docs/account)、[Layer Rewards](https://help.layer.ai/articles/2034065165-earn-free-creative-units)、[RD 價格](https://retrodiffusion.ai/pricing)

本次只讀公開資料：**0 帳號建立、0 登入、0 key 讀取、0 安裝、0 試用申領、0 產圖／付費呼叫**。沒有替使用者接受條款或開啟自動付款。圖像成功率、手性、跨格一致性與品質均未實測。

Google／OpenAI 帳號與 API 的既有調查入口仍為 [專案 image-models](../../image-models/README.md)；本頁不以 ChatGPT／Gemini 網頁帳號額度推導 API 免費，也不從本次五個服務的試用推導 GPT 2.6／Nano Banana 3 額度。
