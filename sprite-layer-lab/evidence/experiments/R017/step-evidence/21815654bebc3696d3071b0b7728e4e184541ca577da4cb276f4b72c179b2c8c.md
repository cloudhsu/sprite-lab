# R017：先確認警示的意義，再比較清理方法

文件ID：R017-WORKFLOW｜版本1｜2026-11-27｜狀態MEASURED_REVIEWED／封存見C001｜維護root｜覆核既有Astra｜接受使用者NOT_REVIEWED。

## 實際流程

```mermaid
flowchart LR
  s1["1｜核對方法與舊缺陷"]
  s2["2｜凍結四格與A/B/C"]
  s3["3｜定位警示與已知答案"]
  s4["4｜補正可讀對照圖"]
  s5["5｜獨立覆核與方法0.17"]
  s6["6｜日誌與檢視器交付"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
  s5 --> s6
```

| 步驟 | 實際操作與產物 | 改善／不足 |
| --- | --- | --- |
| S01 | 讀METHOD0.16、ART_BRIEF、R016、skill/API；既有Astra先看機制，既有Luna確認新cwd及image_gen；凍結contracts/trial-v1與來源hash | 先界定不改真實人物；模型底層仍未公開，hold未動 |
| S02 | probe.py重播4格並逐點定位原checker旗標，保留mask、原樣copy與多底色圖 | S刀面兩個取樣點命中，不能將近灰當真污染；actual/report保存結果 |
| S03 | 同4個人工truth測例各跑A原樣/B只RGB/C只alpha，保存輸入、truth、注入mask、12輸出及完整誤差 | B在指定均勻深藍測例改善但留16flags；C消旗卻傷正常邊與整條金屬，不能只看旗標 |
| S04 | root發現v1圖板未放大，Astra指出S刀面與W劍尖不在ROI；presentation.py另輸出v2對照和定位圖 | v1未覆寫；v2補最大4x，實際底色偏差與B適用界線另記 |
| S05 | Astra讀實圖、程式與數據；METHOD0.17採警示定位，B維持EXPERIMENTAL，研究優先次序更新 | 沒有取得改人物輪廓或跨材質修圖的證據；NE/NW既有問題保留 |
| S06 | R017-DIAG接回既有viewer，64格全沿用原圖與745ms；新增L034草稿及6卡 | 卡片初版錯工作目錄、二版舊JS快取，前版保留；三版綁rendererSHA並核實圖源後經Astra逐張複核 |
| S07 | 標準unittest、源檔hash、瀏覽器逐格／連播／診斷、日誌全圖與複製檢查，完成後封存、commit及遠端讀回 | 機械通過與方法覆核不代替使用者美術接受；最終執行結果見checks及Git |

原圖、圖層、mask與合成配方沿用hash綁定的R016來源；本輪實際copy4份RGBA，全部原始位元組不變，未重畫人物。人工測例由程式分析形狀建立，清楚標示不是遊戲美術，不使用它們冒充產圖結果。

## 分母與判讀

見[統計](STATISTICS.md)及[改善／不足](ASSESSMENT.md)。56張是上輪讀取的unique報告；本輪實圖4格，人工輸入4份×3組=12份處理輸出，AI生成0，真實修補0，使用者接受0。1008是刀身盒內命中數，只有列出的兩點作過具體合法亮面查核。

B的alpha>=250供體可含250..254，且最近距離沒有材質身分。均勻淺色／無供體控制不代表跨材質安全。只採檢查解讀，不採B為批次預設。實際淺底#eef2ef稱淺灰白；contract把它叫white的偏差保留，結果不重算成另一背景。

## 日誌演化與來源

L034所有數字從本輪records讀取；6PNG由既有HTML版型產生，沒有新增AI圖。前稿、前兩版卡片、錯誤render-report、快取原因及v3rendererSHA都在DEVLOG-20261127-R017保留。Threads按Astra建議改清楚上輪56／這輪4與16個警示像素。文章與卡片獨立覆核完畢，發布狀態仍draft。

Markdown為本流程權威，同一viewer的workflow頁為衍生閱讀版；舊HTML建置器含R005歷史寫入副作用，本次保留快照並改為read-only來源索引匯出，不回寫凍結文件。

檢視器首次UI測試發現新entry未真正append到catalog，已在不改圖／數據下拆出publish_catalog並補append與index保存；checks/viewer-publication-correction.json保留原因，後續64格UI/hash/連播已通過。23項標準unittest與204圖日誌檢查通過，見checks/final-verification.json。
