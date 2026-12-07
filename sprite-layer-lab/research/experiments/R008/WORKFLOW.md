# R008：從新版prompt做到一張真實F05試產

**目前已完成2次真實回圖與V001/V002合成。最新版是R008-V002；左手有像素支持，仍保留未解缺陷，不列正式候選。**

[統計](STATISTICS.md) · [逐步評估](ASSESSMENT.md) · [實際新圖](http://127.0.0.1:8765/viewer/#version=R008-V002&direction=NW&frame=0&inspection=final)

文件ID：DOC-R008-WORKFLOW｜版本：1｜日期：2026-11-18｜狀態：執行中

```mermaid
flowchart LR
  s1["1｜補掌指與旋轉模型"]
  s2["2｜拒絕舊肩軸轉底稿"]
  s3["3｜正向關節與多視角"]
  s4["4｜Astra審一次試產"]
  s5["5｜Luna實際回圖"]
  s6["6｜雙手與整鏈複查"]
  s7["7｜保留圖層並合成"]
  s8["8｜同網頁呈現與記錄"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
  s5 --> s6
  s6 --> s7
  s7 --> s8
```

| 步驟 | 實際操作與證據 | 改善／不足 |
| --- | --- | --- |
| 1 | 左手建立掌面法向、拇指根、四指掌指根／指節、指甲；腕掌與前臂共用方向 | 補舊方塊缺失；仍是簡化人體，不是醫學模型 |
| 2 | 沿原肩肘手中心建V01，測出肩相對shortest-swing軸轉-153.9度；拒絕 | 揭露只驗腕位置不夠；該底稿未送模型 |
| 3 | V02由中立姿勢正向建立：肩extension20/abduction20、肘110、額外旋前與腕屈偏0；保存同模型多視角 | 肩相對shortest-swing軸轉-3.56度；只改空左臂，其他主斬/腿/右臂保留 |
| 4 | root與沿用Astra看實際導引與關節資料；只決定MODEL_TRIAL資格 | 不等於最終候選或人體全面認證 |
| 5 | v3.1與四個明確輸入；沿用Luna一次raw工具呼叫 | 以實際execution/response為準；未回圖不寫成功 |
| 6 | 原始圖實際掌背／拇指／指序、腕臂連續與相位；不讀層名就當左手 | UNKNOWN維持阻擋；模型可偏離導引 |
| 7 | BODY與保留RIGHT臂整層對位、遮擋、mask、recipe、最終PNG | 先前RIGHT來源的劍軸REVIEW另列，不會因左手試產清除 |
| 8 | 統一viewer新增版本，保留新raw、色塊/多視角、左手放大與審查 | 不填滿其他方向或假造完整8格動畫 |

導引建置遇Pillow MaxFilter(1)原生崩潰兩次，已記錄及修正，非產圖模型失敗。[建置失敗](checks/build-failure-record.md)。座標框架的三項標準unittest通過，仍需看實際圖與整鏈。

[實際prompt](attempts/R008-NW-F05-BODY-A01/prompt.txt) · [輸入及hash](attempts/R008-NW-F05-BODY-A01/inputs.json) · [試產契約](contracts/trial-v1.json) · [關節資料](guide-variants/V02/model/F05-left-hand-rig.json)
