# R054 metadata 更正 A02：地面線讀側

2026-12-15｜root 實際瀏覽器檢查發現 B 配方白名單保留了 motion_reference，卻漏了 renderer 讀取的頂層 pivot，因此 B 無法顯示地面線。A 有顯示。這是候選配方 metadata 缺項，不是手臂移位。

保留 B.json、B.png 與原結果，追加 B-metadata-A02.json：只補原控制配方的同一頂層 pivot，給獨立 ID 及 amendment 來源；六個圖層、座標、疊序、像素與 B.png hash 不變。viewer 的 B/F02 composition_record 改指新配方。

原 source/image 重播檢查只能證明圖像，不足以證明地面參照顯示。修正後必須重新讀回實際地面線與 F02 原生圖，再驗連播；作者尚未驗收。此項沒有新候選或新產圖。
