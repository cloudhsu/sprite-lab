# Sprite Pixel Lab

文件 ID：PIXEL-ENTRY-001｜v1.0｜2026-12-15｜維護 root｜作者驗收：使用者。

本 Lab 使用 **Pyxel（Python 遊戲引擎）**研究像素素材、色盤、固定錨點與動畫顯示。雲端 **PixelLab AI** 是另一個服務，不能混稱同一工具。原始研究留在本 Lab 的 `research/`；根目錄 evidence 只收技能蒸餾。

- [現行方法](METHOD.md)、[後續實驗](EXPERIMENT_PLAN.md)
- [R001 契約](research/experiments/R001/contract.json)、[實測結果](research/experiments/R001/RESULTS.md)
- [統一成果檢視器](viewer/index.html)：逐格、非等速動畫、深淺背景、整數放大、原生 Pyxel 擷取。
- [X 系列日誌](devlogs/index.html)：新篇草稿，作者尚未驗收。
- 共用工具／免費通道調查：[docs/pixel-art-tools](../docs/pixel-art-tools/README.md)。未呼叫新雲端服務。

啟動本機檢視：在專案根目錄執行 `python sprite-pixel-lab/serve_viewer.py`，再開啟 <http://127.0.0.1:8769/viewer/>。不要直接以 file URL 開成果頁，資料透過本機 HTTP 讀取。

Pyxel 互動視窗：`sprite-pixel-lab/runtime/venv/Scripts/python.exe sprite-pixel-lab/tools/pyxel_player_a02.py`；Space 暫停，R 重播，745ms後停F08。原生 headless 測試與互動視窗分開報告，不由一項推定另一項通過。原A01及修正原因見 [追加紀錄](research/experiments/R001/AMENDMENT-A02.md)。

環境未入版控，可用 `python -m venv --system-site-packages sprite-pixel-lab/runtime/venv`，再以該環境 `pip install --only-binary=:all: --no-deps pyxel==3.0.7` 建立；Pillow／NumPy 版本見 R001 contract，需自行依紀錄準備。重現須用新實驗目的地，工具遇到既有凍結輸出會停止。
