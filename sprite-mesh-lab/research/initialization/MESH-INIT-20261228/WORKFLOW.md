# MESH-INIT-20261228｜建立Mesh Lab

日期：2026-12-28。依使用者指示「直接開一個新的lab，直接用現成的8方向圖來試試」建立，目的是檢驗單張完整圖剪件能不能避開Layer Lab的接縫問題。

- 新增 `sprite-mesh-lab/`、registry一列、治理文件與首頁及結構圖中屬於本Lab的說明。修改前的四份檔案位元組在 [before](before/)，來源commit與hash見 [before.json](before.json)。
- 沒有修改其他Lab的檔案；Pose與Layer的圖只引用。
- 圖片模型呼叫0次；generation-hold未動。
- 日誌零篇，沒有發文稿。
- 建立前在同一commit執行 `python tools/validate_labs.py` 已是FAIL，全部是layer日誌的投影過期（index、manifest、SHA256SUMS及L029～L033、L035、L036）。不屬於本Lab，沒有順手修改。
