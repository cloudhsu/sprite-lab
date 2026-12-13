# 日誌封面加上 CloudBox logo

文件 ID：DEVLOG-COVER-LOGO-20261213｜版本 1.0｜2026-12-13｜root 維護｜狀態：本機封面修改與來源追溯，不代表線上貼文更新或作者美術驗收（作者尚未驗收）。

使用者指示（2026-12-13，原話）：「也派人幫我更新一下sprite-lab,並把cloudbox logo也在那邊存一份, 然後派人幫我把所有lab的日誌封面加上cloudbox-logo後commit push」；後續更正：「直接複寫原本的封面即可，不要多一張圖」。

- 範圍：各系列 devlogs 內已登記文章的 `01_主題封面.png`，共 73 張（layer L001–L056、pose P001–P017；anatomy／video／comparison 目前沒有文章）。原封面就地覆寫，不另存副本；修改前位元組以 Git 歷史保存（本批前一提交 `d7ccc3ee`）。
- 已發布篇（依各系列 publication-status.json）：L001–L013、P001–P003，共 16 篇的本機封面已改；線上已發布的貼文圖片不會因此同步，兩者此後不同。
- 不改：research/publications 下 29 張封面歷史副本、`final-output-hashes.json`、各 build-receipt、遷移 before.json 等凍結紀錄，以及 02–06 配圖與 TXT。
- logo：`shared/brand/cloudbox_logo_transparent.png`（sha256 `fafd4e60…`），裁去透明邊後縮為 150px 高，以預乘 alpha 縮放後 alpha 合成，無底框。位置對全部封面家族相同：右上，box `[909,125,1040,275]`，位於系列標題右側空白帶、主圖上方。寫入前檢查 box 必須是純背景，已有 logo 則略過，其他內容拒寫。
- 重建：`python tools/add_cover_logo.py`（可重跑，已有 logo 即略過）；之後 `python tools/devlog_series.py --lab layer` 與 `--lab pose` 刷新 post.json／manifest／index／SHA256SUMS。`tools/build_pose_story.py` 產生第一張卡時同步合成 logo。layer 各批次與 pose P001–P006 的舊產生器屬歷史批次；若重跑它們，之後須再執行 add_cover_logo.py。

紀錄：
- [receipt-A01.json](receipt-A01.json)：逐張封面 before／after sha256、合成前判定（73 張均為 blank）。
- [rerun-check-A01.json](rerun-check-A01.json)：寫入後重跑 `--check`，73 張判為已有 logo、0 寫入、0 拒寫。

已知觀察（待使用者決定）：logo 原檔的「CloudBox」字為白字細灰邊，在 72 張淺底封面上對比偏弱；深底 L056 清楚。本批照原檔合成，不自行改色。
