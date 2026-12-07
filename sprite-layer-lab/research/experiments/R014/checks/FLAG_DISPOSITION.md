# R014最後8格的程式旗標處置

文件ID：DOC-R014-FLAGS｜版本：1｜日期：2026-11-20｜維護：root｜AI審查：同一Astra｜使用者：未審

| 檢查 | 原結果 | 實圖處置與界線 |
| --- | --- | --- |
| edge-clip | 0/8 | 所有正式格有安全邊界；原生LEFT近景是裁切參考，歷史raw旗標不移為成品裁斷 |
| stray-fragment | V006 F01/F08各12px；V007 0/8 | Astra及程式一起抓到同一肩緣灰片；改用實際BODY邊緣修補，舊PNG/工具輸出保留 |
| matte-residue | 0/8 | 沒有被此啟發式抓到大塊殘底，不等於所有AA/顏色邊界無污染 |
| edge-fringe | 8/8 | root已看全8格飽和青藍底、淺深底；白髮/灰甲/鋼刃本身灰色，另確有少量紫邊來源，保留REVIEW，沒有當false-positive自動清掉 |
| region-fill-consistency | 0/8 | 原工具沒有候選旗標；不代表逐格全部材質與手形都通過 |
| sequence-qc | 有8有效格、edge0；數字列報 | 未給判準限制時原工具exit0只表示報數完成，不能作scale/骨架全合格 |
| anchor-drift | F02/F04/F05/F06/F07共5/8 | 此工具的可見底部代理被抬腳／弓步／劍改變；原數值保留，逐相位審，不把它冒充骨盆或固定pivot |
| ground-proxy | 8格395/395、後右heel/sole proxy X/Y差0 | 這個後腳代理曾用於登錄，僅證實實際輸出重測，不是獨立支撐力／真踝測量 |
| grid/flat-cut | 512 review grid未旗標 | 每格來自原1254固定格一致縮放；原尺寸單格另做edge檢查；沒有用bbox重置中 |

新RIGHT六手形態側別維持UNKNOWN；LEFT-F01/F03/F07因真正重疊／遮擋保持UNKNOWN，F02/F04有來源支持，F06沿F05。V007仍有原生5px肩袖小台階、F06護手近空手及回收偏急。人工使用者缺陷數未測；本表不是使用者接受或引擎驗收。

[最後工具報告](selected-V007-A01/report.json) · [飽和底](../previews/R014-V007/NW-contact-saturated-teal.png) · [AI逐格審查](../reviews/ASTRA-final-NW-eight.md) · [統計](../STATISTICS.md)。
