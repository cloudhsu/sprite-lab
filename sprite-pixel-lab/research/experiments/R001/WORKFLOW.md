# R001 操作順序

文件 ID：PIXEL-R001-WORKFLOW｜2026-12-15｜原始研究，非根 evidence 蒸餾。

1. 讀治理及 registry；使用者要求建立 Pyxel 像素 Lab。原始圖像不搬移、不修改，新資料放本 Lab/research。
2. 查 PyPI 官方當日 Pyxel 3.0.7／Python >=3.11／MIT；建立 runtime/venv 隔離安裝。`install-receipt.json` 保留實際下載 URL、wheel hash 及 metadata；環境本身不提交。未讀 key、未登入外部服務。
3. 以既有 Pose `ATLAS-W-P011` 的8次曝光作固定來源。先準備 `contract.json`（來源 SHA、15 可見色、名義錨點／地面、745ms 時序、0 API預算、變因／判準／停止條件），再執行轉換。
4. `run_r001.py execute` 只改縮圖濾鏡，輸出 A/B 16格，深／淺底全格與原始統計。F08重用F01，保留為既有時序決策；不計獨立新生成。
5. `pyxel_player.py --smoke` 用原生 Pyxel Image.set／blt／flip／screen.save，在5ms模擬步長跑兩個745ms週期；捕捉8相位，實際耗時另記。不由headless推定互動視窗／裝置驗證。
6. root 看深淺底、原生framebuffer及網頁；Astra覆核與作者接受分開。問題以新輪或追加紀錄處理，不回寫原始來源。
7. 有實測發現才產 X001 一稿六圖並更新既有系列 reader；確認文圖來源、程式檢查、未驗收標示後 root commit/push、讀回遠端。

每步實際輸入、輸出與執行狀態見 contract、result、native/receipt、CHECKS 及 reviews，未執行的步驟不因本清單而算完成。原生遊戲內位移、碰撞和八方向未在R001宣稱完成。
