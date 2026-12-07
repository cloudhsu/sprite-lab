# R034 可見前指拆分：控制條件停止

文件 ID：LAYER-R034-WORKFLOW｜2026-11-28｜狀態 ABORTED；人物對照 NOT_RUN。

1. 核對12來源hash、方法0.24、既有hold及Astra參照適用性。參照只作自身指柄拓樸控制，不是SE同視角真值。
2. 事前固定契約、已知測試條半徑6px、前指核心alpha255條件、正反疊序與無重疊負控制；控制無有效重疊就停人物拆分。
3. Astra審契約與來源，分別觀測參照五核心多邊形與原手五核心、多處UNKNOWN。保存實際提示、觀測並鎖hash；未看新結果後改多邊形。
4. 輸出參照控制圖與核心遮罩，但opaque交集為0，正反疊序無可見差異；correct重組相同不能證明遮擋。程式於事前gate拒絕並停止，人物三種遮罩均未執行。
5. 保留AssertionError的數值與說明。整個PowerShell最後因後續unittest成功而exit0，不能拿shell總exit0當實驗成功。
6. 查實際原圖：指腹核心參照alpha251至254、原手252至254，兩者alpha255均0。整圖alpha有255在其他位置，因此只看extrema不足。
7. 107標準unittest通過，代表合成器的已知合成案例通過，沒有否定實圖gate失敗。原RGBA、條件、多邊形、未知及所有已產控制圖保留。
8. 封存本輪停止結果。R035另立alpha-aware控制，保留原alpha並以獨立source-over公式驗結果；不回改R034為通過，0人物／動畫。

```mermaid
flowchart TD
A["12來源與事前契約"]
B["Astra核心觀測先鎖定"]
C["alpha255交集為0"]
D["控制無敏感性；人物停止"]
E["保留失敗；另立alpha-aware契約"]
A --> B
B --> C
C --> D
D --> E
```
