# Sprite Pixel Lab

文件 ID：PIXEL-ENTRY-001｜v1.4｜2026-12-16｜維護 root｜作者驗收：使用者。

本 Lab 研究 **AI 搭建並使用像素工具直接繪製角色與動作**。第一步做出可編輯、可重播、有像素美術完成度的同角色正面圖，再選風格／細緻度，之後做N/E/S/W四方向動作，穩定後才八向。Pyxel可供繪製API及播放驗證，工具不限一款；雲端PixelLab是另一個候選服務。原始研究留在本Lab的research，根evidence只收技能蒸餾。

- [實驗定義](EXPERIMENT_DEFINITION.md)、[樣式選擇草案](STYLE_TARGET.md)、[現行方法](METHOD.md)、[分階段計畫](EXPERIMENT_PLAN.md)
- [紅白機／超任／後期參考範例](../docs/pixel-art-tools/PIXEL_ART_REFERENCES.md)：先用同角色正面決定樣式，不直接套用別款角色。
- [R001 契約](research/experiments/R001/contract.json)、[實測結果](research/experiments/R001/RESULTS.md)
- [統一成果檢視器](viewer/index.html)：左側選實驗，一次看一項差異；原圖／BOX、重畫階段、深淺背景、整數放大、來源與圖層。歷史動畫與外部參考在折疊區。
- [X 系列日誌](devlogs/index.html)：新篇草稿，作者尚未驗收。
- 共用工具／免費通道調查：[docs/pixel-art-tools](../docs/pixel-art-tools/README.md)。未呼叫新雲端服務。

目前作者接受**B原圖與BOX正面靜態成品**，拒絕NEAREST與AI看圖空白重畫；[精確圖檔與回饋](research/reviews/OWNER-20261215-02/decision.json)。R002一般版未單獨驗收，R003 Q版及A來源分支保留失敗。先依[正面比較計畫](research/plans/FRONT-COMPARE-20261215/PLAN.md)完成產圖與工作流決策，暫不擴其他方向或動作。X001～X006為不同時點的研究日誌，保留原作者文圖，不用新結論回寫舊稿。

重播一般版的可編輯來源：在專案根執行 `python sprite-pixel-lab/tools/replay_drawing.py --source research/experiments/R002/drawing-A02.json --name normal-check`。輸出到新建的runtime/REPLAY-normal-check，不覆寫研究；名稱已存在就換新名稱。Q版來源改為research/experiments/R003/drawing-A03.json。這只重播繪圖指令，不會呼叫圖片模型。

最新[R006取樣比較](research/experiments/R006/RESULTS.md)與[R007 B參照原生重畫](research/experiments/R007/RESULTS.md)都在新版同頁保留。預設先看已接受的B原圖與BOX；切R006看取樣差異，切R007看被否決重畫與全部10層。[R008](research/experiments/R008/RESULTS.md)因實際prompt偏離停止，1call／0有效B樣本；[R009](research/experiments/R009/RESULTS.md)以原B請求、檔案直接載入重產兩次，原圖及同一BOX後製分開驗收；候選不能繼承原B接受。網址可保存實驗／候選／階段，例如 `#experiment=R009&variant=1-BOX&stage=final&zoom=4&bg=dark`。

畫面下方「複製比較與回饋」會附當前圖檔路徑、SHA256、階段及實際倍率，貼回對話即可；不會改正式驗收或發布狀態。載入期間按鈕停用，切換實驗時保留當次文字草稿。

目前新增[R010部位診斷](research/experiments/R010/RESULTS-AMENDMENT-A02.md)：頭髮、持劍手、空手、鞋子可切原圖／BOX局部，支援8×／12×，裁切保留實際長寬。[R013參照內容比較](research/experiments/R013/RESULTS.md)固定同提示詞與後製，兩種參照各2張；R012控制圖1張＋R013新產3張。[最新作者回饋](research/reviews/OWNER-20261216-02/decision.json)只對第2組比較圖2／B02 BOX給相對偏好，尚未確認接受，其raw及其餘候選未驗收。上下排版該圖在下方，圖卡使用固定比較圖1／2編號。R009重產1／BOX否決維持有效，原因為頭髮、鞋子、手。

最新[七輪正面工作流盤點](research/plans/FRONT-SWEEP-20261216/RESULTS.md)：R014濾鏡、R015透明門檻、R016減色時機、R017色彩空間／精度、R018固定／自適應色盤、R019局部參照、R020原生尺寸要求。前五輪0產圖，保存15張重播與27張新後製候選；後兩輪共6次新產圖、等待259.132秒。R020兩張raw均為1254²，原生128²符合0/2，BOX衍生128²不補算。全部新圖另待作者驗收。

同一viewer目前19個入口、61種比較，依來源／方法選一組比較圖1／2，各輪顯示實際流程與原圖、配方、差異mask、色盤及原始檢查連結。X010–X014為相應新草稿，各一TXT含FB／三段Threads／IG與六PNG，同一日誌頁；三平台均未發布。舊作者文圖保留。METHOD v0.8與既有凍結契約保留本輪起點，不因新候選機械通過而變更接受基準；新結果以七輪盤點及各輪來源為準。

本輪依使用者偏好，由原Luna直接依imagegen技能用內建產圖；API額度來源為使用者告知，待可用再續API對照。本輪沒有API呼叫，底層影像模型／seed仍UNKNOWN。日誌X008說明部位診斷，X009記參照來源實驗；都是本機未發布草稿，作者尚未驗收。

新增X007記錄原B選擇、R008執行偏差與R009重產／耗時，三平台維持草稿；[同一日誌閱讀頁](devlogs/index.html)有FB、Instagram、Threads各自複製及三欄發布勾選。原X001～X006文圖未變。

目前UI驗證入口：`node sprite-pixel-lab/tools/verify_pixel_review.mjs <新的收據路徑.json>`，需既有CDP瀏覽器與8769服務。舊verify_web／verify_scope／verify_reference_trial／verify_delivery入口轉接此驗證；原腳本保存在research/ui/REVIEW-20261215/before。各收據描述當時實際覆蓋範圍，不能由轉接推定重跑舊全系列發布審核。

啟動本機檢視：在專案根目錄執行 `python sprite-pixel-lab/serve_viewer.py`，再開啟 <http://127.0.0.1:8769/viewer/>。不要直接以 file URL 開成果頁，資料透過本機 HTTP 讀取。

Pyxel 互動視窗：`sprite-pixel-lab/runtime/venv/Scripts/python.exe sprite-pixel-lab/tools/pyxel_player_a02.py`；Space 暫停，R 重播，745ms後停F08。原生 headless 測試與互動視窗分開報告，不由一項推定另一項通過。原A01及修正原因見 [追加紀錄](research/experiments/R001/AMENDMENT-A02.md)。

環境未入版控，可用 `python -m venv --system-site-packages sprite-pixel-lab/runtime/venv`，再以該環境 `pip install --only-binary=:all: --no-deps pyxel==3.0.7` 建立；Pillow／NumPy 版本見 R001 contract，需自行依紀錄準備。重現須用新實驗目的地，工具遇到既有凍結輸出會停止。
