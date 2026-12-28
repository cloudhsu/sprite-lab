# 2D 精靈圖研究｜單張原圖拆件動畫實驗

文件ID：MESH-ENTRY-001｜v0.2｜2026-12-28｜研究狀態：RESEARCH_ACTIVE｜R002八方向揮砍已做完，作者尚未驗收。

本Lab研究一種不再產圖的做法：每個方向只拿**一張現成的完整角色圖**，用程式剪成手臂、劍、頭、身體、腿，補上被遮住的部分，再讓零件繞關節轉動，做出整段動作。目標是接縫處沒有補丁、色差和破口。

[方法](METHOD.md) · [計畫](EXPERIMENT_PLAN.md) · [統一研究網頁](viewer/index.html) · [M系列影片日誌](devlogs/index.html) · [R002結果](research/experiments/R002/RESULTS.md) · [R001東南向試做](research/experiments/R001/RESULTS.md)

![R002：每個方向上排是Layer R051，下排是本Lab；由左至右F01到F08，由上至下SE、E、NE、N、NW、W、SW、S](research/experiments/R002/comparison.png)

## 目前結果（AI看圖判讀，作者尚未驗收）

| 方向 | 判讀 | 原因 |
| --- | --- | --- |
| SE 東南、E 東、NE 東北 | 可用 | 持劍手整隻露在外面，接縫看不出來；弓步比Layer淺 |
| N 北、NW 西北 | 可用但有瑕疵 | 主斬時手臂被身體或頭擋住 |
| SW 西南 | 可用但有瑕疵 | 上臂原本被身體擋住，補畫的地方比較平 |
| S 南 | 可用但有瑕疵 | 做不出劍朝鏡頭砍，改成斜斬 |
| W 西 | 單張圖做不到 | 原圖沒畫右手、前臂和劍柄；展示的是借西南向手臂和劍的版本 |

圖片模型呼叫0次。來源是Pose Lab的待機圖，比較對象是Layer Lab的R051；兩者都只引用，沒有搬動或修改。

本機看圖：在 `sprite-mesh-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8771/viewer/>。

## 第二輪：三張圖（進行中）

使用者2026-12-28要八方向都試多張整張圖。[R003](research/experiments/R003/RESULTS.md) 先從Pose Lab現成的圖挑出每個方向的準備、主斬、收招：24張裡17張可用、7張有瑕疵，沒有產新圖。接著在R004把每張各自剪開、在劍最快的瞬間換圖。

![八方向關鍵動作總表](research/experiments/R003/overview.png)

## 日誌

M系列用影片當日誌，不寫長文（使用者2026-12-28指示）。M001：[影片日誌720p](devlogs/M001_一張現成的圖剪開就能揮砍嗎/影片日誌_720p.mp4)、[直式Reels 720p](devlogs/M001_一張現成的圖剪開就能揮砍嗎/直式Reels_720p.mp4)和六張圖。M002：[影片日誌720p](devlogs/M002_八個方向的關鍵動作現成圖夠不夠用/影片日誌_720p.mp4)。都在 [devlogs](devlogs/index.html)。[發布紀錄](devlogs/發布紀錄.md)：三個平台都未發布，作者尚未驗收。

影片放在Git LFS，設定只在本Lab。沒裝git-lfs時只會看到一個小文字檔；裝好後執行 `git lfs pull`。資料夾裡如果沒有影片檔，就是還沒上傳：2026-12-28第一次上傳時，製作環境的網路連不到GitHub存放大檔案的主機；同日使用者放行後，M001兩支影片已補上，雜湊記在[post.json](research/publications/MESH-SERIES/posts/M001/post.json)。
