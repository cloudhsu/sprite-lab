# 官方來源與檢查範圍

檢查日期2026-12-17；本機釘選版本以download.json為準，官方現行文件可能繼續更新。

- [官方ComfyUI repository](https://github.com/Comfy-Org/ComfyUI)，本機使用[v0.49.0 release](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.49.0)，GPL-3.0出處以該checkout的LICENSE/hash為準。
- [官方手動安裝](https://docs.comfy.org/installation/manual_install)：隔離Python環境、clone、依賴與啟動。GPU套件按實際硬體選，不把NVIDIA範例套給Iris Xe。
- [官方Server API routes](https://docs.comfy.org/development/comfyui-server/comms_routes)：保存實際API prompt、prompt_id、history／schema；安裝驗證只用GET，不提交graph。
- [FLUX.2 klein 4B模型卡](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B)、[FLUX.1 schnell模型卡](https://huggingface.co/black-forest-labs/FLUX.1-schnell)：只做能力／硬體資料查閱，沒有下載、執行或推定所有FLUX授權相同。

下載與依賴解析、可啟動、graph可執行、真實產圖、美術與動畫接受各自分開。模型檔授權不能由ComfyUI開源直接推定。
