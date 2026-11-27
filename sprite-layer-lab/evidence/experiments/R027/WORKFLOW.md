# R027：生成分組與相關材質參考

文件ID：R027-WORKFLOW｜版本3｜2026-11-27｜狀態：COMPLETED_REJECTED_SOURCE_GROUPS｜root整合／既有Astra覆核／使用者未接受。

1. 固定問題與預算：同SE/F03，新A完整臂手劍1call，B連續臂手1call＋完整劍1call，各一來源組。分組、輸出範圍與相關參考路由共同改變，不能歸因純圖層數。
2. 從同一凍結mesh／camera獨立渲染完整臂手及武器；深度重組RGBA等於原FULL，保留手後柄段與300個被擋投影像素；不是裁可見ID。保存4張輸入mask。
3. FULL／ARM_HAND用原握持參考；WEAPON只用同來源的無皮膚金屬片。Astra實看確認；保留來源hash、裁框、貼圖座標。
4. 凍結全畫布像素中心映射、適用量點及容差。ARM_HAND沒有武器端點，肘到武器握點不適用；實際抓握軸看不清則UNKNOWN，禁止補點。
5. 既有Astra審三個實際packet、42個bound檔、角色及目的地保護，建立3個有界allowance。標準單元測試60項通過；每job一次、零重試，先FULL、後ARM_HAND、再WEAPON，前次exact artifact映射後才能派下一個。
6. 同一Luna完成三次，均1254RGBA，原樣保存。root待第三個job已送出才看前兩張，未據回圖更改條件。實際呼叫、prompt、有序refs、角色配置與exact artifact／raw hash逐一核對；影像底層模型UNKNOWN。額度用完後關閉本輪allowance，hold維持active。
7. Astra逐張看原生圖後標點：FULL手別UNKNOWN，柄長FAIL；ARM_HAND右手可見形態獲支持，上臂過長；WEAPON刃長代理區間PASS、柄長與柄尾位置FAIL。程式按同次AI標點計算，三張不是六個獨立失敗。
8. 補核握點位置、完整性／2D完成度／多餘部件、軸線保守上界；保留bound量測不變。三張都不具備診斷試組條件，因此0輸出mask、0診斷合成、0新人物／動畫。來源失敗圖仍在同一檢視器，清楚標非成品。
9. 後見檢查發現原握柄導引無獨立端帽。記為R028待測假設，原FAIL不改；不縮劍、不移劍套拳、不擴八方向。與R026合併成有新內容的L039草稿，封存前由既有Astra覆核。

```mermaid
flowchart TD
  A["1 固定兩種來源政策"]
  B["2 同mesh獨立渲染完整部件"]
  C["3 依部件路由參考"]
  D["4 凍結三call與判準"]
  E["5 既有Luna依序各一次"]
  F["6 原生觀測與適用量測"]
  G["7 來源失敗停止組合"]
  H["8 保存失敗與端帽待測假設"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
```

![實際導引及AI來源，各部件分開顯示、沒有組合](previews/guide-and-source-roles.png)

改善：完整來源與隱藏段可追溯，手別／比例／實際接觸分開；不足：兩政策都無可用來源，尚未提高最終合成成功率。詳見[統計](STATISTICS.md)、[去留](ASSESSMENT.md)、[重播](REPRODUCE.md)。
