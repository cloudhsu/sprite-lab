# 單張原圖拆件的動作做法

文件ID：MESH-METHOD-001｜v0.3｜2026-12-28｜狀態：WORKING｜維護：root｜美術接受：使用者，尚未驗收。

## 1. 為什麼接縫會好

Layer Lab的身體、手臂、肩甲是分開產的圖，各有自己的顏色、線條粗細和光影，再疊在一起，所以肩口和手肘常看到補丁。本Lab的零件全部從**同一張完整圖**剪下來，顏色和線條本來就接得上；要處理的只剩「被別的零件擋住、原圖沒畫的地方」和「轉動後露出來的地方」。

## 2. 步驟

1. **選圖**：每個方向一張待機圖，核對SHA-256。圖上看不到的手或劍，先寫明，不能假裝有。
2. **放大四倍**：`tools/imgops.py` 的 `enlarge4`。放大後把線條沿自己的方向收緊，並去掉人物外圍很淡的霧邊。只做放大，不重畫。
3. **剪零件**：每個零件一條手動設定的輪廓（`rigs/<方向>.json`）。輪廓壓在黑線上時整條線一起帶走，避免線被切成兩半。
4. **補被遮住的地方**：從旁邊同一塊布或金屬的顏色延伸過去；關節下面加一個圓端；缺的外輪廓補線。補了哪裡，另存一張遮罩 `<零件>.filled.png`。
5. **轉動**：
   - 上臂、前臂、拳頭加劍是硬零件，繞肩、肘、腕轉，長度不變。拳頭和劍是同一塊，跟原圖握法一樣。
   - 腿、身體、頭髮、另一隻手鋪一層網格，跟著骨架柔性彎曲；腿用兩段骨頭算膝蓋位置，靴子不拉長。
   - 肩甲只跟著手臂轉一部分，手臂繞完一圈後回到原位。
6. **前後順序**：每個方向一個固定順序；北向在舉劍到收劍這段把持劍手換到身體後面。
7. **定位**：每個方向只用一個比例、一個落點，頭頂到鞋底和Layer同方向F01一樣高，腳的位置對齊Layer。逐格不縮放、不置中。
8. **輸出**：`frames/<方向>/F01～F08.png`（1254×1254透明底，停留時間與Layer相同，總長745ms）；`previews/<方向>.png` 是每秒30格的動態PNG，627×627。

重做一輪（只需要Python、numpy、Pillow）：

```
python tools/cut.py research/experiments/R002/rigs/SE.json research/experiments/R002/layers/SE
python tools/render.py research/experiments/R002 research/experiments/R002 SE
python tools/check.py research/experiments/R002 research/experiments/R002/measurements.json
python tools/sheet.py research/experiments/R002
```

`python tools/replay.py research/experiments/R002` 會在暫存資料夾重剪重畫，再和已存的圖比對，不寫入研究資料。並排影片用 `tools/build_video.py`，另需ffmpeg和中文字型。

## 3. 和Layer R002的FP01／FP02有什麼不同

FP01／FP02也旋轉固定零件，當時留下硬切口和手肘凹口。差別有三個：

- 那次的手臂和劍來自一張只有手臂的產圖，疊在另一張不動的身體上；本Lab的手臂和身體來自同一張完整人物。
- 那次的切口沒有重疊；本Lab在關節兩側重疊並補圓端，轉動時不會露空。
- 那次身體不動；本Lab的骨盆、身體、頭、腿和衣服一起動。

## 4. 做不到的事

- **手臂朝鏡頭或背向鏡頭**：平面轉動不會變短，所以南向不能朝鏡頭砍。硬縮短手臂或劍違反本專案規則，不做。
- **原圖沒畫的東西**：西向沒有右手和劍柄，單張圖做不到。
- **換角度**：腿和身體只能在畫面平面上移動，弓步比Layer淺。前踏的是畫面上露得出來的那隻腳，不保證等於Layer動作規格寫的解剖學左腳。
- **細節**：來源圖只有418×418，人物約260到340像素高，比Layer的來源小；放大後線條乾淨，但細節不會變多。
- 每個方向的動作是另外設計的螢幕動作，不宣稱等於同一個3D姿勢。

需要更大的動作時，正當的做法是補一張同方向、另一個姿勢的完整圖，在動作快的那一瞬間換過去。產圖仍受原generation-hold約束。

## 4a. 三張圖接起來（R004）

1. 每張圖各自剪開，零件只在自己那張裡動；任何一刻只畫一張，換圖直接換，不疊化。程式是 `tools/figure.py`（一張圖一個人偶）和 `tools/multi.py`（三張接成一刀）。
2. 同一方向三張一個比例；每張一個固定平移，讓踩地的那隻腳對齊。不逐張縮放。
3. 骨盆、背、腳、劍的角度各有一條貫穿整刀的曲線，三張共用；`motion-set.json` 是手擺的設定。
4. `tools/join.py` 讓換圖前後兩張各讓一半：先用背和骨盆的角度把頭對到同一點，再用手臂兩節的角度讓手靠近；手臂不准離手擺的角度太遠，也不能擋住臉。結果寫進 `motion.json`。
5. 對不齊的距離照實量出來：同一時刻前後兩張各畫一次（`research/experiments/R004/measure.py`）。
6. 兩腳交疊的圖，後腿另剪一塊，不然網格會把兩條腿互相扯壞。

7. 肩甲（R005）：蓋在手臂根部，照Pose畫好的肩甲量出來的角度轉、照量到的比例變窄，不是固定跟35%。規則在 `tools/plate.py`，量到的數字在 `research/experiments/R005/drawn.json`。圖裡沒有整片肩甲的就不改。

重做：`python tools/join.py research/experiments/R004`、`python tools/multi.py research/experiments/R004 research/experiments/R004`、`python tools/four.py research/experiments/R004`。

## 5. 日誌的做法

M系列的日誌是一支影片（使用者2026-12-28指示）。M002起另有一支動作成果短片，八個方向先原速再慢四倍，由 `tools/clip.py` 產生。M001的程式在 `research/publications/MESH-SERIES/posts/M001/`：`build_pictures.py` 六張圖、`build_diary.py` 影片日誌、`make_reels.py` 直式Reels。共用的畫圖工具是 `tools/story_art.py`，樂器和揮劍聲是 `tools/synth.py`，全部由程式合成，沒有取樣。畫面只用本Lab和Layer R051已存的格，以及R002的零件。

## 6. 檢查與接受

`tools/check.py` 量零件長度、靜止時疊回原圖的差異、人物內部的透空點、紫色邊、袖子與身體的布料色差。數字只說明量到什麼，不代表美術好壞；AI看圖判讀另寫在 `verdicts.json`。使用者接受是第三欄，目前全部是「作者尚未驗收」。
