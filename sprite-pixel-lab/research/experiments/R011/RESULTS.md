# R011：派送後的唯讀 shell 啟動失敗，0次產圖停批

2026-12-16｜狀態 STOPPED_BEFORE_FIRST_IMAGE｜沒有美術對照成果。

1. 凍結同提示詞、只換原角色／已接受B參照的各兩次比較。12個Python guard測試、7個Node mock loader測試通過，Astra核26個bound hashes後核可4call上限。
2. Root維持active hold，只開本輪hash綁定allowance，排他建立A01 dispatch claim。Luna第一步唯讀載入封包／loader的shell即CreateProcessAsUserW failed: 5。
3. 原角色回報0 image calls、未看ref／未執行loader。Root核對全部bound hashes、完整lease hash，以及四項均無image-input ticket／raw；保存checks/pre-generation-launch-failure.json。
4. 原contract明訂派送後任一工具失敗停批。Astra在contracts/runtime-recovery-A01.json要求沿原條件停整批，不追溯修改例外。Root關閉allowance、恢復原active hold位元，見checks/close.json。

本輪計0次產圖、0raw、0有效樣本、1次派送、1次生成前執行失敗；未把基礎設施錯誤算成模型畫不好。四次模型預算沒有使用，也沒有重試影像生成。

不足：僅確認產圖工具可用還不夠，worker讀檔用的shell路徑沒有先實際驗通。下一輪先在原Luna驗明顯式cmd.exe／正常權限唯讀通道，再凍結新工單；若要允許領取票據前的一次載入恢復，必須預先明定條件、證據及上限。既有contract、prompt、claim與失敗不改寫。
