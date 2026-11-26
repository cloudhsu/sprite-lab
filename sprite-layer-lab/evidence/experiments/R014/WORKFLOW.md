# R014逐步工作流程

文件ID：DOC-R014-WORKFLOW｜版本：2｜狀態：八格試作已組合／整段REVIEW｜日期：2026-11-20｜維護：root｜美術接受：使用者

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


## S07至S18：實際執行與成果

| 步驟 | 實際工作與輸出 | 改善／不足 |
| --- | --- | --- |
| S07 | 帶純洋紅BODY上下文、完整RIGHT在其前，實際回圖一次 | 肢體比例／舉肘改善，肩甲不混層；與BODY有清楚責任邊界 |
| S08 | 既有shared key_magenta(90,160)，保留raw/去色mask/每格來源；282殘紫點中240以同材質鄰近RGB回貼 | 原alpha不變，42點保留；不是用放寬閾值剃掉刀刃 |
| S09 | 高解析RIGHT近景無圖失敗；LEFT近景真回圖；原96crop→512detail→原位96逆映射 | 只採新舊skin輪廓union+2px；F06新LEFT不用；RIGHT證據缺口不隱藏 |
| S10 | 新BODY同scale .8631857661890189，依後鞋heel/sole圖像代理平移；RIGHT以實際袖根／遠肩甲代理整層平移 | 代理與真肩／真踝分開；原布局FAIL、前後差異與不確定度保留 |
| S11 | F06用F05 BODY+LEFT+靴+後脛修補來源保持95ms，新RIGHT隨揮 | 不再讓前腳滑走；原細小lean變化省略，作明確采樣修訂 |
| S12 | 本格Z分類擴到實際RIGHT輪廓，前後拆片；final重新建立透明畫布，只讀AI正式層 | 完整源、alpha可見mask、登錄座標與重播報告皆留；guide不是最終RGB |
| S13 | 依實際BODY肩緣遮掉F06錯露袖帽，F01游離點局部清除 | V005/6/7逐次留存，區外0；F01微台階、部件殘紫、握手近護臂保留REVIEW |
| S14 | 8個1254 PNG、4×2原尺寸圖集、512 review strip、GIF及精準APNG | F05原圖不變、F08=F01，7份unique PNG；APNG745ms，GIF有10ms量化 |
| S15 | 全8格跑原有edge/stray/matte/fringe/region-fill/sequence/anchor/grid/flat-cut/ground工具 | 非全過；fringe、anchor代理flag保留與相位解釋；後右鞋代理對參考差0不當骨架合格 |
| S16 | 真瀏覽器逐格、44檢視影像、43來源連結、8hash、F06新guide、手機版、真2循環 | 修排程後750.3/747.5ms；APNG精確745，非遊戲引擎效能保證 |
| S17 | 整合MD→同一HTML、逐步journal及immutable evidence snapshots | 部分stage摘要是整合時追加，實際call時間仍看execution，不回填假時間 |
| S18 | 本機校驗清單／checkpoint封存、演化事件；不修改Skill或匯出 | 保存不等於使用者接受；下一方向／其他動作仍未生成 |

### 本輪的最短回放路徑

[V007序列與來源](composites/R014-V007/sequence.json) · [八格淺底](previews/R014-V007/NW-contact-light.png) · [深底](previews/R014-V007/NW-contact-dark.png) · [精準APNG](previews/R014-V007/NW-cycle.apng) · [原尺寸圖集](composites/R014-V007/NW-spritesheet-4x2.png) · [統計](STATISTICS.md) · [步驟改善與不足](ASSESSMENT.md) · [最終Astra判讀](reviews/ASTRA-final-NW-eight.md) · [工具問題](checks/execution-incidents.md)。

未採用的FULL路徑V002、獨立層FAIL V001、未修手基準V003和後續V004/5/6均可在同一viewer選。所有attempt prompt/inputs/request/events/stderr/response/execution/raw、formal layers、mask、轉換與來源點都有保存。高解析RIGHT無圖不造raw占位。底層影像模型未公開。


最後補充：F06 dropdown保留「原始F06」色塊／線稿對照，採用的BODY hold見同格可旋轉3D及[採用色塊](guides/variants/F06-body-hold.png)。[飽和青藍底全8格](previews/R014-V007/NW-contact-saturated-teal.png)供edge-fringe複核；[128畫布縮圖](previews/R014-V007/NW-thumbnail-canvas128.png)是小尺寸預覽，實際遊戲尺寸仍未提供，不據此宣稱runtime legibility合格。
