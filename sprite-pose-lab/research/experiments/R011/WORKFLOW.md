# R011：逐相位寫清近側空手與遠側遮擋

文件ID：POSE-R011-WORKFLOW｜版本1.0｜2026-12-02｜狀態 可見修正候選，作者尚未驗收｜維護root｜覆核原Astra。

```mermaid
flowchart LR
 a["1｜R010近側仍接柄，保留歷史"]
 b["2｜只改W解釋與F01/07/08文字"]
 c["3｜原Astra精確13檔預審"]
 d["4｜原Luna單次builtin，root guard/custody"]
 e["5｜原生F01與原生F08分開追近袖"]
 f["6｜遠握未知、透明邊與21px足底另記"]
 a --> b
 b --> c
 c --> d
 d --> e
 e --> f
```

S01：R010頭部參照未修好，回到R010A完整B身份與同Wguide，兩ref hash不變。單次修復候選，不另造新A/B，歷史R010A只作前版。

S02：prompt只改W視角解釋及F01/07/08相位文字，明示近側銀甲/袖為LEFT空手，far RIGHT握柄按body遮擋、F7保留回收位置；完整武器在格內是extent約束，不要求露全劍。完整3D幾何不變，隱藏2D長度不可觀測。

S03：原Astra逐檔核13candidate／17preflight檔、wrapper一次builtin、8guard unittest，核可1call0retry。root裝單job pose allowance保留active；原Luna同UUID builtin回圖。

S04：原collector只認JSON，實際worker用合法JS未引號key而在copy前拒絕。原bound helper不改，另A02只為3個已知key加JSON引號，再安全解碼逐字段核整packet，不執行worker code；精確artifact全path從matching call_id output_hint解析、source SHA=raw SHA。這是收圖軟體恢復，沒有新增產圖。error與實際script/metadata均保留，hold99aae復原。

S05：固定418²九窗，八原生候選與第9格保留，八曝光F08copyF01、745ms once。原Astra分別查原生F01/nativeF08並三底確認近手空、低刃分離：舊近手接柄錯誤消失，遠握UNKNOWN。未把播放copy當第二觀測，未把AI當作者接受。

S06：32mode八fringe、無edgeclip；F04低alpha兩點、第9格14點不清。F03/F04最低實色400→379的21px是影像代理，不是踝骨或承重，連播與共用定位另檢，不逐格置中掩蓋。R012備案停止，舊layer W圖僅唯讀評估，未納任何新packet。

S07：同一viewer新增ATLAS-W-P011對照歷史ATLAS-W-A010，原八向不換；原生／播放F08分看。P006整合R010兩call與R011一call共3圖集24相關候選，文圖/來源/審查沿現行系列管理。
