# 製作進度與階段紀錄

文件ID：DOC-PROGRESS-VIEW｜狀態：由原始紀錄產生的閱讀視圖｜更新：2026-11-20T04:47:36.198551+00:00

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

### atk01／NW／R014／atk01 NW完整八格

[原始紀錄](evidence/experiments/R014/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F02／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F03／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F04／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F05／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F06／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F07／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F08／guide：DONE、REVIEW。沿用相位rig、正向左掌指框架與左右非對稱鞋楦；保留本格完整right來源、深度及camera。
- F01／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F02／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F03／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F04／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F06／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F07／generate：DONE、REVIEW。完成BODY圖集回圖；固定格共享來源呼叫，不把六個來源格算六次產圖。
- F01／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F02／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F03／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F04／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F06／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F07／compose：DONE、REVIEW。固定格切出BODY與完整RIGHT來源，按本格幾何前後類別延伸至實際輪廓，從全透明畫布合成。
- F05／compose：DONE、REVIEW。逐byte保留R013-F05成品。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，來源與播放曝光分開計數。
- F01／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F02／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F03／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F04／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F06／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F07／compose：DONE、REVIEW。完整人物上下文回圖按固定格切出，只用正式AI像素建立連貫可見人物。
- F01／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F02／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F03／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F04／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F06／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F07／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。
- F01／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F02／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F03／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F04／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F06／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F07／compose：DONE、REVIEW。共用BODY尺度與整層定位；完整RIGHT來源以實圖袖根/肩甲代理平移，依相位分前後；F06沿F05 bodyhold。採局部LEFT高解析mask。
- F01／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F01／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F02／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F02／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F03／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F03／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F04／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F04／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F05／generate：DONE、REVIEW。沿用已存在來源格，0新call；F05逐byte保留、F08重用F01。
- F05／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F06／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F06／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F07／generate：DONE、REVIEW。實際BODY/完整RIGHT/LEFTdetail來源回圖與近景失敗已落盤；圖集多格共用call，不按邏輯格灌呼叫數。
- F07／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- F08／generate：DONE、REVIEW。沿用已存在來源格，0新call；F05逐byte保留、F08重用F01。
- F08／frame_review：DONE、REVIEW。逐格實圖與源層/遮擋/肩腕/鞋/深淺底及相鄰格審查，已知缺點不清除。
- CLIP／sequence_review：DONE、REVIEW。實際按序8格與745ms APNG／HTML播放、首尾重用、後足與pivot代理及局部交接都檢查。
- CLIP／archive：DONE、REVIEW。完成8格來源重播、舊截止清單、文件連結及網頁檢查，保留全輪中間資料並建立本機截止清單。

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
