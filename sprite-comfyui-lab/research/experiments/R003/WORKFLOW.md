# R003｜小型單步模型的本機CPU可行性

2026-12-17｜root執行；原Astra覆核。這是使用者要求的小模型試驗，並行查明imagegen技能的局部修圖能力；兩者不冒稱同一方法。

1. 讀根與本Lab規範、registry、原generation-hold。記錄本機CPU／32GB／Iris Xe，沿官方ComfyUI0.49.0；沒有把新Lab當解除舊hold的許可。
2. 查SDXS-512-DreamShaper、tiny-sd、SD-Turbo官方模型卡及公開metadata，保存實際revision／檔案大小／SHA與授權宣告。SDXS必要三檔約1.77GB、單步；tiny-sd約1.06GB但沒有同樣單步依據；SD-Turbo完整checkpoint約5.21GB。本輪選SDXS，不下載其他候選。
3. 單連線原下載偏慢，root停止該下載，保留完整partial前綴；Range16bytes探針回206。A02以八條有界連線分段，最後必須回到官方完整三檔size／SHA，不以局部hash代替完整驗證。零自動重試；失敗保留。
4. 原Astra唯讀指出TAESD decoder因Comfy第0層Clamp需要層號+1，並指出官方model_index與scheduler_config類別宣告不同。保留兩份原始JSON；不宣稱與官方Diffusers數值等價。
5. 凍結同正面白髮劍士文字、512²、euler/normal一步、CFG1、seed42／43；純文字生成，沒有姿勢控制、局部重繪或透明人物輸出。R001／R002維持未執行，這輪不代替它們的alpha驗證。

後續步驟須以實際收據追加：下載雜湊驗證 → TAESD完整張量橋接驗證 → 當輪環境／UI與API圖hash → 原Astra具名預審 → 最多兩次執行／耗時與RSS → 圖片與AI／作者判讀 → 同頁展示與日誌。未完成項不寫成已完成。
