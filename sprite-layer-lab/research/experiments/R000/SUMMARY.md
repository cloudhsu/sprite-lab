# R000 分層方法設計與紀錄建立

文件 ID：ROUND-R000｜版本：1｜狀態：DESIGN_RECORDED｜日期：2026-11-18（Asia/Taipei）
維護：主代理｜審查：Astra｜方法接受：使用者，PENDING｜分類：本機專案證據

本輪交付方法提案與記錄管理規則。**產圖呼叫 0 次，完成動畫格 0 張。** 過去的左右手與劍長錯修為使用者回報，本輪沒有歷史圖片，也沒有重現或量測。

已保存選取需求與相關原話：[inputs.json](inputs.json)。主代理 0.1 初稿：[intermediate/METHOD-root-initial.md](intermediate/METHOD-root-initial.md)。Astra 實際任務與追加範圍：[ASTRA_DISPATCH.txt](ASTRA_DISPATCH.txt)；審查原文：[ASTRA_REVIEW.txt](ASTRA_REVIEW.txt)。整合後方法快照、管理規則、試產計畫與提示詞範本見 snapshots。

本輪方法演化為：先提出完整部件與可見性分開，再依 Astra 審查把允畫區、部件 alpha、可見遮罩分開；生成、定位與確定性合成各自留證據。六／八格建議差異仍保留，沒有為了形成一致結論而選掉其中一案。

提示詞範本含尚未填入的風格、姿勢與畫布欄位，尚未送給 Luna。Luna 的可用 session、確切 orchestration model 與圖像生成能力尚未檢查。未使用其他圖像工具代替它產圖。

原稿與快照保留當時原始 bytes。快照中的相對連結以原本專案根目錄為解析基底；不要修改歷史快照來修連結。原始基底與各檔 hash 見 [provenance.json](provenance.json)。

本輪檢查只覆蓋 JSON／JSONL 可讀性、當前文件的相對連結與版本、快照等同性、來源與產物雜湊；實際結果見 [verification.json](verification.json)。畫像、遮罩、alpha、左右手、合成動畫及技能效益檢查均 NOT_RUN。

下一輪先確認角色風格、鏡頭與三個困難姿勢，再凍結生成契約與判準。沒有後續生成授權與必要輸入前，不展開正式出圖。

本輪不是已驗證技能收益紀錄，也尚未輸出候選、傳送到 Inbox、修改技能或交付遠端封存。
