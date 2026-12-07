# R033 重現

在專案根目錄執行 python -m unittest discover -s tests -v。輸入與觀測由 inputs/source-receipt.json、checks/observation-lock.json 及 C001 核對。

執行 python sprite-layer-lab/evidence/experiments/R033/verify_replay.py，於已忽略 runtime/REPLAY-R033-* 建立隔離目錄，使用既有觀測，不再呼叫 AI。核對 contact-report 及九張未裁分析 PNG，共十輸出。原腳本有輸出存在保護，不覆寫凍結來源。

讀圖板使用微軟正黑體；字型 hash、共同裁窗與倍率存 checks/display-receipt.json。數值不依賴閱讀裁窗或字型。
