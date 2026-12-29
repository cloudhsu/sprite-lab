# 提示詞與製作方式

## 重要：製作方式與原定路線的差異

原定照 002 路線用產圖模型＋影片模型真動畫。本次執行環境（subagent）只有產圖工具、沒有影片生成工具，因此改為：產圖模型生成兩張同角色關鍵幀（劍低／劍舉高，綠幕），去背後以程式逐格組裝動畫（姿勢交替連播、包圍盒置中偏移 vs 固定支點偏移、標記與字幕燒入），中文旁白以 TTS 合成。這不是影片模型真動畫，不要對外宣稱是；若要 002 同級的影片模型版，需由有影片工具的 agent 以本檔劇本重做。

## 產圖提示詞 1（劍低）

Vertical 9:16 Japanese cel anime teaching keyframe, full body sprite of a young swordsman with spiky white hair, long red scarf, dark blue coat, holding a glowing blue longsword LOW beside his leg, standing side view facing right, feet at bottom center, entire body and sword fully inside frame with generous margin. Solid flat pure green background (#00FF00) everywhere, no checkerboard, no ground, no shadow, no text, no UI, no other characters. Clean sprite illustration, crisp edges.

## 產圖提示詞 2（劍舉高，以圖 1 編輯）

Edit the first image: keep the exact same white-haired swordsman character, same red scarf, same dark blue coat, same art style, same body position and same feet position, same solid flat pure green background (#00FF00). Only change the pose: raise his glowing blue longsword HIGH above his head with arm extended upward, so the sword tip reaches near the top of the frame and the character silhouette becomes much taller. Full body still inside frame. No text, no UI, no ground, no shadow, no other characters.

## 組裝參數（build.py）

- 720×1280、30fps、15.0s；兩姿勢交替（前段每 0.9s、尾段每 0.55s，交界 18% 交叉淡化）。
- 0–7s 錯誤版：每格以自身包圍盒中心對齊 (360,575)，紅虛線框＋中心十字。
- 7–8s 偏移平滑收斂；8–15s 正確版：固定座標、腳下支點十字＋地面線，藍虛線包圍盒照常變形。
- 字幕依旁白分段燒入；旁白 TTS（zh，speed 115）原長 17.2s，以 atempo 1.18 壓至 15s 內。
