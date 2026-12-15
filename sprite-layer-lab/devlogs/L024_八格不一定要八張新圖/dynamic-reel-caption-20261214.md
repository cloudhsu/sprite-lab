# L024 動態 Reel 文案（2026-12-14）

狀態：Hsu 已於 2026-12-15 核准，待 2026-12-15 18:30 排程。原始文案保留在發文內容.txt，未被覆蓋。

Status: prepared 2026-12-14 ahead of the 2026-12-15 18:30 scheduling window, awaiting Hsu preview approval. NOT scheduled/published, no repo writes.
Format: 1080x1920, 30fps, 12s, silent AAC, h264. Actual 8-frame sprite playback loop (NW sword swing), not static cards. Playback slowed 4x (one 745 ms loop shown over 2.98 s, ~4 loops) so frame timing/reuse can be read.
Source frames: cloudhsu/sprite-lab, sprite-layer-lab/research/experiments/R016/composites/R016-NW-V002/NW-F01.png..NW-F08.png (same playback frames as L021/L022 pack). Facts verified against sprite-layer-lab/research/publications/LAYER-SERIES/posts/L023/post.json and L024/post.json, fetched 2026-12-14 via GitHub connector read tool.
Timing honesty note (L023): post.json verifies total 745 ms, overhead hold 140 ms, start-cut and main-cut 65 ms each. It does not list the other five frames' individual durations, so the on-screen bar is labeled 'TIMING BUDGET — 745 ms TOTAL (grouped)' with 'OTHER 5 FRAMES — 475 ms' (745-140-65-65). For display playback only, those five frames share the 475 ms remainder equally (95 ms each before the 4x slowdown); that equal split is a display assumption, not a claimed original value. Frame badges show ms only where verified (F3 overhead 140 ms per L023 evidence/pair label, F5 main cut 65 ms).
Reuse verification (L024): NW-F01.png and NW-F08.png as fetched are byte-identical (same sha256 c31f006f...), matching post.json '回站姿那格直接重用第一格 / 首尾同一張來源'. Body/free-hand/boots reuse with arm+sword swap is from post.json (NW follow-through example); no specific frame number is claimed for that swap on screen.


## L024 八格不一定要八張新圖

File: L024-dynamic-reel.mp4 / preview L024-dynamic-reel-preview.jpg

English hook: Eight frames do not need eight new drawings.

English subtitles (burned in):
- Eight frames do not need eight new drawings.
- Back to stance? Frame 8 reuses frame 1.
- Body, free hand, boots reused. Arm + sword swapped.
- Fewer drawings is not more natural motion.

Facebook/IG Reel caption:

Eight frames do not need eight new drawings.

【2D 精靈圖研究｜分圖層生成實驗-24】

八格不一定要八張新圖

八格動畫，不一定要為八格各產一張全新的圖。

這次和 AI 做揮劍，最後回到站姿的那格，明確重用第一格。首尾是同一張，就能先排除這個接點因為重新產圖而出現的幾何差異。

還有一個比較細的例子：左上方向的隨揮，沿用前一格已經踩穩的身體、空手和雙靴，再換上下一格的完整右臂與劍。這樣保住了前腳落點，以及先前處理過的部位，不必每次都重畫整個人。

但重用也有代價。那次身體停留，省略了原本很小的軀幹傾斜；護手和另一邊護臂靠近，後面接回收也仍然偏急。不是把畫面接起來，就代表動作已經自然。

所以我想留下的不是「少產幾張就成功」這種結論，而是這一格重用了哪個部位、保住什麼、又犧牲什麼。這些都要跟真正的連播一起看。

分圖層讓這種選擇做得到。要不要採用，最後還是看整段動作，而不是只看節省了幾次呼叫。

#獨立遊戲 #遊戲開發 #開發日誌 #分層動畫 #Claude #Codex #AI協作 #AIAgent

Sprite Lab：https://github.com/cloudhsu/sprite-lab
