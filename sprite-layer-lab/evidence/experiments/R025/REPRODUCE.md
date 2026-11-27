# R025 儲存來源重播

複製analyze_pair.py、measure_geometry_v2.py、viewport.py、contracts/trial-v2.json、inputs/01-A-target1024.png、兩組原圖與astra-A/V-observations.json到全新runtime/REPLAY-R025-*；建立checks/previews後依序執行兩腳本。比較raw-pixel-report、geometry-report、guide-A-V-canonical及A/V三底五份輸出hash。全新隔離目錄，不寫原實驗。

bound measure_geometry.py是未執行的v1，為保留preflight證據而不改；實際分析用經Astra覆核的measure_geometry_v2.py。重播只驗算保存來源與相同本機Python/Pillow/numpy/字型，不呼叫模型、不宣稱隨機產圖能逐位元重現；AI估點重算不是新獨立觀察。
