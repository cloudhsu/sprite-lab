# R023：在主要底稿內再加入身體上下文

文件ID：R023-WORKFLOW｜版本2｜2026-11-27｜狀態COMPLETED_REJECTED_SOURCE_PAIR｜維護root｜覆核既有Astra｜使用者接受NOT_REVIEWED。

R022的A/B完整來源都有右手握持的可見支持，但臂鏈與柄長過大。這輪保留完整手、臂與劍分組，固定SE/F03，先測主目標的額外人體上下文；拆手或拆劍留待獨立後續試驗。

1. 已完成：核對AGENTS、治理、registry、METHOD0.19、R022凍結結果及既有Astra接續建議；工作樹起點為7770e4e。
2. 已完成：A取R022 B的四張參考原檔，但重新呼叫作本輪控制；C只換圖一。原RIGHT的5720個非零alpha像素RGBA逐點保留，僅在完全透明處加入37452個同座標灰BODY像素，新增mask外差異0。
3. 已完成：契約v1初稿帶入舊修訂欄位及「前三圖固定」矛盾，0call前保留初稿並追加v2，只固定圖2/3/4；提示詞與圖像未因此改變。Astra獨立實看並核對兩包prompt與像素差，輸入預審通過。
4. 已完成：既有Astra通過實際輸入、5項guard測試與派送程式預審，active hold僅放行兩指定job；root依序送同一GUI Luna，無CLI恢復／替代角色。
5. 已完成：A後C各一次，2raw、0重試；A exact-call映射成立才送C，root在C送出後才看A。實際以讀取已審JS檔執行，再由JS讀JSON packet，原prompt字元與四refs一致。trace parser初版只辨直接貼入JS而停止，保留失敗logs後補辨讀檔路徑；沒有重新產圖。原生均1254 RGBA、未清邊或縮放原圖。
6. 已完成：既有Astra分別看原圖與三底，保留原生估點及半徑；兩張完整來源、袖根獨立，無灰BODY／多餘手身混入，RIGHT形態有可見支持。兩組臂鏈與柄長皆超門檻，C刃長區間跨15%列UNKNOWN；腕口真值與三維可達性仍未知。
7. 已停止正式合成：兩張FAIL來源完整保留，0正式輸出mask、0新人物、0新動畫；輸入用新增區與保護區mask各1張另存。新增後見診斷為同軸武器的刃／柄長比，不回寫事前門檻、不將共享端點當獨立證據。下一輪優先固定同一握手參考的呈現尺寸，另凍結契約；日誌先併入下一輪的參考呈現議題評估，避免重複L036。

```mermaid
flowchart TD
  A["1｜固定相位與完整分組"]
  B["2｜保留原RIGHT像素"]
  C["3｜圖一額外加入灰BODY"]
  D["4｜Astra審精確輸入"]
  E["5｜同Luna各一次"]
  F["6｜原圖先量與看手形"]
  G["7｜查袖根融合與尺度"]
  H["8｜記去留與後續條件"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

![實際A/C輸入及新增區mask，尚非模型結果](previews/input-A-C-and-added-mask.png)

這不是純排列因果試驗：C主圖也重複了圖四已提供的人體資訊。能回答的是「已另附灰身體時，主目標內再加入同座標身體」的這一對結果。各一次、同一持久會話，不是獨立盲驗，也不能推一般成功率。

最大風險在袖根：95個新增灰像素緊鄰完整RIGHT，72點位於[410,430,480,500)袖根框，上方y<370握柄／刃區的鄰接為0。原圖多頭身、肩甲、第二隻手，或袖根無法獨立辨識，依契約停止採用。

來源權威：contracts/trial-v2.json、checks/input-pixel-report.json、各attempt/prompt.txt、inputs.json及tool-packet.json；實際執行另見selected-execution-evidence.json，source點位與判讀見reviews/astra-A/C-observations.json。

| 投影距離／1024整畫布 | 導引 | 新A | C |
| --- | ---: | ---: | ---: |
| 袖根到肘代理 | 49.55 | 92.12 | 109.33 |
| 肘到衍生握柄基準 | 66.17 | 128.68 | 140.63 |
| 柄尾到護手 | 39.90 | 89.53 | 98.43 |
| 護手到劍尖 | 186.21 | 187.37 | 213.51 |

本對C的臂鏈與柄長更偏離，不代表已證明灰身體總是有害。後見的刃／柄比分別2.09、2.17，導引4.67；對完整、剛性、同軸武器，共同投影縮短或等比倍率不改此比值。這項計算只定位比例問題，沒有證明是哪張參考造成，也不是新的接受門檻；詳見checks/weapon-ratio-diagnostic.json。

本輪改善是更完整的輸入像素與實際執行證據，仍不足的是生成來源對投影與部件比例的遵循。已關閉兩個用完的allowance，hold持續active。模型會話配置gpt-6-luna已讀回；provider實際模型及影像底層未揭露，保留null。

[統計](STATISTICS.md) · [去留](ASSESSMENT.md) · [C001凍結清單](checkpoints/C001/inventory.json)。outcome.new_masks欄位指正式合成mask；兩張輸入mask不屬於正式合成產物。
