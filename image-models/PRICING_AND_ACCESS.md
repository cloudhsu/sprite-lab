# 產圖費用、額度與使用條件

文件 ID：SPRITE-IMAGE-MODEL-ACCESS-001｜版本 1.0｜查證日：2026-12-09｜維護：root｜價格為當日官方牌價，實際帳單依帳號、用量及當時服務規則。

## GPT 圖片生成

ChatGPT 各方案均有帳號內建產圖功能；用量依方案，達上限時以介面通知為準。本專案不能從內建 image_gen 工具讀取帳號的剩餘張數或強制指定底層模型。這條路與 Python 腳本使用 Images API 的授權及計費分開。[ChatGPT 圖片說明](https://help.openai.com/en/articles/11084440-images-in-chatgpt)

GPT Image 2.6 Sunburst、Flare 的 Standard token 牌價相同：

| 項目 | 美元／100 萬 tokens |
| --- | ---: |
| 文字輸入 | 5 |
| 圖片輸入 | 8 |
| 圖片輸出 | 30 |

單張費用受尺寸、quality、參照圖與實際 token 用量影響，不能從相同 token 單價推論兩模型每張同價或同速。此次保持原技能 CLI 不修改；它只保存圖片，不匯出回應的 usage／實際帳單，因此本輪實付金額與 usage 未取得時記 UNKNOWN，不拿估價當實付。[官方價格](https://developers.openai.com/api/docs/pricing) · [成本計算方式](https://developers.openai.com/api/docs/guides/image-generation#calculating-costs)

符合條件的 ChatGPT Pro／Business 訂閱可主動申領 API credits，並涵蓋 Images API。官方條件包括付費訂閱至少七天、擁有對應訂閱及 API 組織、帳號 email 相同，並完成連結啟用；有餘額不等於本機已有 API Key，亦不能從使用者的訂閱名稱推算實際剩餘額度。[申領條件](https://developers.openai.com/api/docs/guides/chatgpt-api-credits)

目前本機 imagegen 技能附帶腳本預設仍為 `gpt-image-2`。用 `--model` 可以組出兩種 2.6 的基本 PNG 請求；現行 CLI 沒有暴露 `complexity`、GIF 幀數／時間與 SVG 等新欄位，不能把 API 官方能力當作腳本已有完整支援。官方文件與本機腳本版本各自保留。

## Google Nano Banana 3

Gemini 網頁／App 可使用 Nano Banana 3，不必自己呼叫 API。Google 發布公告說明適用年滿 18 歲使用者、逐步開放，用量依方案。帳號能否看到新功能仍需實際登入該服務確認；本專案尚未驗證 Google 帳號資格。[Google 公告](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/)

台灣個人訂閱頁當日列價：免費 NT$0／月；AI Plus NT$165／月；AI Pro NT$650／月；AI Ultra NT$3,300／月或 NT$6,500／月的不同額度。這是應用程式訂閱，不能當作自動附帶可用的 Gemini API 產圖次數。[台灣方案](https://gemini.google/tw/subscriptions/?hl=zh-TW)

Gemini API 的 Nano Banana 3 標準圖片輸出價：

| 圖片級別 | 美元／張，只計圖片輸出 |
| --- | ---: |
| 1K | 0.0336 |
| 2K | 0.0504 |
| 4K | 0.113 |
| 8K | 0.3402 |

標準文字／圖片／影片輸入另按 $1.50／100 萬 tokens，文字與 thinking 輸出按 $7.50／100 萬 tokens；搜尋 grounding 等另依使用情況計費。該模型的 API Free Tier 欄位列 Not available，不能以一般 Gemini API 有免費模型推論這個模型免費。[Google API 價格](https://aistudio.google.com/docs/pricing#gemini-nano-banana-3)

## 目前連接的 OpenArt 入口

2026-12-09 曾用唯讀工具查到連接的 OpenArt 帳號為 Free、0 credits。此為當時觀測，不是即時餘額；OpenArt 是第三方點數，不是 ChatGPT、OpenAI API 或 Google 訂閱額度。

當時 MCP 模型目錄的預設單次設定：Nano Banana 3 文字產圖 27 點／參照圖 30 點；GPT Image 2.6 兩版文字產圖 32 點／參照圖 34 點。尺寸或其他設定改變時須重新查價，沒有固定美元換算；本輪未使用 OpenArt 產圖。[OpenArt 方案](https://openart.ai/pricing?utm_source=mcp)
