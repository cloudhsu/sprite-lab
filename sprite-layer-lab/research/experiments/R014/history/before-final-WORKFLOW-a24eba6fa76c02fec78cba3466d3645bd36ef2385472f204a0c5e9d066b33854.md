# R014逐步工作流程

文件ID：DOC-R014-WORKFLOW｜版本：1｜狀態：IN_PROGRESS｜日期：2026-11-20｜維護：root｜美術接受：使用者

```mermaid
flowchart LR
  a["1｜凍結NW八相位與來源"]
  b["2｜沿用掌指與鞋楦建guide"]
  c["3｜Astra查相位遮擋"]
  d["4｜Luna產BODY與完整右臂劍"]
  e["5｜固定格切層與座標登錄"]
  f["6｜逐格純2D合成與查缺陷"]
  g["7｜有界局部修正"]
  h["8｜連播定位地面首尾檢查"]
  i["9｜同網頁與凍結紀錄"]
  a --> b
  b --> c
  c --> d
  d --> e
  e --> f
  f --> g
  g --> h
  h --> i
```

S01：回讀目前方法0.16、timeline745ms、R013修鞋／R008左掌框架與產圖來源。

S02：右臂／劍與身體腿姿沿R004-V05；空左臂由中立FK平順取70/90/105/110/110/112/85/70度肘屈、肩extension20/abduction20、腕與額外roll0。R013鞋楦按踝位移植、shaft沿新脛軸且加寬接腿；僅導引不是美術或人體真值。F05正式圖保持原樣。

待實際執行逐步追加，未生成不得寫成功。原圖尺寸不預先假設；圖集若無法按3×2等分正方格即停止切圖診斷。


S03–S05實測：BODY與RIGHT各回圖一張，1536×1024真RGBA。BODY姿勢可分但三格左手別UNKNOWN；RIGHT獨立部件被放大1.71–2.53倍並改肘形／加肩甲，原位V001八格組合保留為FAIL，不逐骨縮放。灰霧疑慮經真alpha深淺底排除大片可見雲，保留alpha微值。S06：按Astra實圖建議，改做一次整身上下文FULL六格；完整隱藏2D部件仍另列缺件，不以可見拆層冒充原完整層契約通過。

[初輪複核](reviews/ASTRA-initial-atlas-and-context.md) · [失敗八格](previews/R014-V001/NW-contact-light.png) · [介入契約](contracts/context-intervention-v1.json)。
