# R010：完整人物／頭部身份參照與 W 持劍側

文件 ID：POSE-R010-WORKFLOW｜版本 1.0｜日期 2026-12-02｜狀態 完成診斷／未採納頭部參照方法｜維護 root｜美術接受 使用者｜分類 內部研究。

```mermaid
flowchart LR
 a["1｜保留R009未解F01/nativeF08"]
 b["2｜同畫布頭部遮罩與原RGBA核對"]
 c["3｜參照三底／程式旗標先檢查"]
 d["4｜原Astra核實圖、mask及相同prompt"]
 e["5｜原Luna兩個獨立單次builtin回圖"]
 f["6｜近袖歸屬、遮擋、格界與服裝分判"]
 g["7｜同一viewer、重播與研究紀錄"]
 a --> b
 b --> c
 c --> d
 d --> e
 e --> f
 f --> g
```

S01：作者追問「F1/F8換手處理好了?」。R009兩組仍未解，明確答未修好，接續有界對照；不將作者OK當新圖美術接受。原R009及其P005凍結／稿件保留。

S02：原Astra指出完整B身份圖的持劍臂與胸甲不能可靠分離，採明列fallback：完整人物vs頭部身份參照。A原B位元組；B在1254²同座標只保留髮、臉與下顎原RGBA，其他透明黑。手工宣告mask只構造生成參照，不修改原B或最終sprite，也不是AI重畫頭。多邊形和8998個非零保留像素見reference-delta；舊肩甲／袖角不帶入。頭仍是SE面向，這個線索兩組共有。

S03：先對新參照跑4項native checker，3項無旗標、edge-fringe保留；原生淺深青底與局部細節交原Astra覆核，先於新參照使用。不能將原B的作者接受直接轉到此新參照或回圖。

S04：A/B同用R009 B可見線W圖集，同一prompt只把第一張的角色如實改為可見身份特徵，衣靴規格由共同文字說明。兩份prompt相同；相對R009的共同文字有變，R009只是歷史，不拿它充A。37個candidate來源與8項guard測試見契約／preflight；每組1call、0retry，正式allowance尚待原Astra精確核可。

評估先追F01／原生F08近肩→袖→護腕→手。近手接柄即FAIL；近手空、遠握被遮，只記近側錯接消失與遠握UNKNOWN，不宣稱完整右手握持已過。F02/F07、F03/F05控制、F04刀角與F05跨F04另判，也記服裝／頭身比例／W臉向的代價。播放F08copyF01不是第二張修正。

後續每個實際call、原圖、固定格抽取與原Astra判讀完成後追加結果；目前不宣稱F1/F8已修好。原Luna相同UUID、builtin工具與root guard/claim/custody分工沿R009，shared hold不釋放舊layer工作。


## 實際執行更新

原Astra精確核可37candidate／41preflight來源，原Luna2次內建回圖、1254² RGBA，兩組packet從原會話實際exec核對。每job另從匹配call_id工具output_hint核完整正規化source path與source/raw SHA；不是只核檔名。原hold99aae復原。

原Astra確認兩組F01/nativeF08仍錯接，B另有服裝／武器設計代價，見outcome.json與reviews/astra-results.md。64個sprite-mode檢查16旗標、15格帶flag；另4次頭參照檢查單列。F04孤立alpha1殘點與連續刀尖越界分開，不用ROI任何非零點就指稱刃跨格。三底接著獨立覆核，原圖與所有失敗保留。R011另立一call候選，不重用本輪額度。
