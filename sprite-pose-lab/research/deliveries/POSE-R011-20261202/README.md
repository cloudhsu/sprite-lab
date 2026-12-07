# POSE R010／R011階段交付

2026-12-02｜root整合｜原Astra覆核｜新圖與整段動畫：作者尚未驗收。

R010完整身份／同座標頭部兩組各一call仍有F01、原生F08近手接柄；B另有設計偏移，未採納。R011回完整身份與同Wguide，一call只改可見關係及三個相位文字；原Astra支持本候選原生F01／F08舊近手接柄錯誤消失，遠側實際握持被遮，UNKNOWN。沒有把播放F08 copy F01當第二份原生成功，也不從一張候選推一般成功率。

1. 固定契約、來源hash、預算及原Astra精確預審；重用原Luna session，root單job guard及精確artifact收圖。三call、零重試，hold復原。
2. 固定418原生九窗抽取；保留八候選、第九格與所有淡alpha，不縮劍、不鏡像、不逐格縮放或置中；播放八曝光與原生F08分開。
3. 原Astra按肩袖追接、各相位及三底覆核。R011透明邊旗標仍保留，F03→F04足底影像代理21px上移，未聲稱播放美術或承重已過。
4. 同一viewer提供ATLAS-W-A010、ATLAS-W-B010、ATLAS-W-P011，原八向V001/V002保持。瀏覽器24格、三次745ms once、原生F01/F08新舊、搜尋／36圖／24段複製及窄版均核對。
5. P006一TXT六PNG同層，26來源hash；未發布。僅卡3頁尾修正，前五篇作者文圖與既有發布紀錄保留。
6. R010 C001 309檔／R011 C001 160檔凍結；釘選exporter在新runtime重現78 PNG逐位元一致。凍結後收據只追加在本delivery。

重現命令（輸出必須不存在，請換用新名稱）：

```powershell
python -X utf8 sprite-pose-lab/evidence/experiments/R010/replay.py --output sprite-pose-lab/runtime/REPLAY-R010-NEW
python -X utf8 sprite-pose-lab/evidence/experiments/R011/replay.py --output sprite-pose-lab/runtime/REPLAY-R011-NEW
```

驗證邊界及逐項數據見integrity-verification.json；呼叫、候選、程式旗標、AI覆核及作者接受各自統計。Backing image model未公開，UNKNOWN；requested Luna不代稱底層模型。R011收圖parser有一次非產圖錯誤，以追加A02恢復，無額外image call，失敗記錄保留。

下一步先由作者檢視這個W修復候選，再判全段座標與透明邊的改善。R012備案停止，舊layer圖僅唯讀評估，沒有成為新packet或新增layer產圖。commit／push後的實際遠端ref與blob核對收據另存Codex本機tmp，避免自我指涉提交。
