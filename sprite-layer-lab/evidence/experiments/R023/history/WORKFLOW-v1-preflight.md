# R023：在主要底稿內再加入身體上下文

文件ID：R023-WORKFLOW｜版本1｜2026-11-27｜狀態PREFLIGHT_PENDING｜維護root｜覆核既有Astra｜使用者接受NOT_REVIEWED。

R022的A/B完整來源都有右手握持的可見支持，但臂鏈與柄長過大。這輪保留完整手、臂與劍分組，固定SE/F03，先測主目標的額外人體上下文；拆手或拆劍留待獨立後續試驗。

1. 已完成：核對AGENTS、治理、registry、METHOD0.19、R022凍結結果及既有Astra接續建議；工作樹起點為7770e4e。
2. 已完成：A取R022 B的四張參考原檔，但重新呼叫作本輪控制；C只換圖一。原RIGHT的5720個非零alpha像素RGBA逐點保留，僅在完全透明處加入37452個同座標灰BODY像素，新增mask外差異0。
3. 已完成：契約v1初稿帶入舊修訂欄位及「前三圖固定」矛盾，0call前保留初稿並追加v2，只固定圖2/3/4；提示詞與圖像未因此改變。Astra獨立實看並核對兩包prompt與像素差，輸入預審通過。
4. 進行中：同一GUI Luna的write-once派送器、實際packet-loader及消息待最終預審；五項標準unittest通過。hold維持active，尚無R023 allowance，產圖0。
5. NOT_STARTED：A後C、各一次。先把A raw與exact-call artifact對上，才可送C；root不在C送出前看A美術或改C條件。所有候選保留，無重試。
6. NOT_STARTED：原圖先量袖根／肘／腕口／掌心／柄尾／護手／劍尖，握柄基準由柄兩端衍生。腕口無3D真值；尺度、位置、手別、完整性及灰BODY混入分開記。
7. NOT_STARTED：必要來源門檻支持才進正式定位／合成；失敗不靠縮放、縮劍、截件、挪關節過關。有新發現才續日誌，仍用同一檢視器及系列網頁。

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

來源權威：contracts/trial-v2.json、checks/input-pixel-report.json、各attempt/prompt.txt、inputs.json及tool-packet.json。當前尚無正式新圖層、人物合成或新動畫。
