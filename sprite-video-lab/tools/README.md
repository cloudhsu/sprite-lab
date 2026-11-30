# 工具與能力狀態

本次沒有新增解碼、去背、補幀或產圖工具。影片模型與執行角色 UNSELECTED／UNASSIGNED；PATH 查詢 ffmpeg、ffprobe 為 NOT_FOUND，未安裝或修改環境。正式解碼前另確認實際路徑、版本、API 及輸出 PTS 的方法。

- 日誌：根目錄 `python tools/devlog_series.py --lab video`；唯讀核對加 `--check`。
- 結構：根目錄 `python tools/validate_labs.py`。
- 本機流程頁：於本 Lab 執行 `python serve_viewer.py`，只綁 127.0.0.1:8766，不替換其他服務。
- Sprite 檢查：先讀共享 game-art-pipeline 實際工具 API 與適用 profiles，再使用 METHOD 列出的 crop、matte、registration、sequence 檢查；目前全部 NOT_RUN。

統一 reader 只產生投影，不回寫作者 TXT／PNG。未產生的流程、影片與 sprite 不顯示為完成。
