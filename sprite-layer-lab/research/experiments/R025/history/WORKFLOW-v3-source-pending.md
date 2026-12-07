# R025：事前固定輸入視窗

文件ID：R025-WORKFLOW｜版本3｜2026-11-27｜狀態RAW_PAIR_COMPLETE_REVIEW_PENDING｜維護root｜覆核既有Astra｜美術接受使用者。

1. 已完成：讀METHOD0.20與R024失敗，確認前階段6d165da已推送並遠端讀回。沿用完整右臂、手與整劍分組，不改骨架／相位／角色。
2. 已完成：只讀舊導引，固定1024畫布中的[144,128,848,832)704方窗。持劍部件bbox[428,162,496,476]與身體bbox[426,368,600,800]均完整在內；窗外非透明0，NEAREST重建逐RGBA相同。
3. 已完成：A用原全畫布、V以同一方窗放大圖1與圖4至1024；圖2材質與圖3原握持參考位元固定。prompt語義相同，六組座標只依同一事前轉換重表達。畫布占比與有效解析度一同改變，不稱純注意力機制。
4. 已完成修訂：Astra發現v1繼承的native_conversion與新視窗映射矛盾；在0call前保留v1／舊inputs，追加trial-v2，prompt與圖不改。兩組統一用像素中心逆映射：canonical=origin+(native+.5)*side/raw_side-.5，半徑乘side/raw_side；不以回圖bbox或錨點fit。v2是唯一執行契約。
5. 已完成程式準備：viewport.py、measure_geometry.py與analyze_pair.py在產圖前固定，guard/loader沿R024字面替換；42項標準測試通過，其中4項核往返、像素中心邊界、誤差傳播及已知錯比例仍不能被映射隱藏。
6. 已完成：既有Astra通過精確preflight，root寫31份bound hashes，只放行A/V各1call。A一次回圖、1254 RGBA、actual packet與exact artifact映射相符，V才送出；root在V送出後才看A，條件未改。
7. 進行中：A/V各一次已exact mapped，均1254 RGBA、0重試，本輪allowance已全關。A的臂鏈／柄長FAIL，手別UNKNOWN；V交既有Astra原生估點，尚待判讀。量測v1完整保留，v2修正null與硬填直線限制，3項標準測試及Astra覆核通過；固定逆映射診斷已保存，不改raw。
8. 未執行：結果過必要來源門檻才談同座標正式合成；否則保留失敗與mask／座標／診斷，停止本輪。依新發現評估日誌，不預先新增一篇。

```mermaid
flowchart TD
  A["1｜由舊導引固定視窗"]
  B["2｜圖一與圖四同映射"]
  C["3｜凍結座標與逆映射"]
  D["4｜Astra核精確封包"]
  E["5｜新A與V各一次"]
  F["6｜原生估點再還原"]
  G["7｜原門檻決定去留"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
```

![實際A/V輸入，尚非模型成果](previews/actual-input-viewports.png)

已改善：排除了輸入裁掉來源、契約混用公式與回圖後選倍率的風險。仍不足：A來源失敗，V待source覆核，不宣稱來源比例已改善。真腕口、指面接觸與三維可達性規則仍UNKNOWN，不由座標往返補證。
