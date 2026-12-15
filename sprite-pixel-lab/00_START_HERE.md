# Sprite Pixel Lab

文件 ID：PIXEL-ENTRY-001｜v1.1｜2026-12-15｜維護 root｜作者驗收：使用者。

本 Lab 研究 **AI 搭建並使用像素工具直接繪製角色與動作**。第一步做出可編輯、可重播、有像素美術完成度的同角色正面圖，再選風格／細緻度，之後做N/E/S/W四方向動作，穩定後才八向。Pyxel可供繪製API及播放驗證，工具不限一款；雲端PixelLab是另一個候選服務。原始研究留在本Lab的research，根evidence只收技能蒸餾。

- [實驗定義](EXPERIMENT_DEFINITION.md)、[樣式選擇草案](STYLE_TARGET.md)、[現行方法](METHOD.md)、[分階段計畫](EXPERIMENT_PLAN.md)
- [紅白機／超任／後期參考範例](../docs/pixel-art-tools/PIXEL_ART_REFERENCES.md)：先用同角色正面決定樣式，不直接套用別款角色。
- [R001 契約](research/experiments/R001/contract.json)、[實測結果](research/experiments/R001/RESULTS.md)
- [統一成果檢視器](viewer/index.html)：逐格、非等速動畫、深淺背景、整數放大、原生 Pyxel 擷取。
- [X 系列日誌](devlogs/index.html)：新篇草稿，作者尚未驗收。
- 共用工具／免費通道調查：[docs/pixel-art-tools](../docs/pixel-art-tools/README.md)。未呼叫新雲端服務。

目前[R002一般比例](research/experiments/R002/RESULTS.md)尚未驗收；[R003 Q版最新A03](research/experiments/R003/RESULTS-A03.md)已被作者否決造型，[原稿與追加回饋保留](research/experiments/R003/amendments/OWNER-REVIEW-20261215.json)。R004／R005最新作者回饋為A不接受、B比較偏好，尚未確認B定稿，見[樣式表](STYLE_TARGET.md)；沒有新四向動畫。操作教學X001、縮圖稿X002、探索X003均保留；X004／X005分別說明A失敗例與B如何從身份圖生成像素風參照，再用同規則工具處理。其他[工作流選項與下一輪建議](../docs/pixel-art-tools/WORKFLOW_OPTIONS.md)分列已測／未測。R001仍是前處理研究，見 [原範圍更正](research/amendments/PIXEL-SCOPE-20261215/README.md)。

重播一般版的可編輯來源：在專案根執行 `python sprite-pixel-lab/tools/replay_drawing.py --source research/experiments/R002/drawing-A02.json --name normal-check`。輸出到新建的runtime/REPLAY-normal-check，不覆寫研究；名稱已存在就換新名稱。Q版來源改為research/experiments/R003/drawing-A03.json。這只重播繪圖指令，不會呼叫圖片模型。

最新[R006取樣比較](research/experiments/R006/RESULTS.md)與[R007 B參照原生重畫](research/experiments/R007/RESULTS.md)已完成，X006記錄兩種縮格與重畫／握柄局改；[同頁對照](viewer/index.html#front-method-comparison)可切原尺寸、深淺底及重畫階段，保留全部10層。新方法與造型作者尚未驗收，沒有新增產圖或方向動畫。R007重播來源可用research/experiments/R007/drawing-A02.json搭配上面的工具，指定新runtime名稱。

啟動本機檢視：在專案根目錄執行 `python sprite-pixel-lab/serve_viewer.py`，再開啟 <http://127.0.0.1:8769/viewer/>。不要直接以 file URL 開成果頁，資料透過本機 HTTP 讀取。

Pyxel 互動視窗：`sprite-pixel-lab/runtime/venv/Scripts/python.exe sprite-pixel-lab/tools/pyxel_player_a02.py`；Space 暫停，R 重播，745ms後停F08。原生 headless 測試與互動視窗分開報告，不由一項推定另一項通過。原A01及修正原因見 [追加紀錄](research/experiments/R001/AMENDMENT-A02.md)。

環境未入版控，可用 `python -m venv --system-site-packages sprite-pixel-lab/runtime/venv`，再以該環境 `pip install --only-binary=:all: --no-deps pyxel==3.0.7` 建立；Pillow／NumPy 版本見 R001 contract，需自行依紀錄準備。重現須用新實驗目的地，工具遇到既有凍結輸出會停止。
