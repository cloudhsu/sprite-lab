# R030 重現範圍

1. 原封不動保留 attempts 的兩份 prompt、tool-packet、function-call、raw、gui-result、selected-execution-evidence。模型底層 UNKNOWN，不能承諾重新呼叫產生相同圖；本輪兩次額度已關閉。
2. 在根目錄執行 `python sprite-layer-lab/evidence/experiments/R030/verify_replay.py`。它在被忽略的 runtime 另建全新 APP 結構，拷入同一批 raw、觀測及依賴，執行既有量測、預覽與點圖，核對 9 份輸出 SHA。沒有新產圖，也不覆寫真實 catalog。
3. 實際共享頁驗證用 `node sprite-layer-lab/evidence/experiments/R030/verify_viewer.mjs`，依既有 HTTP 8765／QA Chrome 9228。它核對原生 hash、兩來源各九種檢視、禁止來源播放／假合成、舊 84 版資料、64 格 hash／原 745ms 與流程圖。
4. 保留查核 `verify_preservation.py` 使用基準提交 99dbfbc，比對原 40 篇 280 份發文 TXT／PNG及根目錄一份 TXT，並核對 R017–R029 凍結清單。

量測只換回原座標，不對回圖進行配準。透明底、閱讀裁窗與疊點屬診斷圖，沒有當人物像素輸出。相同本機 Python／Pillow／numpy／字型是逐位元重播依賴。
