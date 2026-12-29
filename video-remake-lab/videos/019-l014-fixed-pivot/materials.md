# 素材清單

狀態：預覽，未發布，未寫 repo。

| 素材 | 本機路徑 | 大小 bytes | SHA-256 |
| --- | --- | ---: | --- |
| 成品影片 15.0 秒 720×1280 直式，中文旁白＋燒入字幕 | `workspace/layer-lab-schedule/lab-video/019/019-l014-fixed-pivot-15s.mp4` | 1959707 | `ea5038e6a54ee4746a7917efebbd1c09af50d37da8b68e4c8a199296f0b325e0` |
| 封面 | `workspace/layer-lab-schedule/lab-video/019/cover.jpg` | 168810 | `274708855f274cd83776b8c75a2011e27060a17bd8a7abe793a6adb5c3ec1826` |
| 產圖關鍵幀（劍低，去背） | `workspace/layer-lab-schedule/lab-video/019/keyframe-low.png` | 334940 | `8e2e468a5c51dff39f27650d27f4cec50aee844f829bf5858ce515e9d8e9a5e9` |
| 產圖關鍵幀（劍舉高，去背） | `workspace/layer-lab-schedule/lab-video/019/keyframe-high.png` | 286067 | `4f3c1fde17bacb50bbb602881785533a52cbdb1cd88e2848419d4a53fb813074` |
| 旁白音訊（15s） | `workspace/layer-lab-schedule/lab-video/019/narration-15s.m4a` | 123172 | — |
| 組裝程式 | `workspace/layer-lab-schedule/lab-video/019/build.py` | — | — |
| 預覽幀（錯誤版／穩定版） | `preview-wrong.jpg`、`preview-stable.jpg` | — | — |

## 來源與限制

- 概念出處：Sprite Layer Lab L014「讓動畫站得住，要先有固定的比較基準」（`sprite-layer-lab/devlogs/L014_讓動畫站得住_要先有固定的比較基準/`；本機文案包 `workspace/proactivity/L014-三平台發文包.md`）。不用原圖卡，未擷取已發布影片畫面。
- 角色造型：白髮、紅圍巾、藍色劍光，依雷恩既有造型方向；精靈圖示範，不是遊戲畫面。
- 製作方式限制（重要）：本次 subagent 環境無影片生成工具，成品是產圖關鍵幀＋程式逐格組裝的教學動畫，不是 002 那種影片模型真動畫；動作只有劍低／舉高兩姿勢交替，圍巾與身體無連續變形。詳見 `prompt.md`。
- 誠實標示：純影片演示；地面線是參照不是鞋底同高；目前只是預覽座標與連播檢查，不等於遊戲世界位移或碰撞已驗證。
