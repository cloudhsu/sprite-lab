# R022 重算與保護邊界

本輪兩張來源都退回，沒有正式合成配方、mask或新動畫。可重現的是已保存來源的診斷與決策依據；生成本身不保證隨機結果重現，兩次額度已用完並關閉。

1. 先讀 `contracts/trial-v2.json`、`contracts/amendment-001.json`、`checks/measurement-policy.json`。v1將握柄點誤稱腕口，保留但未送出；兩份job下的v1-not-submitted也是未送出的草稿。
2. 以各attempt的 `raw.png`、`inputs.json`、`selected-execution-evidence.json`核對來源。A另存實際工具prompt與JS；B以 `tool-packet.json`直接送入工具。作者prompt與實際prompt的末尾換行差異已記錄。兩張原生1254 RGBA及alpha均未修改。
3. 讀兩份 `reviews/astra-*-observations.json`，區分真正腕口、掌中心與導引控制點。估點是AI目視，不是自動骨架偵測，也不是人體骨長真值。
4. 原圖的尺寸、alpha與同座標三底由 `analyze_pair.py`產生；控制鏈／武器的區間與整片平移殘差由 `measure_geometry.py`計算。current腳本由區間推導尺度FAIL，採用決策另引用review；history保留v1與原報告，數字未變。
5. 封存路徑不要重跑寫入器。根目錄可執行 `python sprite-layer-lab/evidence/publications/DEVLOG-20261127-R022/verify-replay.py`，它只複製必要來源與腳本到全新的runtime目錄，重算兩份報告及三張預覽，與原件逐位元比較，0產圖。初次結果在該publication job的 `checks/replay.json`與四份raw logs；目前driver每次自動建立新的 `checks/replays/UTC時間/` 收據資料夾，亦可用 `--output-dir`指定全新publication evidence子目錄，不覆寫先前收據。已執行的v1 driver保留在publication history。
6. 日誌的來源與文案在publication job；正常刷新只用 `python tools/devlog_series.py --lab layer`。初次prepare／register會拒絕既有文章，不覆寫作者TXT。六PNG以現有immutable renderer製作，沒有為說明圖增加產圖呼叫。
7. 新生成要另建下一輪契約、新的reviewed allowance及新attempt；不可重用已開始的R022工作。CLI模型前writer衝突與A存檔指令失敗保留，均不算imagegen失敗，也未因此重產。

隔離重算使用同一已安裝Python／Pillow／numpy、Windows字型與PNG壓縮環境，版本及字型hash見publication checks/dependencies.json；並非跨平台密封建置。正式人物的八方向64格沿用R016，這輪只重新驗證其讀取hash及745ms播放，沒有宣稱重新產生或美術驗收。
