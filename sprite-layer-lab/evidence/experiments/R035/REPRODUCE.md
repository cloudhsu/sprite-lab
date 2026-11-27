# R035 重現

根目錄執行 python -m unittest discover -s tests -v。執行 python sprite-layer-lab/evidence/experiments/R035/verify_replay.py，使用隔離runtime/REPLAY-R035-*及cached原觀測，比對26分析／PNG輸出。保持原資料不覆寫；不重新呼叫AI。

參照控制舊檔名reference-opaque-core-mask.png在R035實際表示來源alpha>0的指腹核心二值選取。二值mask255不代表來源alpha255。原R034同名檔確實alpha255過濾而全空，兩輪定義分別記錄。
