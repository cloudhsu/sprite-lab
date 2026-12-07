# R032 重現範圍

1. 契約、13份原始輸入拷貝、未標記觀測及其鎖定hash是校準輸入。METHOD-used是0.23；METHOD-after快照於校準後建立，不能冒充事前輸入。
2. `python sprite-layer-lab/evidence/experiments/R032/verify_replay.py` 在被忽略的新runtime目錄重跑同幾何／同AI觀測，五份報告與圖逐位元相同。沒有再叫Astra觀測或產圖。
3. `calibrate.py` 的主對照用精確設計點，次要對照先存PNG、讀回RGBA驗相同像素，再按顏色取中心；兩者不是獨立姿勢案例。初版使用記憶體取回，修版保留history，數值逐項確認相同。
4. `node sprite-layer-lab/evidence/experiments/R032/verify_viewer.mjs` 實際核原導引SHA、五種檢視、禁播／無假合成、流程SVG與R032進度；舊88個版本內容保留。

受同一本機Python/numpy/Pillow/字型影響；重播證明確定性處理可重現，不是美術或解剖真值。image_gen從未在本輪呼叫，generation-hold原位元保持不變。
