# R009：同一份B請求，兩次重產與固定BOX後製

2026-12-15｜root整合｜兩個新候選作者尚未驗收｜正面靜態，不擴方向。

本輪不是換模型、重畫或修補：固定原R004 B prompt字串、身份參照位元、原Luna會話及built-in imagegen路徑，觀察獨立兩次請求的原圖與BOX輸出。seed、供應商回傳模型和底層影像模型版本UNKNOWN，不能說鎖定同一模型或可重現逐像素生成。

| 項目 | 原B基準 | 重產1 | 重產2 |
| --- | --- | --- | --- |
| 來源 | R004 B raw，作者接受 | PIXEL-R009-B-REPEAT-01 | PIXEL-R009-B-REPEAT-02 |
| 原圖大小 | 1254² RGBA | 1254² RGBA | 1254² RGBA |
| 產圖await耗時 | 46.004秒（歷史，非同批） | 42.370秒 | 38.265秒 |
| BOX畫布 | 128² | 128² | 128² |
| 整體前景fit | 39×100 | 41×100 | 43×100 |
| 貼圖原點xy | [44,16] | [43,16] | [42,16] |
| 可見色數 | 31 | 32 | 31 |
| 局部修圖 | 0 | 0 | 0 |
| 作者狀態 | 精確raw及BOX已接受 | 作者尚未驗收 | 作者尚未驗收 |

整體fit以alpha≥128的前景（含劍）為依據，最大104×100、底116、名義錨點[64,116]；不是量測人物身高100，也不是動作格逐格置中。不同來源採相同靜態規則，實際bbox與縮放／xy完整記在processed/*/receipt.json。模型回圖1254²不等於已驗證128²原生邏輯格，BOX會再做一次取樣與色盤映射。

## 實際流程

1. 讀回作者決定及R008偏差。R008只花1call，因實際prompt偏離不算B樣本，整批停止、原hold恢復；沒有把該原圖當重產1。
2. 建R009獨立contract與候選。Astra先指出同bytes核hash／解碼與一次input領取缺口，補齊後保留candidate v1/v2/v3及guard快照。標準Python 10項、Node stub 5項通過，包含錯job／hash／結構零工具呼叫、重複領取阻擋；測試失敗與權限問題也保留在checks。
3. Astra核可candidate-v3及兩個job，各限1次內建產圖／0重試。Root保留active hold、只加本輪hash綁定allowance，逐job排他claim。
4. Luna只看本job身份ref，逐字執行短loader；guard從同一次bytes核hash再解JSON、排他建立image-input-consumed，JS核job／SHA／結構後直接傳packet給imagegen，不轉錄prompt。
5. Root精確匹配實際v2 wrapper與同cell terminal，讀回實際封包SHA及工具await毫秒。由唯一output_hint artifact逐位元收存raw與gui-result，第一張成功才派第二張。
6. 第二張收存後，原active hold整份位元恢復；checks/close.json保存校驗。所有呼叫結束，不再生成修補圖。
7. 先用本輪BOX程式逐像素重播原B，確認與已接受BOX相同（checks/processing-baseline.json）。兩張新raw再套同一BOX、固定P1色盤、alpha≥128、無抖色、透明RGB歸零。保存配方、1×／4×深淺底與處理耗時。
8. 原生PNG機械2/2 PASS。既有crop checker四種模式共4次呼叫／8個file-mode檢查，0旗標、0程式錯誤。這些只描述畫布、透明與邊界；不驗收掌向、角色魅力或動畫。
9. 原Astra另看raw與BOX及已接受基準，[獨立AI覆核](reviews/astra-results.json)保留可見與未知。新版同一網頁R009有重產1／2與原圖／BOX四個選項，左圖始終是相同類型的已接受基準。
10. 作者之後逐張提供真實判斷；目前沒有新接受／拒絕事件，不從生成、機械或AI結果推定。

## 改善、不足與下一步

改善有兩種：一是R008執行錯誤沒有混入實驗統計；二是R009兩次實際呼叫確實使用已核准封包，產圖變異與BOX後製可分開比較。原圖、全部候選、失敗、座標、配方和時間皆能追溯。

不足是同一請求仍有外觀與構圖變異，前景fit寬度39→41／43已不同，不能說已具跨格一致性。n=2不能估長期美術成功率；作者審閱分母0，不計接受率。產圖總80.635秒，另有兩次BOX處理時間；工具外規劃／審查工時UNKNOWN，不能推完整成本。加上R008偏差，本階段實花3call、工具await總117.226秒，其中有效同B樣本2。

下一步先等作者比較這兩張原圖及BOX；再按實際差異挑「生成參照上下文」或「固定raw的單一後製規則」對照。先把正面產圖與工作流比完，暫不做其他角度、完整動作或四向／八向。
