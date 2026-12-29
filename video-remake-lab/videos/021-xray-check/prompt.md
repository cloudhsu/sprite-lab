# 提示詞（021 透視檢查）

## 產圖模型關鍵幀（已生成，720×1280）

Vertical 9:16 Japanese cel anime teaching keyframe, full body character centered on a light gray and white checkerboard transparency background like image-layer software canvas. A young swordsman sprite with messy white hair and a long red scarf, dark outfit with light armor pieces, dynamic three-quarter pose turning his torso. His front torso and near shoulder are semi-transparent like frosted glass at about 45 percent opacity, so through his body you can clearly see the hidden far arm behind his torso, solid and brightly lit, gripping a long sword whose blade extends out behind his back; the hidden arm and sword are fully opaque and vivid while only the front body layer is translucent. Small soft cyan glow highlights at the hidden shoulder, elbow and sword grip joints to show inspection points. A faint blue sword-light arc. Clean bold outlines, flat cel shading, no text, no letters, no numbers, no UI, no watermark. This is a sprite layer x-ray inspection demonstration, not a game screenshot.

產出：`keyframe.webp`（同目錄 media-generation 原檔），封面 `cover.jpg` 由關鍵幀轉出 720×1280。

## 影片模型真動畫（待生成，15 秒直式 720×1280，中文旁白）

以 `keyframe.webp` 為起始關鍵幀／角色參考，生成 15 秒真動畫（角色姿勢與位置真的動，不是單幀推鏡、不是濾鏡）：

Vertical 9:16 Japanese cel anime teaching animation, 15 seconds, checkerboard transparency background like image-layer software canvas. Same white-haired swordsman with long red scarf and blue sword light throughout, clean bold outlines, flat cel shading, no text, no letters, no numbers, no UI, no watermark.

- 0-3s: The fully opaque swordsman turns and swings; his far arm and sword are completely hidden behind his torso, only the sword tip peeks out. He cranes his neck trying to see behind his own back, cannot, and shrugs.
- 3-7s: His front torso and near shoulder fade to about 45 percent opacity like frosted glass. Through the translucent body, the hidden far arm and the hand gripping the sword behind his back become clearly visible, staying vivid and fully opaque. Soft cyan glow dots light up in sequence at the hidden shoulder, elbow and sword grip. Slight camera side move shows the front and back layers are separate.
- 7-11s: Brief wrong version: the whole character washes out pale and blurry at once, hidden arm included, nothing readable, a red X flashes and vanishes. Cut back to the correct version: only the front body layer is translucent, the hidden layer behind stays vivid, joints clearly readable.
- 11-15s: Opacity returns to fully opaque, he swings the sword with a blue arc and freezes in a hero pose. Just before the freeze, one small patch behind his shoulder that was never drawn stays empty and is not filled in. End on the complete opaque sprite.

Narration (Mandarin Chinese, calm teaching voice, exactly this text):
「正式圖裡，身體擋住後面的手和劍，根本檢查不了。把保存的來源層按原座標變半透明疊回來，藏起來的接點就看見了。但沒畫出的部分，透視也變不出來。看得見，不等於正確。」

Negative: no small text, no UI panels, no numbers, do not make the whole character uniformly transparent in the correct version, do not invent anatomy in the empty patch, do not change hair color or scarf color, not a game screenshot, not a camera push-in over a still image.

## 生成後檢查清單

- 角色全程白髮、紅圍巾、藍色劍光，造型不漂移。
- 正確版只有前層半透明、後層鮮明；錯誤版整張洗淡＋紅叉且短暫。
- 接點光點在肩、肘、握劍處；空缺不被補上。
- 旁白逐字核對教學詞；時長 15 秒、直式 720×1280；抽幀確認是真動畫（姿勢真的變），不是推鏡。
