# 產圖模型資料與存取驗證

文件 ID：SPRITE-IMAGE-MODELS-001｜版本 1.1｜查證日：2026-12-15｜維護：root｜分類：共用模型資料；不是新 Lab 或美術驗收。

本目錄位於專案根目錄 `D:\Cloud\sprite-lab\image-models`，統一保存模型名稱、呼叫入口、官方能力、價格、使用條件及本專案的實測狀態。模型更新後追加新查證，不把舊模型或未測功能自動當作通過。

2026-12-17：[本機小模型候選與選型](SMALL_LOCAL_MODELS.md) · [imagegen技能的局部修圖與mask邊界](IMAGEGEN_LOCAL_EDIT_CAPABILITIES.md)。ComfyUI實際小測留該Lab的R003；技能查證不是GPT局部修圖成功收據。

| 模型／入口 | 用途與已知差異 | 本專案狀態 |
| --- | --- | --- |
| GPT Image 2.6 Sunburst／`gpt-image-2.6-sunburst` | 官方定位為細節品質與編修控制 | R040 實際 6 張 1024 透明參照圖；中位 CLI 22.83 秒，仍有姿勢差異。原 opaque smoke 紀錄保留 |
| GPT Image 2.6 Flare／`gpt-image-2.6-flare` | 官方定位為快速生成與互動迭代；token 單價與 Sunburst 相同 | R040 實際 6 張 1024 透明參照圖；中位 CLI 11.71 秒，仍有面向／肘方向差異 |
| Google Nano Banana 3／`gemini-nano-banana-3` | 官方列出原生透明、區域編修、圖層分解等能力 | 官方文件已查證，尚未在本專案執行 Google 產圖 |
| Codex 內建 `image_gen__imagegen` | 過去 Layer／Pose 使用的路徑，不需本機 API Key | 已有歷史回圖；工具沒有公開可選的底層圖片模型，不冒稱是 2.6 |

- [價格、使用條件與入口](PRICING_AND_ACCESS.md)
- [機器可讀模型目錄](catalog.json)
- [本次 GPT 2.6 存取測試](../comparisons/research/model-access/API-GPT26-20261209-A01/README.md)：完整提示詞、CLI 命令、前置檢查、原圖或失敗、計時及 hold 復原證據。

**能力狀態分開記錄：** 官方宣稱支援、CLI 能組出請求、伺服器實際接受並回圖、特定功能實測、美術／方法驗收，是不同層級。基本 PNG 回圖不代表 GIF、SVG、透明背景或精靈圖一致性已驗證。

共用模型資料放本目錄。人物、圖層與方法實驗仍依 registry 放各 Lab 的 `research/`；此次跨 Lab 的 API 存取測試保存在 `comparisons/research/model-access/`，本目錄只索引原件。根 `evidence/` 仍專供技能演化蒸餾。

金鑰由使用者指定的專案外檔案在執行時讀取，不複製、不寫入模型目錄／Git／提示詞／收據；不記金鑰內容或金鑰 hash。模型選擇不修改既有 Luna／Astra 角色模型的紀錄。

2026-12-16使用路由：使用者表示API額度已用完，待下次有額度再續API實驗；沒有API時，由原Luna依imagegen技能使用內建產圖。額度狀態來源為USER_REPORTED，本輪沒有向供應商查詢或讀取金鑰。API與Luna／內建路徑的呼叫、耗時及結果分開記錄；本次工具未回傳底層影像模型名稱，記UNKNOWN。各輪保留具名呼叫預算與原始成果。

## 官方來源

- [GPT Image 2.6 Sunburst](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst)
- [GPT Image 2.6 Flare](https://developers.openai.com/api/docs/models/gpt-image-2.6-flare)
- [OpenAI Images API](https://developers.openai.com/api/reference/resources/images/methods/generate)
- [Google Nano Banana 3](https://deepmind.google/models/nano-banana/nano-banana-3/)
- [Google Cloud 開發說明](https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3)

2026-12-15：[R040 完整執行與限制](../sprite-pose-lab/research/experiments/R040/RESULTS.md)及 [CMP002 跨模型解讀](../comparisons/research/experiments/CMP002/RESULTS-A02.md)。12 回圖、基本格式／尺寸／透明像素通過；首次草稿比較尚無作者驗收、修補成本或完整動畫結論。PixelLab 等其他工具文件見 [doc/pixel-art-tools](../doc/pixel-art-tools/README.md)，仍未實測。
