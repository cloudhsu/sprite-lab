# R025共同階段交付

文件ID：LAYER-STAGE-R025｜版本1｜2026-11-27｜狀態AI_REVIEWED_DRAFT／整合驗證完成｜維護root｜美術接受與發布：使用者。

1. 讀前輪失敗與METHOD0.20，核上一階段6d165da已推送、遠端讀回，沿用原Luna/Astra。選固定SE/F03完整右臂／手／整劍，不改分組。
2. 只由舊導引選[144,128,848,832)704方窗，確認持劍部件與灰BODY完整保留。A全畫布、V圖1/4同窗NEAREST放大，材質及原握持參考位元固定。新回圖不參與選窗。
3. 固定正逆映射、像素中心與半徑傳播。Astra指出v1繼承全畫布換算的矛盾，在0call前保留初稿、追加v2，prompt與圖未改；42項標準測試通過後精確preflight放行兩指定job。
4. 同一Luna先A再V各1call，0重試；A actual packet／exact artifact映射後才送V，root送V後才看A。兩張皆要求1024、回1254 RGBA，原像素／alpha保留，角色配置gpt-6-luna，影像底層UNKNOWN。
5. Astra分別觀測原生7點與估計半徑。A兩段代理鏈及柄長FAIL、刃長區間僅代理PASS；V三段已知長度FAIL，袖根中心null，所以上臂代理與對肩平移null。兩張手別UNKNOWN，沒有證明錯手或RIGHT。軸線定性依實圖，V輕微偏差受端點誤差限制，未斷言3px失敗。
6. 根據預審指出的程式限制，保留bound量測v1、不跑不實假設，另存v2處理null及實際軸線欄。3項標準測試和Astra核可後執行；V真實null也可保留其他量。0新產圖修正、0新正式mask／人物／動畫，兩allowance全關，hold維持active。
7. R025/C001封存139檔。原生source與canonical診斷加入同一viewer；704輸入窗與[390,130,700,780)展示裁窗分清。前者事前定單位，後者未參與量測。
8. 新增L038一篇：公平還原比較與缺點依賴；L037的刃柄比主題保留。TXT＋六PNG同層，所有來源／製作／修前文圖在evidence。Astra看全文與六成圖，再核腕口語義及兩張來源手別的精度修正，維持草稿。
9. 根代理驗證45項標準unittest、5份診斷逐位元重算、兩新source12種檢視、81份流程閱讀、原64格／56unique內容與八向745ms連播。38篇228圖解碼／複製／搜尋／390px排版通過；舊37篇259份文圖及發布ledger不變，R017～R025凍結資料逐檔相符。Git index與遠端讀回另依實際收據，不在此預稱推送成功。

```mermaid
flowchart TD
  A["1｜固定導引視窗"]
  B["2｜統一正逆映射"]
  C["3｜Astra核精確封包"]
  D["4｜A與V各一次"]
  E["5｜原生點與未知量"]
  F["6｜來源失敗停止合成"]
  G["7｜封存與L038六卡"]
  H["8｜重播與保留驗證"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

完成的是固定映射與未知值的可追溯檢查改進，METHOD0.21已實際Astra覆核；生成來源品質仍失敗，美術接受0。新文章是草稿，沒有對外發布，01～06的使用者發布確認保留。

下一步依Astra建議只改主圖任務語句：依圖生成對照沿原位材質重繪，全畫布／四refs／分組／門檻固定；NOT_RUN，必須新契約與精確預審。不再盲調本輪ROI，也不將舊64格當新方法跨向驗證。

證據：[R025完整流程](../../experiments/R025/WORKFLOW.md) · [統計](../../experiments/R025/STATISTICS.md) · [來源事實](source-receipt.json) · [最終覆核](reviews/astra-final-review.json) · [精靈瀏覽器](viewer-browser.json) · [保留檢查](checks/preservation.json)。
