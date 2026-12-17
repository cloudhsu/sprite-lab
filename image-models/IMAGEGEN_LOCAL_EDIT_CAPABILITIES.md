# Imagegen技能的局部修圖能力

2026-12-17｜查本機安裝的imagegen技能、CLI實作與官方Images指南；零模型呼叫，沒有存取金鑰。

- 技能明列edit、inpainting、物件移除與precise-object-edit；修改現有圖片時須帶原圖，清楚寫修改目標與保留條件。
- 預設內建image_gen可傳原圖加文字指示；本次工具schema沒有獨立mask參數。底層模型未公開，不能憑技能的CLI預設推定內建模型。
- CLI的edit子命令接受`--image`與`--mask`，實際呼叫`client.images.edit`。這是需要API Key與額度的另一條路，本次沒有呼叫。
- 同一CLI預設為gpt-image-2，不能據此假稱所有新模型參數都已支援。各型號的透明輸出／input_fidelity限制另依當輪查證。
- 技能references/cli.md明示mask是prompt-guided，不能保證pixel-perfect邊界。官方也提供帶mask的Images Edit範例，但API可用不代表本次帳號有餘額或內建工具提供相同參數。

精靈圖可做的對照：保留原圖；只要求修正具名部位；保存完整回圖；比較尺寸、alpha、mask內效果與mask外差異；若要區域外嚴格不變，用固定座標／可編輯mask將候選合回原圖並逐像素驗證。合成邊界不變與手部美術正確分開判定，不能用此流程掩蓋整圖漂移或接縫。

技能來源：`C:/Users/cloud_hsu/.codex/skills/.system/imagegen/SKILL.md`；實作：同目錄`scripts/image_gen.py`的`_edit`及`--mask`；限制：`references/cli.md`的Quality, input fidelity, and masks。

官方來源：[Image generation／Edit an image with a mask](https://developers.openai.com/api/docs/guides/image-generation#edit-an-image-with-a-mask)。本文件記能力查證，不是局部修圖成功實驗；ComfyUI小模型研究繼續另存該Lab。
