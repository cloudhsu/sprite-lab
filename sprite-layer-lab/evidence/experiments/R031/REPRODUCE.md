# R031 重現方式

1. 保留兩份逐位元相同tool-packet、各自function-call、raw、gui-result、selected-execution-evidence與完整artifact路徑收據。底層模型、seed未知，兩筆額度已關閉，不重新呼叫模型。
2. 執行 `python sprite-layer-lab/evidence/experiments/R031/verify_replay.py`：在忽略的runtime另建空APP結構，以同raw與同AI觀測重跑量測、預覽和點圖；九份輸出逐位元相同。不是獨立解剖評分或再現AI生成。
3. `node sprite-layer-lab/evidence/experiments/R031/verify_viewer.mjs` 查兩來源各九種檢視、原生SHA、來源禁播與無假合成，並核舊86個版本、64張舊格／56獨立內容／745ms。
4. `verify_preservation.py` 用1cc9e20基準，核舊41篇287份文圖與額外根TXT，及R017–R030十四份凍結清單。

兩張都是固定192近景，不存在本輪新全畫布控制；閱讀裁窗只顯示，不供raw配準。METHOD0.23核心逐位元沿用，source-only wrapper除輪次外AST與前輪相同。
