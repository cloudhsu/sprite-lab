# R010 結果追加更正 A02：原 B raw 已有作者接受

文件 ID：`PIXEL-R010-RESULTS-AMENDMENT-A02`｜2026-12-16｜狀態：既有作者判定的範圍更正；R010 新診斷裁切及圖板作者尚未驗收。

**原 B raw 與原 B BOX 已在 OWNER-20261215-02 獲得作者接受。** R010 原稿只讀入後一份 OWNER-20261216-01，漏接前次接受，因而把兩張 raw 一概寫成尚未驗收；這項記錄錯誤由本 A02 更正。後一次回饋沒有撤銷原 B raw 的接受。本輪沒有新的作者判斷。

## 正確範圍及來源

| 圖像 | 原有作者狀態 | 來源及 SHA-256 |
| --- | --- | --- |
| 原 B raw | 已接受；僅限該單張正面人物，不擴為動畫或方法全面通過 | [OWNER-20261215-02，accepted/B_RAW](../../reviews/OWNER-20261215-02/decision.json)；`1e47753b5ef784991ecd1c8e86a7cd9c0d8a10856c63834a122062353a993104` |
| 原 B BOX | 已接受；後次回饋再次確認 | [OWNER-20261215-02，accepted/B_BOX](../../reviews/OWNER-20261215-02/decision.json) 與 [OWNER-20261216-01，accepted/B_BOX](../../reviews/OWNER-20261216-01/decision.json)；`ae82d49120e941cf851ded76da8309be97532fddca23fda079a4cfeeb9764a1c` |
| R009 重產1 raw | 作者尚未驗收 | [OWNER-20261216-01，not_reviewed](../../reviews/OWNER-20261216-01/decision.json)；`00b8fbdce03afc8ad9dc10c918776c3865d8a22acfa452b8239b5c3b48c16b91` |
| R009 重產1 BOX | 已拒絕；原話指出頭髮、鞋子、手 | [OWNER-20261216-01，rejected/R009_REPEAT_01_BOX](../../reviews/OWNER-20261216-01/decision.json)；`461b4beb46c54b03d05170adafa24ee015630573a3213bcb94de736ce2c7729c` |
| R010 所有新裁切／圖板 | 作者尚未驗收；不繼承父圖接受或拒絕 | 本輪僅生成診斷顯示裁切，沒有新增作者判定。 |

前次判定原話為「B的圖跟B的Box轉換ok,其他不行」。其 decision.json 的 SHA-256 為 `61f71893338b4c6f30e4eca3260bdc836f58166c034a9b90f69f4a08e0be407b`；後次 decision.json 的 SHA-256 為 `8935f876a98a3ee233e17fff4e39efec04345d4bc8bdc1fbb68990261ce7a3da`。兩份原始判定均未修改。

## 舊敘述如何併讀

- [RESULTS.md](RESULTS.md) 的「接受只綁定原 B／BOX」「原圖尚未驗收」、頭髮表格的「raw哪個髮型符合作者偏好仍未驗收」，以及下一步第1點泛稱「raw未驗收」，均應改讀為：**原 B raw 與 BOX 是已接受的既有基準；待作者判定的是 R009 重產1 raw，以及本輪新診斷顯示。** 不需請作者重新接受原 B raw。
- [observations.json](observations.json) 的 `owner_scope` 與頭髮 `unknowns`、[inputs.json](inputs.json) 的 `owner_scope.raw_owner_review`、[contract.json](contract.json) 的兩條 `acceptance_boundaries`，以及 [viewer-integration.json](viewer-integration.json) 的全域 scope／原 B raw `parent_owner_status`，凡把兩張 raw 全視為尚未驗收的部分，均由本 A02 限定更正。這些凍結文件保留原始位元組，不回寫。
- 原有 AI 視覺差異觀察、ROI、座標回溯、圖像像素及0呼叫契約不變。原 B raw 已接受，不等於 R010 對每個局部的推論都獲得作者確認；左右手錯誤與生成／BOX 的因果貢獻仍沒有由本輪證明。

## 檢視器接入

root 請使用 [viewer-integration-A02.json](viewer-integration-A02.json)，並同時連到原 [RESULTS.md](RESULTS.md) 與本更正。四個原 B raw asset 的 `parent_owner_status` 已標回 `ACCEPTED` 並連到前次判定；四個重產1 raw 維持 `NOT_REVIEWED`。16個新裁切的 `crop_owner_review.status` 全維持 `NOT_REVIEWED`，圖板及R010整體也仍為作者尚未驗收。

圖板產生程式及 A01 快照的文字只有案例、階段、尺寸、倍率、ROI 脈絡與顯示限制，沒有「所有 raw 未驗收」之字樣；本 A02 不重畫圖板。所有 PNG、舊 manifest、RESULTS、receipt、SHA256SUMS 與其他既有紀錄保持原位元組。

## 檢查及下一步

A02 只追加文字／JSON；0產圖、0修圖、0裁切重製。逐檔 hash 讀回、16個 asset 路徑／尺寸／hash，以及作者狀態隔離檢查見 [追加收據](amendments/OWNER-SCOPE-A02.json) 與 [讀回結果](checks/owner-scope-A02-readback.json)。這是技術與記錄更正，沒有執行全案 build／test 或 Git 操作。

後續如需判斷重產1的拒絕來源，應以已接受原 B raw／BOX 為基準，請作者判讀**重產1 raw**是否可接受，或另設控制單一因素的新實驗；不能藉此把原 B 接受改成待審，也不能把原圖的接受轉授給新裁切。
