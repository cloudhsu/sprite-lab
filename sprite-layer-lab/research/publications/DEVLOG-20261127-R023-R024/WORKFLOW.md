# R023／R024共同階段交付

文件ID：LAYER-STAGE-R023-R024｜版本1｜2026-11-27｜狀態AI_REVIEWED_DRAFT／根代理整合驗證完成｜維護root｜美術接受與發布：使用者。

1. 先讀AGENTS、Lab治理、registry、METHOD0.19、R022完整來源失敗與既有Astra建議，繼續原Luna/Astra會話。起點commit為7770e4ec；沒有另建角色。
2. R023凍結「主目標內是否再放灰BODY」，新A/C各1call；全保留原RIGHT5720點，新增灰BODY37452點，保留準備mask與差異。初稿舊欄位矛盾在0call前追加v2，不改prompt／輸入。trace parser先只認literal，修正為驗證已審JS loader；沒有再產圖。來源臂鏈／柄長FAIL，2raw全保留。
3. R023原圖先由Astra估點再量，追加後見刃／柄比診斷：刃長接近但柄長失真；不回寫事前門檻。Astra批准後封存C001共137檔，後續不回寫。
4. R024另凍結圖3前景1x／0.5x，其他參考／核心prompt／判準固定。新A/D各1call，順序A後D且先映射真實呼叫；原圖均1254²，要求1024²之差依原整畫布規則換算。輸入縮小引入有效細節與抗鋸齒差異，底層預處理UNKNOWN。
5. 兩張R024由Astra獨立原圖判讀。D四項較新A接近，仍全超事前15%容差；兩張RIGHT形態有支持，未知真腕／指面接觸／3D不算PASS。0正式mask／人物／動畫，已關閉本輪allowance；Astra批准後C001封存124檔。
6. 保留兩輪提示詞、ordered refs、原圖、selected trace、估點與區間、mask、座標及三底，加入同一viewer的四個source-only入口。因來源退回，不製造最終合成配方與動畫。
7. 評估新分享主題，兩輪合成L037一篇，沒有各輪湊篇。TXT與六張1080×1350實證卡同層，來源與製作／舊稿在evidence。既有Astra實讀文稿與六張卡；依建議補「刃長」精度、R023後見／R024事前演化、卡3的1024單位，保留修前文圖，修後再覆核。
8. 根代理整合檢查：38項標準unittest通過；兩輪儲存來源重算10輸出逐位元相同；既有64格／56unique內容與8方向745ms非等速播放保留；四個新來源共20種檢視及77份流程文件通過；37篇222圖解碼、複製、搜尋與390px排版通過。首次viewer QA誤要求「來源失敗」而頁面實為「來源比例失敗」，保存失敗及v1測試、只修斷言後通過，應用與圖未改。
9. 舊36篇252份文圖與原commit逐位元相同；發布ledger未改，仍01～06在FB／Threads已發布，其餘草稿。R017～R024凍結inventory另逐檔核對。提交前再核Git index與正式納管範圍；推送與遠端讀回以實際Git ref為準，不在本文件預稱成功。

```mermaid
flowchart TD
  A["1｜讀前輪與固定問題"]
  B["2｜R023主圖灰BODY對照"]
  C["3｜失敗封存與比值診斷"]
  D["4｜R024握持參考尺寸對照"]
  E["5｜原判準拒絕兩來源"]
  F["6｜統一viewer與L037"]
  G["7｜Astra實看文與六卡"]
  H["8｜重播與保留檢查"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

完成：4call／4raw／4來源幾何FAIL、0新正式人物／動畫；METHOD0.20採用參考呈現與比值／執行證據的檢查規則，L037為已AI覆核草稿。使用者美術接受0，沒有對外發布。

不足：來源尺寸遵循沒有達標；手形只支持可見右手，遮住或缺真值處仍未知；各組一次、同持久會話，沒有一般成功率／因果估計，也沒有新方法跨格、跨向品質證據。

下一步：Astra建議固定導引視窗，保持完整持劍部件共同生成。視窗、倍率、像素中心及逆映射先凍結，回圖原生標點後固定換算，不讀回圖bbox或吸附關節；這是NOT_RUN的新輪設計，未因本階段封存獲得新call放行。idle等其他動作仍按既有階段門檻。

證據：[R023](../../experiments/R023/WORKFLOW.md) · [R024](../../experiments/R024/WORKFLOW.md) · [來源事實](source-receipt.json) · [最終Astra覆核](reviews/astra-final-review.json) · [瀏覽器](viewer-browser.json) · [保留檢查](checks/preservation.json)。
