# 本機小模型候選

2026-12-17｜題目：i7-1165G7／約32GB RAM／Iris Xe，以ComfyUI0.49.0 CPU實測單張可行性。以下是來源資料，實際結果另讀R003收據。

| 候選 | 本輪查到的必要權重 | 選擇理由與限制 |
| --- | --- | --- |
| SDXS-512-DreamShaper | UNet1,263,018,648＋CLIP-L492,265,168＋TAESD9,793,292 bytes；合計約1.77GB | 作者單步範例，核心有對應結構；選作首測。非原生128²精靈模型，TAESD需要明確載入橋接 |
| tiny-sd | 三個bin權重合計約1.06GB | 檔案更小，但沒有同樣單步依據；本輪不下載、不保證核心直接相容 |
| SD-Turbo | 官方完整safetensors單檔5,214,561,328 bytes；另有分件FP16版本 | 作者有1–4步範例；比這次SDXS下載量大，本輪不下載 |

SDXS來源卡宣告openrail++、tiny-sd宣告CreativeML OpenRAIL-M；SD-Turbo另有LICENSE與商用條件入口，不能一概稱無條件免費。研究來源與使用限制各按相應模型查證。

來源：[SDXS](https://huggingface.co/IDKiro/sdxs-512-dreamshaper) · [tiny-sd](https://huggingface.co/segmind/tiny-sd) · [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo)。鎖定revision、原metadata／模型卡、檔案SHA保存`../sprite-comfyui-lab/research/experiments/R003/candidate-sources.json`。

SDXS的model_index與scheduler_config宣告不一致，原始JSON全數保留。本機受測euler/normal不可宣稱與官方Diffusers逐像素等價。CPU能完成、執行速度、局部修圖控制、人物美術與作者驗收各自判定；這個試驗沒有驗證GPT Image或FLUX。

R003後續使用者回饋：seed42／43兩張原圖都不採用，原因是臉部歪斜，這組素材接受0/2。這不是所有小模型的品質結論，也未隔離失真的原因；不以此組設定擴方向或動畫。詳見[具名回饋](../sprite-comfyui-lab/research/reviews/OWNER-20261217-01/RESULTS.md)。
