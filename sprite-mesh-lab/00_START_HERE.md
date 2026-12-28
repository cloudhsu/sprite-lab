# 2D 精靈圖研究｜單張原圖拆件動畫實驗

文件ID：MESH-ENTRY-001｜v0.5｜2026-12-28｜研究狀態：RESEARCH_ACTIVE｜R007肩甲和前臂的前後順序已做完，作者尚未驗收。

本Lab研究一種不再產圖的做法：每個方向只拿**一張現成的完整角色圖**，用程式剪成手臂、劍、頭、身體、腿，補上被遮住的部分，再讓零件繞關節轉動，做出整段動作。目標是接縫處沒有補丁、色差和破口。

[方法](METHOD.md) · [計畫](EXPERIMENT_PLAN.md) · [統一研究網頁](viewer/index.html) · [M系列影片日誌](devlogs/index.html) · [R002結果](research/experiments/R002/RESULTS.md) · [R001東南向試做](research/experiments/R001/RESULTS.md)

![R002：每個方向上排是Layer R051，下排是本Lab；由左至右F01到F08，由上至下SE、E、NE、N、NW、W、SW、S](research/experiments/R002/comparison.png)

## 第一個實驗：一張圖（AI看圖判讀，作者尚未驗收）

| 方向 | 判讀 | 原因 |
| --- | --- | --- |
| SE 東南、E 東、NE 東北 | 可用 | 持劍手整隻露在外面，接縫看不出來；弓步比Layer淺 |
| N 北、NW 西北 | 可用但有瑕疵 | 主斬時手臂被身體或頭擋住 |
| SW 西南 | 可用但有瑕疵 | 上臂原本被身體擋住，補畫的地方比較平 |
| S 南 | 可用但有瑕疵 | 做不出劍朝鏡頭砍，改成斜斬 |
| W 西 | 單張圖做不到 | 原圖沒畫右手、前臂和劍柄；展示的是借西南向手臂和劍的版本 |

圖片模型呼叫0次。來源是Pose Lab的待機圖，比較對象是Layer Lab的R051；兩者都只引用，沒有搬動或修改。

本機看圖：在 `sprite-mesh-lab` 內執行 `python serve_viewer.py`，開啟 <http://127.0.0.1:8771/viewer/>。

## 第二個實驗：多張關鍵圖

使用者2026-12-28要八方向都試多張整張圖。[R003](research/experiments/R003/RESULTS.md) 先從Pose Lab現成的圖挑出每個方向的準備、主斬、收招：24張裡17張可用、7張有瑕疵，沒有產新圖。

![八方向關鍵動作總表](research/experiments/R003/overview.png)

## 第三個實驗：換圖會不會跳

[R004](research/experiments/R004/RESULTS.md) 把三張各自剪開，中間格靠零件轉動補，在劍最快的瞬間換圖。第一次剪開24次換圖有16次會跳；頭對齊後剩1次。手在南、東、東南、北還會移一段，東北的前腳會換位。只看同樣8格，剪開沒有比Pose原本的8格好，多出來的是每秒30格的中間格。1個方向可用、7個有瑕疵；西向不必再借別的方向的手。

![每個方向四排：Layer R051、R002、Pose原本8格、R004](research/experiments/R004/comparison.png)

## 第四個實驗：肩甲怎麼貼著身體轉

[R005](research/experiments/R005/RESULTS.md) 動作和圖都不變，只改肩甲的規則。先量畫好的肩甲，再讓同一塊肩甲蓋在手臂根部、照量到的角度轉、照量到的比例變窄：21種手臂角度裡，貼得上的從6格變15格。肩甲2個方向可用、3個有瑕疵、3個看不到這片。換圖那一瞬間方向還是會跳。

![東，奇數排是R004，偶數排是R005](research/experiments/R005/comparison/E.png)

## 第五個實驗：原本8格都留著，中間補得順嗎

[R006](research/experiments/R006/RESULTS.md) Pose Lab原本的8格全部當關鍵圖，一刀23格裡11格是原圖、12格由程式補。56個空檔補了54個，2個補出來比停著差就停著。劍一步最多轉的角度八方向平均從169度降到88度，畫好的手、肩甲、頭都留著。補的格子2個方向可用、6個有瑕疵。

![八個方向的23格，綠線是原圖，灰線是補的，紅線是停著](research/experiments/R006/overview.png)

## 第六個實驗：手臂抬起來，誰蓋住誰

[R007](research/experiments/R007/RESULTS.md) 三張圖的版本把肩甲疊在最上面，前臂抬起來時被切掉一塊。照原圖改成前臂、手和劍蓋住肩甲，東南和東疊錯的4格沒有了，東北、北、南本來就對。露出多少肩甲沒有更接近原圖。

![東：上排原圖，中排原本，下排新的](research/experiments/R007/comparison/E.png)

接下來做什麼見[計畫](EXPERIMENT_PLAN.md)：M007要產圖，需要才做。

## 日誌

M系列用影片當日誌，不寫長文（使用者2026-12-28指示）。M001：[影片日誌720p](devlogs/M001_一張現成的圖剪開就能揮砍嗎/影片日誌_720p.mp4)、[直式Reels 720p](devlogs/M001_一張現成的圖剪開就能揮砍嗎/直式Reels_720p.mp4)和六張圖。M002：[影片日誌720p](devlogs/M002_八個方向的關鍵動作現成圖夠不夠用/影片日誌_720p.mp4)、[動作成果](devlogs/M002_八個方向的關鍵動作現成圖夠不夠用/動作成果_720p.mp4)。M003：[影片日誌720p](devlogs/M003_換圖的那一格會不會跳/影片日誌_720p.mp4)、[動作成果](devlogs/M003_換圖的那一格會不會跳/動作成果_720p.mp4)。M004：[影片日誌720p](devlogs/M004_肩甲怎麼貼著身體轉/影片日誌_720p.mp4)、[動作成果](devlogs/M004_肩甲怎麼貼著身體轉/動作成果_720p.mp4)。M005：[影片日誌720p](devlogs/M005_原本8格都留著中間補得順嗎/影片日誌_720p.mp4)、[動作成果](devlogs/M005_原本8格都留著中間補得順嗎/動作成果_720p.mp4)。M006：[影片日誌720p](devlogs/M006_手臂抬起來誰蓋住誰/影片日誌_720p.mp4)、[動作成果](devlogs/M006_手臂抬起來誰蓋住誰/動作成果_720p.mp4)。都在 [devlogs](devlogs/index.html)。[發布紀錄](devlogs/發布紀錄.md)：三個平台都未發布，作者尚未驗收。

影片放在Git LFS，設定只在本Lab。沒裝git-lfs時只會看到一個小文字檔；裝好後執行 `git lfs pull`。資料夾裡如果沒有影片檔，就是還沒上傳：2026-12-28第一次上傳時，製作環境的網路連不到GitHub存放大檔案的主機；同日使用者放行後，M001兩支影片已補上，雜湊記在[post.json](research/publications/MESH-SERIES/posts/M001/post.json)。
