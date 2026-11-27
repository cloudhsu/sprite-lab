# R024 儲存原圖的重播範圍

1. 複製analyze_pair.py、measure_geometry.py、contracts/trial-v1.json、inputs/01-RIGHT-target1024.png、A/D的raw.png與reviews/astra-A/D-observations.json，到全新runtime/REPLAY-*目錄；原實驗檔不寫入。
2. 建checks與previews，依序執行analyze_pair.py及measure_geometry.py。比較raw-pixel-report、geometry-report、guide-A-D-raw與A/D三底PNG雜湊。共同階段verify-replay.py保存實際命令、exit與相等檢查。
3. 這是儲存來源的診斷重算，不呼叫模型，不宣稱生成隨機性可逐位元重現；依賴本機相同Python/Pillow/numpy及字型。

原始raw先與exact artifact配對；七個點由既有Astra目視估計。重播程式可核相同算術，不能把相同AI點位計成新的獨立觀測或美術接受。
