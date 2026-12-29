# 020 素材清單

狀態：預覽製作中——劇本五檔、關鍵幀、封面已完成；15 秒真動畫影片待生成（本 session 無影片生成工具，提示詞見 prompt.md，生成後存 `020-pauldron-diff-15s.mp4` 並補大小／SHA）。未發布、未寫 repo。

| 素材 | 本機路徑 | 大小 bytes | SHA-256 |
| --- | --- | ---: | --- |
| 產圖模型關鍵幀 720×1280 | `workspace/layer-lab-schedule/lab-video/020/keyframe.webp` | 169926 | `a2fb81b2c4977417169bdb2f3972e5ad8174d4c337901a06d4b886f09732128f` |
| 封面（由關鍵幀轉出 720×1280） | `workspace/layer-lab-schedule/lab-video/020/cover.jpg` | 61889 | `7004693c3c68dfc9a514b2f0c3acba9fb31b4395749d049b92e98195ca63d70b` |
| 成品影片 15 秒直式真動畫＋中文旁白 | 待生成：`workspace/layer-lab-schedule/lab-video/020/020-pauldron-diff-15s.mp4` | — | — |

## 影片來源

- 來源類型：Lab 解說實驗影片預覽，照 002（分層／紙娃娃）路線新寫劇本演過程，無原片影片。
- 主題出處：Layer Lab L027「只修肩甲怎麼證明其他地方沒變」——本機紀錄 `workspace/layer-lab-schedule/devlog-archive-staging-L027-L028/sprite-layer-lab/devlogs/L027_只修肩甲怎麼證明其他地方沒變/`（threads-rewrite／instagram-copy／dynamic-reel-caption，2026-12-17 改寫版）。原事實：清舊甲補衣料曾挖掉背部或留尖布角；保留修補遮罩與原始配方，合成後比對區域外像素；六方向四十八格為修圖範圍、另兩方向十六格保留原圖；製作清單非四十八次人工驗收；區外相同只支持守住範圍，區內仍可能錯側、雙邊、接痕不自然，要看原生圖與連播。
- 取材方式：不用原圖卡、未擷取已發布影片畫面；產圖模型做關鍵幀，影片模型做真動畫（待生成）。
- 角色造型來源：白髮、紅圍巾、藍色劍光，依雷恩既有造型方向；精靈圖示範，非遊戲畫面。
- 誠實標示：純影片演示，演的是想要的驗證流程，不是已做到自動 diff 驗收管線；實際還卡區內甲片正確性（錯側／雙邊／接痕）與逐格人工驗收未完成。
