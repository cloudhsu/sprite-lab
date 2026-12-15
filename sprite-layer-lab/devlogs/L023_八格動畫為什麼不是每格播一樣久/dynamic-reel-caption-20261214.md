# L023 動態 Reel 文案（2026-12-14）

狀態：Hsu 已於 2026-12-15 核准，待 2026-12-15 18:30 排程。原始文案保留在發文內容.txt，未被覆蓋。

Status: prepared 2026-12-14 ahead of the 2026-12-15 18:30 scheduling window, awaiting Hsu preview approval. NOT scheduled/published, no repo writes.
Format: 1080x1920, 30fps, 12s, silent AAC, h264. Actual 8-frame sprite playback loop (NW sword swing), not static cards. Playback slowed 4x (one 745 ms loop shown over 2.98 s, ~4 loops) so frame timing/reuse can be read.
Source frames: cloudhsu/sprite-lab, sprite-layer-lab/research/experiments/R016/composites/R016-NW-V002/NW-F01.png..NW-F08.png (same playback frames as L021/L022 pack). Facts verified against sprite-layer-lab/research/publications/LAYER-SERIES/posts/L023/post.json and L024/post.json, fetched 2026-12-14 via GitHub connector read tool.
Timing honesty note (L023): post.json verifies total 745 ms, overhead hold 140 ms, start-cut and main-cut 65 ms each. It does not list the other five frames' individual durations, so the on-screen bar is labeled 'TIMING BUDGET — 745 ms TOTAL (grouped)' with 'OTHER 5 FRAMES — 475 ms' (745-140-65-65). For display playback only, those five frames share the 475 ms remainder equally (95 ms each before the 4x slowdown); that equal split is a display assumption, not a claimed original value. Frame badges show ms only where verified (F3 overhead 140 ms per L023 evidence/pair label, F5 main cut 65 ms).
Reuse verification (L024): NW-F01.png and NW-F08.png as fetched are byte-identical (same sha256 c31f006f...), matching post.json '回站姿那格直接重用第一格 / 首尾同一張來源'. Body/free-hand/boots reuse with arm+sword swap is from post.json (NW follow-through example); no specific frame number is claimed for that swap on screen.


## L023 八格動畫為什麼不是每格播一樣久

File: L023-dynamic-reel.mp4 / preview L023-dynamic-reel-preview.jpg

English hook: Eight frames do not need equal timing.

English subtitles (burned in):
- Eight frames do not need equal timing.
- Overhead hold: 140 ms. Cuts: 65 ms each.
- Same phases, same timing, all eight directions.
- Recovery is still rushed. No blind test yet.

Facebook/IG Reel caption:

Eight frames do not need equal timing.

【2D 精靈圖研究｜分圖層生成實驗-23】

八格動畫為什麼不是每格播一樣久

把揮劍拆成八格之後，還有一件事要決定：每格停多久。

這次和 AI 做的試作，整段是 745 毫秒。舉劍過頭保留 140 毫秒，往前啟斬與主斬各是 65 毫秒。圖的張數相同，播放時間的安排，仍會影響準備、出力和收勢怎麼被看見。

我把每格要做的事放在共同時間表裡，讓八個方向沿用同一串相位。這樣看不同面向時，比較的才是同一次揮劍，而不是每個方向各自猜一套節奏。

不過，時間表存在不代表節奏已經最好。目前的連播仍有回收偏急等問題。要調整，就得把改了哪格、前後時間和實際播放一起留下來，不能只換一張比較好看的靜態圖。

後面如果比較六格和八格，我也會先固定整段時長，再看動作差異。否則一段播得比較慢，很容易被誤以為只是格數比較多就更順。

目前有的是這一套試作安排，還沒有等速與不等速播放的正式盲測結果。先把節奏說清楚，才知道下一次究竟在改什麼。

#獨立遊戲 #遊戲開發 #開發日誌 #角色動畫 #Claude #Codex #AI協作 #AIAgent

Sprite Lab：https://github.com/cloudhsu/sprite-lab
