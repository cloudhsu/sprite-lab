# R036 重現

python -m unittest discover -s tests -v 為標準測試入口。python sprite-layer-lab/evidence/experiments/R036/verify_replay.py 在忽略的runtime/REPLAY-R036-*隔離重跑raw分析及cached原生觀測量測，核14輸出。沒有新imagegen或新AI標點。

實際生成不是可deterministic重跑的操作：兩個原生raw、精確toolpacket、source/refhash、uniqueactualturn與full-output_hint收據才是當輪證據。所有budget已用完，禁止重送同attempt；新生成須新有界契約。
