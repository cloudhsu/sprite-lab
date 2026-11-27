# L035：同一肩甲四輪對照的去留

狀態：DRAFT／既有Astra獨立覆核後修正並回查，發布由使用者確認。

來源為R018～R021，6個候選及1個中間X全部保存，原版A保留，模型產圖0次。文稿／最終六PNG在devlogs/L035_*同層，來源與審查在此。使用技術案例寫作、系列日誌及write-like-me，風格沿用既有layer稿與作者修訂。

一次性prepare.py會在文稿／目錄已存在時拒絕，不覆蓋作者稿。日常刷新由倉庫根目錄 `python tools/devlog_series.py`；六卡由layer目錄 `node evidence/publications/DEVLOG-20261127-R018-R021/render-cards.mjs` 重繪，覆寫前保留原PNG/hash。新job使用按內容hash保存的共享renderer快照，不靠URL快取推測版本。

首版封面借用L034的「未修改人物」legend不適用，已完整保留六圖後加可選cover_kind並重繪。Astra又指出卡3/4步驟歸因不準，採納後第3版才成為目前交付；舊稿／卡／render-report均留在history及本目錄。

finalize_recipe_metadata.py修正封存前七份派生配方中deepcopy留下的R016輸出hash／scope／read-list；舊JSON已留各輪history、來源及所有PNG未改，當前recipe逐一透明畫布重播一致。這是資料品質修正，不作新人物改善宣稱。
