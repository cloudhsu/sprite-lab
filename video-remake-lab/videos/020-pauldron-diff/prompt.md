# 020 生成提示詞

## 產圖模型關鍵幀（已生成：keyframe.webp，720×1280）

```
Vertical 9:16 Japanese cel anime teaching keyframe, no text, no letters, no numbers, no UI. A white-haired swordsman game sprite character with a red scarf and blue glowing sword, standing full-body on a checkerboard transparent-background canvas like image-editing software. One shoulder pauldron is highlighted inside a glowing cyan rectangular mask frame, the pauldron slightly lifted off the shoulder as if being replaced, small sparkles at the shoulder joint. Beside him, a dark black silhouette copy of the same character where ONLY the shoulder pauldron area glows bright cyan and everything else is pure black, visualizing a pixel-diff comparison. Clean bold outlines, flat cel shading, educational diagram feeling, character centered, lots of clear space, no small details or lettering anywhere.
```

結果查核：左為彩色劍士、青色遮罩框框住肩甲；右為純黑剪影、只有肩甲亮青色，diff 隱喻讀得出來；無文字。可用作封面與影片起始幀參考。

## 影片模型（15 秒直式真動畫，中文旁白）— 待生成

本 session 工具目錄無影片生成工具（media 僅產圖／icon），依 ~/docs/media.md 不繞道其他路徑生成。以下提示詞備妥，上層有影片工具時直接用 keyframe.webp 當起始幀參考生成，成品存回本資料夾 `020-pauldron-diff-15s.mp4`。

```
Vertical 9:16, 15 seconds, Japanese cel anime teaching animation, checkerboard transparent-background canvas, no text, no letters, no numbers, no UI. A white-haired swordsman sprite with red scarf and blue glowing sword stands full-body. 0-3s: one shoulder pauldron sits crooked with a sharp cloth corner at the joint; a quick flash of a wrong version where removing the pauldron tears a hole in his back, red X mark, then it vanishes. 3-7s: a glowing cyan rectangular mask frame snaps around just the shoulder area, everything outside the frame dims and freezes; inside the frame the old pauldron is erased, cloth is restored, and a new pauldron slides in from above and clicks onto the shoulder with a small sparkle. 7-11s: the before and after versions of the character slide together and overlap into one, then the whole figure turns into a pure black silhouette where ONLY the shoulder pauldron glows bright cyan and everything else stays black, visualizing a pixel diff proving nothing outside changed; slow push-in on the glowing pauldron. 11-15s: color returns, the swordsman does a short in-place stepping animation cycle with the pauldron moving naturally, then freezes in a confident pose, the cyan mask frame and black diff silhouette briefly glowing beside him. Mandarin Chinese voiceover narration, clear teaching tone, saying exactly: 「只修一塊肩甲，怎麼證明其他地方沒被改掉？遮罩先框住修補區，清舊甲、扣新甲；再把修前修後疊起來比對，區外一片黑、只有肩甲亮起。區外沒變只證明守住範圍，甲片畫對沒，還得看連播。你們會查區外像素嗎？」
```

生成後查核清單：遮罩先於修補出現；diff 段全黑只有肩甲亮；錯誤版閃現不超過 1 秒；無亂碼文字；旁白與教學詞一致；時長約 15 秒、直式。
