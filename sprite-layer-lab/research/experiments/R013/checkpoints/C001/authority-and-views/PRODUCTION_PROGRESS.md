# 製作進度與階段紀錄

文件ID：DOC-PROGRESS-VIEW｜狀態：由原始紀錄產生的閱讀視圖｜更新：2026-11-19T06:04:38.521613+00:00

規則：[WORKFLOW_VISIBILITY.md](WORKFLOW_VISIBILITY.md)。原始實際步驟在各輪workflow-events，使用者判斷在原始回饋；本檢視不新增接受。

| 動作 | 格數方案 | 已接受完整方向 |
| --- | --- | --- |
| idle | 3格試驗／未定稿 | 0/8 |
| atk01 | 8格 | 0/8 |
| atk02 | 待設計 | 0/8 |
| atk03 | 待設計 | 0/8 |
| move | 待設計 | 0/8 |
| dash | 待設計 | 0/8 |
| cast | 待設計 | 0/8 |
| hurt | 待設計 | 0/8 |

## 實際可追溯紀錄


### idle／NW／R011／實際步驟紀錄

[原始紀錄](evidence/experiments/R011/workflow-events.jsonl)

- CLIP／design：PLANNED、REVIEW。依使用者建議建立idle三張來源姿勢的試驗提案，尚未產圖。

### atk01／NW／R012／左右鞋回饋複查（原R009-V002）

[原始紀錄](evidence/experiments/R012/workflow-events.jsonl)

- F05／frame_review：DONE、FAIL。使用者指出原R009-V002兩靴都像左鞋；成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不能當RIGHT通過。

### atk01／NW／R013／非對稱左右鞋楦真實重畫

[原始紀錄](evidence/experiments/R013/workflow-events.jsonl)

- F05／guide：DONE、REVIEW。建立具有內外側差異的一對鞋楦，保留踝位、腿姿及NW相機；Astra允許單次實圖試產。
- F05／generate：DONE、REVIEW。同一Luna依實際新導引回傳一張雙靴RGBA；190.4秒，尚待raw與成品美術複查。
- F05／compose：DONE、PASS。R013-V001在新的透明畫布貼五個正式2D來源層；區外0變動、guide0、重播0、新鞋不裁切。
- F05／frame_review：DONE、FAIL。V001左右鞋配對得到中等支持、鞋底斜勢恢復；小腿接縫仍有8／14px收窄，整格暫不採用。
- F05／generate：DONE、REVIEW。第2／最後一次真實回圖修小腿寬度，175.65秒；最終只採凍結calf bands，腳型保留A01。
- F05／compose：DONE、PASS。A01配對鞋型加A02指定calf bands，所有band外像素對V001完全相同。
- F05／frame_review：DONE、FAIL。V002前脛改善，後脛仍11px缺寬與外緣跳變，未通過；A01鞋型保留。
- F05／compose：DONE、PASS。零生成：六列已核實舊calf墨線／衣料來源片段作小範圍重接，改85像素。
- F05／frame_review：DONE、REVIEW。V003後脛尖角／透明缺口已閉合、局部修復可用，左右鞋配對支持保留；仍有投影取樣殘差與極小材質銜接痕。
- F05／archive：DONE、REVIEW。整理兩次真實回圖、三版合成及六列來源片段；網頁實測PASS，建立單格試產資料截止清單。

### atk01／NW／R009／歷史F05：新增使用者否決，見逐格檢查

[原始紀錄](evidence/experiments/R009/checkpoints/C001/inventory.json)

- F05／design：DONE、REVIEW。沿用NW/F05主斬動作；使用者動作正評不擴成完整八格驗收。
- F05／guide：DONE、REVIEW。有3D與掌指導引；這格與其他相位的缺口仍保留。
- F05／generate：DONE、FAIL。兩次雙靴回圖均改善方角，但投影未通過；呼叫回圖成功不等於美術成功。
- F05／register：DONE、PASS。固定局部裁圖與非零座標；含3D預覽只供定位，不作成果。
- F05／compose：DONE、PASS。新透明畫布只讀正式五層；guide像素0、重播差異0、靴區外差異0。這是技術結果。
- F05／frame_review：DONE、FAIL。Astra發現鞋底斜向不符；仍保留edge-fringe等旗標，使用者未驗收新圖。
- F05／sequence_review：NOT_STARTED、NOT_RUN。這份試驗只有單格，沒有完整八格連播結果。
- F05／archive：DONE、NOT_APPLICABLE。失敗試驗已封存，來源與中間產物保留；封存不等於採用。
- F05／frame_review：DONE、FAIL。新增回饋（R012，原R009-V002）：使用者指出原R009-V002兩靴都像左鞋；成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不能當RIGHT通過。
