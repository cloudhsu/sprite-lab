# ComfyUI能做什麼，這台筆電先做什麼

2026-12-17｜本機i7-1165G7／約32GB RAM／Intel Iris Xe；初始ComfyUI0.49.0、CPU模式。

ComfyUI把工具、模型及參數接成可儲存的節點工作流。它能接生成／參照控制／圖片後製，但工作流介面不是影像模型，也不會自動理解正確左右手、握柄或連續動作。是否有模型、能否執行、速度與美術效果各自驗證。

| 工作 | 本機適用性 | 目前證據／限制 |
| --- | --- | --- |
| 保存、比較與重跑節點流程 | 適合先做 | 編輯器與API已啟動，719種核心node schema已保存；目前未提交graph |
| 裁切、縮圖、套既有mask、alpha拆合、圖層定位合成、減色及PNG輸出 | 優先實驗 | 本機schema確有ImageCrop／ImageScale／ImageCompositeMasked／JoinImageWithAlpha／ImageQuantize等；不需生成模型，實際RGBA與座標保存仍要測 |
| 把Luna高品質原圖接入固定後製 | 建議的研究主線 | 保留原圖，固定幾何，分支比較取樣／alpha／減色；所有候選與失敗回到同一viewer，不讓自動清理改比例或換手 |
| AI自動去背、姿勢／深度估計、小模型低解析度單張生成 | 分項驗證 | R003已完成SDXS兩張512² CPU圖；去背、姿勢／深度與其他模型未測，現有mask套用不等於AI自動去背 |
| FLUX大量重產、影片生成、模型／LoRA訓練 | 不建議作此機主線 | 沒有已驗證的GPU加速路徑，CPU／量化可行性及速度未實測；32GB系統RAM不是同量獨顯VRAM |

最實際的分工是：**Luna產角色原圖 → 本機ComfyUI裁切／縮圖／alpha／減色／合成 → 原圖、中間步驟、PNG與JSON留下 → 同頁比較、作者決定。** 這是下一輪可測的流程，不代表目前已跑出精靈圖。

有兩個重要介面差異已直接從本機schema確認：

- ImageScale有nearest-exact／bilinear／area／bicubic／lanczos，沒有直接名為BOX的選項；area不能只憑名稱當成既有Python BOX逐像素相同。
- ImageQuantize能設定色數與dither，沒有既有P1共用色盤檔的輸入；要重現P1需要明確相容的節點／受控後製，不能把「32色」誤當「同一套32色」。

因此R001先測RGBA讀入與輸出，R002再對照Python基準，記尺寸、每一步alpha與差異像素。模型產圖等版本、模型、節點、預算凍結及原Astra覆核後再做。FLUX評估的官方來源與硬體數據見[HARDWARE.md](HARDWARE.md)。

初始化依據：`../research/initialization/COMFY-INIT-20261217/environment.json`及該次object_info快照，當時零模型呼叫。後續R003依使用者要求先測SDXS，兩次回圖完成；見[結果與限制](../research/experiments/R003/RESULTS.md)。節點可見不等於所有流程通過，也不等於作者接受；逐次worker RAM尚未量得。

2026-12-17使用者已檢視R003兩張原圖，均因臉部歪斜不採用，這組素材接受0/2。[使用者回饋](../research/reviews/OWNER-20261217-01/RESULTS.md)為目前美術判斷；原執行結果繼續保留當時未審範圍。不據此推論所有小模型，也不拿這組設定繼續擴方向或動畫。
