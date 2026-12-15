# 製作進度與階段紀錄

文件ID：DOC-PROGRESS-VIEW｜狀態：由原始紀錄產生的閱讀視圖｜更新：2026-12-15T02:34:09.126286+00:00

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

[原始紀錄](research/experiments/R011/workflow-events.jsonl)

- CLIP／design：PLANNED、REVIEW。依使用者建議建立idle三張來源姿勢的試驗提案，尚未產圖。

### atk01／NW／R012／左右鞋回饋複查（原R009-V002）

[原始紀錄](research/experiments/R012/workflow-events.jsonl)

- F05／frame_review：DONE、FAIL。使用者指出原R009-V002兩靴都像左鞋；成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不能當RIGHT通過。

### atk01／NW／R013／非對稱左右鞋楦真實重畫

[原始紀錄](research/experiments/R013/workflow-events.jsonl)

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

[原始紀錄](research/experiments/R014/workflow-events.jsonl)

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

### atk01／SE／R015／atk01 SE八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F02／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F03／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F04／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F05／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F06／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F07／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F08／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／N／R015／atk01 N八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／NE／R015／atk01 NE八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F02／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F03／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F04／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F05／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F06／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F07／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F08／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／E／R015／atk01 E八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F02／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F03／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F04／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F05／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F06／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F07／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F08／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／S／R015／atk01 S八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／SW／R015／atk01 SW八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F02／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F03／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F04／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F05／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F06／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F07／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F08／register：DONE、REVIEW。完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／W／R015／atk01 W八格

[原始紀錄](research/experiments/R015/workflow-events.jsonl)

- F01／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F02／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F03／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F04／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F05／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F06／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F07／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F08／guide：DONE、REVIEW。旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F02／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F03／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F04／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F05／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F06／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F07／generate：DONE、REVIEW。實際Luna來源已返回；呼叫原始時間見execution，階段收據時間另列。raw/shared cells不重複算產圖次數。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F02／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F03／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F04／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F05／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F06／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F07／generate：DONE、REVIEW。實際圖集回傳；按相位ID取來源，共享raw只算一次呼叫。
- F01／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F02／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F03／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F04／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F05／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F07／compose：DONE、REVIEW。先保留完整RIGHT，按本向本格幾何深度拆前後；在全透明新畫布貼上AI來源。F06 BODY引用同向F05。
- F06／generate：DONE、REVIEW。F06身體沿用本向F05完整BODY；右臂取獨立F06。
- F08／generate：DONE、REVIEW。F08逐byte重用F01，曝光數與產圖呼叫數分開。
- F08／compose：DONE、REVIEW。F08逐byte重用F01，回原始站姿。
- F01／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F01／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F02／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F02／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F03／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F03／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F04／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F04／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F05／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F05／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F06／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F06／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F07／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F07／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- F08／register：DONE、REVIEW。選版配方讀回實際固定canvas/pivot及整層變換，重播一致；未做逐骨擬合。
- F08／frame_review：DONE、REVIEW。root逐格來源／姿勢與對照檢查，Astra各向實圖分次審查；已知問題與UNKNOWN不抹去。
- CLIP／sequence_review：DONE、REVIEW。8格實播兩輪，來源hash與順序、每向745ms及固定落點／保留完整圖層核對。
- CLIP／archive：DONE、REVIEW。保留本向八格來源、所有失敗及採用配方，列入R015-C001本機試產封存。

### atk01／S／R016／獨立肩甲 S

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／SE／R016／獨立肩甲 SE

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／N／R016／獨立肩甲 N

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／NE／R016／獨立肩甲 NE

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／E／R016／獨立肩甲 E

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／NW／R016／獨立肩甲 NW

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F02／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F03／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F04／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F05／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F06／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F07／compose：DONE、REVIEW。清舊甲後，袖座位於手臂下，新灰甲位於袖根上；保留原完整source與所有mask。
- F01／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F01／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F01／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F02／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F02／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F02／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F03／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F03／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F03／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F04／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F04／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F04／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F05／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F05／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F05／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F06／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F06／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F06／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F07／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F07／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F07／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／guide：DONE、REVIEW。保存當時實際送入的有序導引與固定裁窗；第八格沿第一格，沒有新導引。
- F08／generate：DONE、REVIEW。沿用同一Luna的實際來源；一call產七相位，F08複用F01，不重複計call。 原execution無raw狀態保留；exact artifact交付恢復另有amendment。
- F08／register：DONE、REVIEW。依既定裁窗、mask及原paste_xy定位；保存完整source與局部派生層。
- F08／compose：DONE、REVIEW。F08明示複用F01 exact PNG，固定畫布/pivot；無新call。
- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／SW／R016／獨立肩甲 SW

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／W／R016／獨立肩甲 W

[原始紀錄](research/experiments/R016/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。沿用atk01共同八相位及745ms；本輪只修肩甲接合，W/SW沿用。
- F01／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F01／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F01／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F02／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F02／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F02／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F03／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F03／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F03／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F04／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F04／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F04／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F05／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F05／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F05／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F06／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F06／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F06／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F07／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F07／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F07／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- F08／guide：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／generate：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／register：DONE、REVIEW。沿用R015既有圖與配方／導引來源，逐byte保留；本輪沒有重新執行產圖或美術認證。
- F08／compose：DONE、REVIEW。最終選版固定1254透明畫布，配方RGBA精確重播；W/SW byte一致，六向scope外零變更。
- F08／frame_review：DONE、REVIEW。六向以root/Astra實圖審查選版；W/SW沿用未重審，13px新碎片精確清除，其他EDGE/STYLE與舊解剖限制保留。
- CLIP／sequence_review：DONE、REVIEW。瀏覽器實播兩輪並核對八格hash／相位順序、固定pivot及745ms時間；圖像接合另依逐格審查。
- CLIP／archive：DONE、REVIEW。保存本向實際來源、mask、配方、失敗與去留理由；C001完整性另外由inventory逐檔回讀。

### atk01／S／R017／實際步驟紀錄

[原始紀錄](research/experiments/R017/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。Freeze four-case diagnostics and synthetic A/B/C before treatment execution
- F02／frame_review：DONE、REVIEW。Replay exact source, localize original checker flags and retain original art bytes
- F02／frame_review：DONE、REVIEW。Execute frozen RGB-only and alpha-only ablations against known clean and corrupted pixel truth
- F02／frame_review：DONE、REVIEW。Improve readable same-coordinate crops and add diagnostic views to existing viewer
- CLIP／design：DONE、REVIEW。Adopt diagnostic interpretation only; retain RGB candidate experimental; independent Astra reviewed new journal and six cards
- CLIP／archive：DONE、REVIEW。Close diagnostic trial after measured controls, independent review and browser checks; freeze source bundle

### atk01／NW／R017／實際步驟紀錄

[原始紀錄](research/experiments/R017/workflow-events.jsonl)

- F05／frame_review：DONE、REVIEW。Replay exact source, localize original checker flags and retain original art bytes

### atk01／NE／R017／實際步驟紀錄

[原始紀錄](research/experiments/R017/workflow-events.jsonl)

- F03／frame_review：DONE、REVIEW。Replay exact source, localize original checker flags and retain original art bytes

### atk01／W／R017／實際步驟紀錄

[原始紀錄](research/experiments/R017/workflow-events.jsonl)

- F05／frame_review：DONE、REVIEW。Replay exact source, localize original checker flags and retain original art bytes

### atk01／NW／R018／實際步驟紀錄

[原始紀錄](research/experiments/R018/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。Freeze zero-generation same-source mask comparison before treatment output
- F04／compose：DONE、REVIEW。Execute frozen one-pixel source-ink recovery and exact transparent-canvas composition
- F05／compose：DONE、REVIEW。Execute frozen one-pixel source-ink recovery and exact transparent-canvas composition
- F06／compose：DONE、REVIEW。Execute frozen one-pixel source-ink recovery and exact transparent-canvas composition
- F04／frame_review：DONE、FAIL。Retain originalA after actual root/Astra image review; reject local candidate
- F05／frame_review：DONE、FAIL。Retain originalA after actual root/Astra image review; reject local candidate
- F06／frame_review：DONE、FAIL。Retain originalA after actual root/Astra image review; reject local candidate
- CLIP／archive：DONE、FAIL。Retain rejected trial and originalA; freeze all source maps, masks, compositions, reviews and corrected metadata

### atk01／NW／R019／實際步驟紀錄

[原始紀錄](research/experiments/R019/workflow-events.jsonl)

- F05／design：DONE、REVIEW。Freeze distinct full-component-behind-occluder strategy after rejected R018 trial
- F05／compose：DONE、REVIEW。Retain X intermediate and single B candidate with full metal behind masked original foreground
- F05／frame_review：DONE、FAIL。Retain originalA after actual root/Astra image review; reject local candidate
- CLIP／archive：DONE、FAIL。Retain rejected trial and originalA; freeze all source maps, masks, compositions, reviews and corrected metadata

### atk01／NW／R020／實際步驟紀錄

[原始紀錄](research/experiments/R020/workflow-events.jsonl)

- F05／design：DONE、REVIEW。Freeze observed arc endpoints, one rigid RGB mapping and fixed-alpha mask before candidate execution
- F05／compose：DONE、REVIEW。One frozen same-source RGB arc translation, all original alpha retained; exact fresh-canvas replay
- F05／frame_review：DONE、FAIL。Retain originalA after actual root/Astra image review; reject local candidate
- CLIP／archive：DONE、FAIL。Retain rejected trial and originalA; freeze all source maps, masks, compositions, reviews and corrected metadata

### atk01／NW／R021／實際步驟紀錄

[原始紀錄](research/experiments/R021/workflow-events.jsonl)

- F05／design：DONE、REVIEW。Freeze single RGB endpoint-weight contrast, exactly same37 allowed points/source colors as rejected R020
- F05／compose：DONE、REVIEW。Execute one frozen endpoint-weight change over the original37 source mappings, all alpha exact
- F05／frame_review：DONE、FAIL。Retain originalA after comparing actual start/end and overall readability; close weight trial without retuning
- CLIP／archive：DONE、FAIL。Retain rejected trial and originalA; freeze all source maps, masks, compositions, reviews and corrected metadata

### atk01／SE／R022／實際步驟紀錄

[原始紀錄](research/experiments/R022/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze two explicit reference packets differing only optional neutral body context; no calls yet
- F03／design：DONE、REVIEW。Correct Rwrist semantics to grip-axis proxy before calls; preserve v1 as never submitted
- F03／design：DONE、PASS。Bind reviewed v2 packets and write-once guards to two bounded allowances; keep active hold
- F03／generate：IN_PROGRESS、REVIEW。Preserve CLI resume failure, recover same existing GUI session without changing image packet
- F03／generate：DONE、REVIEW。Preserve exact A raw and actual imagegen orchestration trace before visual assessment
- F03／generate：DONE、REVIEW。Deliver exact B raw through same GUI role and save actual packet execution evidence
- F03／frame_review：DONE、FAIL。Review full source handedness and projected proxy lengths before registration
- F03／compose：STOPPED、FAIL。Stop formal masks, registered layer pixels and final character composition
- F03／design：DONE、PASS。Adopt measurement/provenance safeguards in METHOD0.19 and retain L036 as reviewed draft
- CLIP／archive：DONE、REVIEW。Archive two rejected complete source candidates and one reviewed draft

### atk01／SE／R023／實際步驟紀錄

[原始紀錄](research/experiments/R023/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze a new control and primary-body-context treatment without changing original RIGHT pixels
- F03／design：DONE、PASS。Bind reviewed A/C exact packets and five tested guards to two fresh allowances
- F03／generate：DONE、REVIEW。Preserve both exact source artifacts and reviewed-file execution routes
- F03／frame_review：DONE、FAIL。Review raw native source proportions and right-hand evidence independently
- F03／compose：STOPPED、FAIL。Stop formal masks and character assembly; keep full raw sources
- CLIP／archive：DONE、REVIEW。Freeze completed source-context pair and defer duplicate diary until combined-stage assessment

### atk01／SE／R024／實際步驟紀錄

[原始紀錄](research/experiments/R024/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze full versus half-size grip-reference presentation on identical canvas
- F03／design：DONE、PASS。Bind exact reference-size A/D packets to two reviewed allowances
- F03／generate：DONE、REVIEW。Retain two exact raw artifacts from same existing Luna
- F03／frame_review：DONE、FAIL。Observe raw landmarks before computed interval comparison
- F03／compose：STOPPED、NOT_APPLICABLE。Do not compose rejected sources
- CLIP／archive：DONE、REVIEW。Freeze two rejected source candidates with independent source review

### atk01／SE／R025／實際步驟紀錄

[原始紀錄](research/experiments/R025/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze guide-only viewport and pixel-center inverse before fresh A/V
- F03／guide：DONE、PASS。Allow two exact packets after v2 coordinate conflict closed
- F03／generate：DONE、REVIEW。Retain exact A raw, one actual call mapped
- F03／frame_review：DONE、FAIL。Observe A native geometry and unknown hand
- F03／generate：IN_PROGRESS、NOT_RUN。Await existing V turn without retry
- F03／generate：DONE、REVIEW。Retain exact V native artifact and fixed-inverse preview
- F03／frame_review：DONE、FAIL。Measure observable native points with predeclared inverse; retain V null attachment
- F03／compose：STOPPED、NOT_APPLICABLE。Reject source pair and stop this viewport trial
- CLIP／archive：DONE、REVIEW。Freeze rejected fixed-viewport pair and null-preserving observations

### atk01／SE／R026／實際步驟紀錄

[原始紀錄](research/experiments/R026/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze one contiguous task-opening change with identical four references
- F03／guide：DONE、PASS。Allow two exact task-directive packets after input/code review
- F03／generate：DONE、REVIEW。Retain exact A/E artifacts and same-canvas previews
- F03／frame_review：DONE、FAIL。Compare all4lengths with radial estimates and actual hand/style observations
- F03／compose：STOPPED、NOT_APPLICABLE。Reject both sources, stop task-opening variations
- CLIP／archive：DONE、REVIEW。Freeze rejected task-directive pair, stop opening-sentence tuning

### atk01／SE／R027／實際步驟紀錄

[原始紀錄](research/experiments/R027/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze two source-group policies and part-specific reference routing,3calls maximum
- F03／guide：DONE、PASS。Bind3exact packets with per-part target/routing and sequential artifact guards
- F03／generate：IN_PROGRESS、REVIEW。Retain FULL/ARM_HAND exact artifacts, await sameWEAPONcall
- F03／generate：DONE、REVIEW。Retain all three exact native artifacts; close consumed allowances
- F03／frame_review：DONE、FAIL。Review each part, distinguish role-inapplicable fields and unknown observations
- F03／compose：STOPPED、NOT_APPLICABLE。Reject both source-group policies before masks or identity diagnostic
- CLIP／archive：DONE、REVIEW。Freeze rejected whole versus split source policies with role-aware checks

### atk01／SE／R028／實際步驟紀錄

[原始紀錄](research/experiments/R028/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze original versus explicit endcap guide with unchanged pommel center
- F03／guide：DONE、PASS。Bind reviewed cap-guide pair and two exact packets to bounded allowances
- F03／generate：DONE、REVIEW。Retain two exact native artifacts, close consumed allowances
- F03／frame_review：DONE、REVIEW。Keep A known failure and B unresolved intervals distinct
- F03／compose：STOPPED、NOT_APPLICABLE。Preserve unadopted weapon sources without hand assembly
- CLIP／archive：DONE、REVIEW。Freeze cap guide pair with known failure and unresolved source kept distinct

### atk01／SE／R029／實際步驟紀錄

[原始紀錄](research/experiments/R029/workflow-events.jsonl)

- F03／design：DONE、REVIEW。Freeze guide-only352weapon framing and canonical inverse before either new source
- F03／guide：DONE、PASS。Bind reviewed viewport pair and two exact packets to bounded allowances
- F03／generate：IN_PROGRESS、REVIEW。Retain A exact full source path proof; B unchanged packet submitted
- F03／generate：DONE、REVIEW。Retain two exact full-source paths and close consumed allowances
- F03／frame_review：DONE、REVIEW。Retain B supported geometry proxies and A unresolved intervals
- F03／compose：STOPPED、NOT_APPLICABLE。Keep one weapon source for followup without claiming hand or character assembly
- F03／design：DONE、PASS。Adopt source provenance and observation interpretation rules in METHOD0.23
- CLIP／archive：DONE、REVIEW。Freeze one weapon proxy-supported source and one unresolved control

### atk01／SE／R030／實際步驟紀錄

[原始紀錄](research/experiments/R030/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定完整連續臂手的全畫布與192近景對照
- F03／guide：DONE、PASS。Bind reviewed viewport pair and two exact packets to bounded allowances
- F03／generate：DONE、REVIEW。A 完整連續臂手一次產圖、原生像素與精確來源核對
- F03／generate：DONE、REVIEW。B 完整連續臂手一次產圖、原生像素與精確來源核對
- F03／frame_review：DONE、REVIEW。兩來源原判準量測；A失敗、B未知，均不採用
- CLIP／archive：DONE、REVIEW。封存兩來源：A失敗、B未知，保留所有原圖與觀測

### atk01／SE／R031／實際步驟紀錄

[原始紀錄](research/experiments/R031/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定192近景、同提示詞與參考圖，預定兩次新候選
- F03／guide：DONE、PASS。Bind reviewed viewport pair and two exact packets to bounded allowances
- F03／generate：IN_PROGRESS、NOT_RUN。既有Luna核對固定封包與四參考，執行候選1
- F03／generate：DONE、REVIEW。固定條件候選A：原生來源已交付與完整路徑核對
- F03／generate：IN_PROGRESS、NOT_RUN。固定條件候選B：同封包第二次預定執行中
- F03／generate：DONE、REVIEW。固定條件候選B已交付，完整原始路徑與位元核對
- F03／frame_review：DONE、REVIEW。同封包兩個新來源與歷史候選分開判讀及計數
- CLIP／archive：DONE、REVIEW。封存同封包兩候選均未知的原始證據

### atk01／SE／R032／實際步驟紀錄

[原始紀錄](research/experiments/R032/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定零產圖的中心／可見表面量點校準契約
- F03／guide：DONE、REVIEW。先鎖未標記主點null，再驗精確中心與端面可見性
- F03／frame_review：DONE、REVIEW。完成量點校準與WORKING方法0.24覆核，舊來源判定不變
- CLIP／archive：DONE、REVIEW。封存單格參照校準，不當新人物或八方向完成

### atk01／SE／R033／實際步驟紀錄

[原始紀錄](research/experiments/R033/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定兩組原座標手劍接觸排除診斷；四種疊序預覽均非人物成果
- F03／register：DONE、UNKNOWN。原座標完整部件四疊序，必要外框仍未知
- F03／frame_review：DONE、UNKNOWN。既有Astra覆核四診斷圖；握軸與局部前後仍未知
- CLIP／archive：DONE、UNKNOWN。封存零產圖診斷；0正式人物或動畫採用

### atk01／SE／R034／實際步驟紀錄

[原始紀錄](research/experiments/R034/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定可見前指拆分與真重疊反例控制，0產圖
- F03／guide：STOPPED、FAIL。保存有效重疊0的控制失敗，人物三種拆分NOT_RUN
- CLIP／archive：DONE、FAIL。保存有效重疊0的控制失敗，人物三種拆分NOT_RUN

### atk01／SE／R035／實際步驟紀錄

[原始紀錄](research/experiments/R035/workflow-events.jsonl)

- F03／design：DONE、REVIEW。新契約保留實際alpha，用獨立source-over預期驗已知控制
- F03／guide：DONE、PASS。透明度控制有支持，前指核心三分割退回；正式人物0
- F03／register：DONE、FAIL。透明度控制有支持，前指核心三分割退回；正式人物0
- F03／frame_review：DONE、FAIL。透明度控制有支持，前指核心三分割退回；正式人物0
- CLIP／archive：DONE、FAIL。透明度控制有支持，前指核心三分割退回；正式人物0

### atk01／SE／R036／實際步驟紀錄

[原始紀錄](research/experiments/R036/workflow-events.jsonl)

- F03／design：DONE、REVIEW。固定兩組96握持視窗上下文對照，預算各1call
- F03／guide：DONE、PASS。Bind reviewed viewport pair and two exact packets to bounded allowances
- F03／generate：IN_PROGRESS、NOT_RUN。派送A單次接觸窗工作；實際imagecall數待回讀
- F03／generate：DONE、NOT_RUN。A一個實際call已唯一映射；未做美術評選
- F03／generate：IN_PROGRESS、NOT_RUN。B依既有固定條件派送；imagecall結果待回讀
- F03／generate：DONE、REVIEW。兩個預定call各完成一次，原生RGBA1254回傳與完整產物路徑皆已核對
- F03／register：DONE、REVIEW。A退回；B只保留局部視覺候選，幾何及正式接受仍未知
- F03／frame_review：DONE、UNKNOWN。A退回；B只保留局部視覺候選，幾何及正式接受仍未知
- CLIP／archive：DONE、UNKNOWN。A退回；B只保留局部視覺候選，幾何及正式接受仍未知

### atk01／SE／R037／實際步驟紀錄

[原始紀錄](research/experiments/R037/workflow-events.jsonl)

- CLIP／design：DONE、UNKNOWN。零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記
- F03／register：DONE、UNKNOWN。零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記
- F03／compose：DONE、UNKNOWN。零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記
- F03／frame_review：DONE、UNKNOWN。零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記
- CLIP／archive：DONE、UNKNOWN。零生成全身診斷，兩配方只差固定握持窗；可見接續與定位未知分記

### atk01／SE／R038／SE三格診斷，atk01完整8格仍未完成

[原始紀錄](research/experiments/R038/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。固定三格診斷，不當完整八格；前後同源只換F03
- F02／register：DONE、UNKNOWN。三格診斷範圍F02；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F02／compose：DONE、UNKNOWN。三格診斷範圍F02；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F02／frame_review：DONE、UNKNOWN。三格診斷範圍F02；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F02／sequence_review：DONE、UNKNOWN。三格診斷範圍F02；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F03／register：DONE、UNKNOWN。三格診斷範圍F03；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F03／compose：DONE、UNKNOWN。三格診斷範圍F03；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F03／frame_review：DONE、UNKNOWN。三格診斷範圍F03；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F03／sequence_review：DONE、UNKNOWN。三格診斷範圍F03；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F04／register：DONE、UNKNOWN。三格診斷範圍F04；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F04／compose：DONE、UNKNOWN。三格診斷範圍F04；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F04／frame_review：DONE、UNKNOWN。三格診斷範圍F04；實際播放與有序靜格分項，1倍速感受UNKNOWN
- F04／sequence_review：DONE、UNKNOWN。三格診斷範圍F04；實際播放與有序靜格分項，1倍速感受UNKNOWN
- CLIP／archive：DONE、UNKNOWN。保留兩段三格診斷；完整atk01未驗收，無新正式來源

### atk01／SE／R039／實際步驟紀錄

[原始紀錄](research/experiments/R039/workflow-events.jsonl)

- CLIP／design：DONE、UNKNOWN。僅刀身1988內區材質RGB；已審查單次派送，等待原圖及exactcall核對
- F02／register：DONE、UNKNOWN。僅刀身1988內區材質RGB；已審查單次派送，等待原圖及exactcall核對
- F02／generate：IN_PROGRESS、UNKNOWN。僅刀身1988內區材質RGB；已審查單次派送，等待原圖及exactcall核對
- F02／generate：DONE、REVIEW。真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回
- F02／compose：DONE、PASS。真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回
- F02／frame_review：DONE、FAIL。真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回
- F02／sequence_review：DONE、FAIL。真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回
- CLIP／archive：DONE、FAIL。真實一次材質候選；RGB保護通過，但可見上下端接縫與斷亮紋退回

### atk01／SE／R040／實際步驟紀錄

[原始紀錄](research/experiments/R040/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。固定截線並分開量完整刀身部件與成圖可見邊；原人物未改
- F02／frame_review：DONE、REVIEW。固定截線並分開量完整刀身部件與成圖可見邊；原人物未改
- F03／frame_review：DONE、REVIEW。固定截線並分開量完整刀身部件與成圖可見邊；原人物未改
- F04／frame_review：DONE、REVIEW。固定截線並分開量完整刀身部件與成圖可見邊；原人物未改
- CLIP／archive：DONE、REVIEW。固定截線並分開量完整刀身部件與成圖可見邊；原人物未改

### atk01／SE／R041／實際步驟紀錄

[原始紀錄](research/experiments/R041/workflow-events.jsonl)

- CLIP／design：DONE、REVIEW。同預定F03新舊完整來源比較；人物未改，無新動畫
- F03／frame_review：DONE、REVIEW。同預定F03新舊完整來源比較；人物未改，無新動畫
- CLIP／archive：DONE、REVIEW。同預定F03新舊完整來源比較；人物未改，無新動畫

### atk01／SE／R042／實際步驟紀錄

[原始紀錄](research/experiments/R042/workflow-events.jsonl)

- F02／guide：DONE、REVIEW。原BODY清底、保留guard3px未知帶，v2原生檢查通過後既有Luna一次產透明blade
- F02／design：DONE、PASS。原BODY清底、保留guard3px未知帶，v2原生檢查通過後既有Luna一次產透明blade
- F02／generate：IN_PROGRESS、NOT_RUN。原BODY清底、保留guard3px未知帶，v2原生檢查通過後既有Luna一次產透明blade
- F02／generate：DONE、REVIEW。一次透明blade原圖已核正確來源；原生/合成範圍各2630非root顯著越界，不套用
- F02／frame_review：DONE、FAIL。一次透明blade原圖已核正確來源；原生/合成範圍各2630非root顯著越界，不套用
- F02／frame_review：DONE、FAIL。完整來源幾何退回，原BODY清底／回放可重現；不套用長刃
- CLIP／archive：DONE、FAIL。完整來源幾何退回，原BODY清底／回放可重現；不套用長刃

### atk01／SE／R043／實際步驟紀錄

[原始紀錄](research/experiments/R043/workflow-events.jsonl)

- F02／guide：DONE、REVIEW。原3D單刃投影只校準輸入guide，第4參照替換；精確產圖封包審查中
- F02／design：IN_PROGRESS、NOT_RUN。原3D單刃投影只校準輸入guide，第4參照替換；精確產圖封包審查中
- F02／generate：IN_PROGRESS、NOT_RUN。精確核可後，既有Luna一次產單刃，僅第4參照替換
- F02／generate：DONE、NOT_APPLICABLE。唯一工具請求input moderation400，0回圖，來源品質無觀測，關閉額度
- F02／frame_review：DONE、UNKNOWN。唯一工具請求input moderation400，0回圖，來源品質無觀測，關閉額度
- CLIP／archive：DONE、UNKNOWN。唯一工具請求input moderation400，0回圖，來源品質無觀測，關閉額度

### atk01／SE／R044／實際步驟紀錄

[原始紀錄](research/experiments/R044/workflow-events.jsonl)

- CLIP／design：DONE、PASS。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- F03／generate：DONE、NOT_APPLICABLE。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- F03／register：DONE、PASS。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- F03／compose：DONE、PASS。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- F03／frame_review：DONE、REVIEW。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- F03／sequence_review：DONE、UNKNOWN。來源歸層後零生成袖座99點RGB對照；兩條三格診斷
- CLIP／archive：DONE、REVIEW。局部修色候選保留，原圖層與短序列凍結；非完整方向採用

### atk01／NE／R045／實際步驟紀錄

[原始紀錄](research/experiments/R045/workflow-events.jsonl)

- CLIP／design：DONE、PASS。雙亮弧來源消融：BODY舊甲與新頂層分別貢獻
- F03／compose：DONE、PASS。雙亮弧來源消融：BODY舊甲與新頂層分別貢獻
- F03／frame_review：DONE、REVIEW。雙亮弧來源消融：BODY舊甲與新頂層分別貢獻
- CLIP／archive：DONE、REVIEW。雙亮弧來源消融：BODY舊甲與新頂層分別貢獻

### atk01／NE／R046／實際步驟紀錄

[原始紀錄](research/experiments/R046/workflow-events.jsonl)

- CLIP／design：DONE、PASS。原甲核心抽層：原位0差、改序247；三格紋飾不一致暫緩替換
- F03／compose：DONE、PASS。原甲核心抽層：原位0差、改序247；三格紋飾不一致暫緩替換
- F03／frame_review：DONE、REVIEW。原甲核心抽層：原位0差、改序247；三格紋飾不一致暫緩替換
- F03／sequence_review：DONE、FAIL。原甲核心抽層：原位0差、改序247；三格紋飾不一致暫緩替換
- CLIP／archive：DONE、REVIEW。單格核心拆層可重播；跨格紋飾不一致，原NE動畫不替換

### atk01／NE／R047／實際步驟紀錄

[原始紀錄](research/experiments/R047/workflow-events.jsonl)

- CLIP／design：DONE、PASS。NE八格來源政策：各自原甲、同座標／原時長，候選保留
- CLIP／compose：DONE、PASS。NE八格來源政策：各自原甲、同座標／原時長，候選保留
- CLIP／frame_review：DONE、REVIEW。NE八格來源政策：各自原甲、同座標／原時長，候選保留
- CLIP／sequence_review：DONE、REVIEW。NE八格來源政策：各自原甲、同座標／原時長，候選保留
- CLIP／generate：DONE、NOT_APPLICABLE。不呼叫產圖；沿用85檔已釘hash的原始部件與完整父來源
- CLIP／archive：DONE、REVIEW。NE完整八格來源政策候選保留，原64格不替換；正式接受0

### atk01／NW／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- CLIP／design：DONE、PASS。64格來源盤點，先凍結16代表格／12撤甲與4NA；NW擴向需獨立預審
- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F07／frame_review：DONE、FAIL。NW擴向預審失敗：RIGHT-front銳角切甲；停止8格候選，另存兩張失敗診斷
- CLIP／archive：DONE、REVIEW。封存16代表對照與F07阻擋；方法改善但NW整向候選0，作者尚未驗收

### atk01／N／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／NE／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／E／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／SE／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／S／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、PASS。指定新甲撤層診斷
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、PASS。指定新甲撤層診斷
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／SW／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、NOT_APPLICABLE。無指定新甲，全部原層保留；不刪最後持劍臂
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、NOT_APPLICABLE。無指定新甲，全部原層保留；不刪最後持劍臂
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／W／R048／實際步驟紀錄

[原始紀錄](research/experiments/R048/workflow-events.jsonl)

- F03／compose：DONE、NOT_APPLICABLE。無指定新甲，全部原層保留；不刪最後持劍臂
- F03／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收
- F05／compose：DONE、NOT_APPLICABLE。無指定新甲，全部原層保留；不刪最後持劍臂
- F05／frame_review：DONE、REVIEW。逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收

### atk01／NW／R049／實際步驟紀錄

[原始紀錄](research/experiments/R049/workflow-events.jsonl)

- F07／design：DONE、PASS。追三點直接深度與26來源，固定856點核心及四控制一候選
- F07／compose：DONE、PASS。原位抽層重播後，分開跨袖座13點與front19點
- F07／frame_review：DONE、REVIEW。三底靜格支持E局部去尖角；紫邊保留、作者尚未驗收
- CLIP／archive：DONE、REVIEW。封存一格候選，R050完整NW另立契約；日誌待整向結果避免重複

### atk01／NW／R050／實際步驟紀錄

[原始紀錄](research/experiments/R050/workflow-events.jsonl)

- CLIP／design：DONE、PASS。NW每相位沿舊甲，F07沿已驗E；4–6層，完整八曝光745ms，作者尚未驗收
- CLIP／compose：DONE、PASS。NW每相位沿舊甲，F07沿已驗E；4–6層，完整八曝光745ms，作者尚未驗收
- CLIP／frame_review：DONE、REVIEW。NW每相位沿舊甲，F07沿已驗E；4–6層，完整八曝光745ms，作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。NW每相位沿舊甲，F07沿已驗E；4–6層，完整八曝光745ms，作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。沿111份已釘來源，F07重用原值衍生層；無新模型回圖
- CLIP／archive：DONE、REVIEW。完整NW八格候選保留；三底接合與甲族有支持，作者尚未驗收

### atk01／N／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F02／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F05／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F08／frame_review：DONE、REVIEW。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。局部支持與未知並存，不當整格通過。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／NE／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F02／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F08／frame_review：DONE、FAIL。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。有明標可見問題，非作者拒絕。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／E／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F02／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F08／frame_review：DONE、REVIEW。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。局部支持與未知並存，不當整格通過。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／SE／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F02／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F03／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F04／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F08／frame_review：DONE、REVIEW。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。局部支持與未知並存，不當整格通過。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／S／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F02／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F03／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F04／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F08／frame_review：DONE、FAIL。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。有明標可見問題，非作者拒絕。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／SW／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F02／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F08／frame_review：DONE、REVIEW。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。局部支持與未知並存，不當整格通過。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／W／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F02／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F08／frame_review：DONE、REVIEW。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。局部支持與未知並存，不當整格通過。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／NW／R051／實際步驟紀錄

[原始紀錄](research/experiments/R051/workflow-events.jsonl)

- CLIP／design：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／generate：DONE、NOT_APPLICABLE。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／compose：DONE、PASS。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- CLIP／sequence_review：DONE、REVIEW。八相位來源選擇與原位重播；主一次745ms，另診斷loop；作者尚未驗收
- F01／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F02／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F03／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F04／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F05／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F06／frame_review：DONE、REVIEW。AI六欄分項覆核；局部支持與未知並存，不當整格通過。
- F07／frame_review：DONE、FAIL。AI六欄分項覆核；有明標可見問題，非作者拒絕。
- F08／frame_review：DONE、FAIL。AI六欄分項覆核；F08逐byte沿F01同圖，不另算獨特姿勢。有明標可見問題，非作者拒絕。
- CLIP／archive：DONE、REVIEW。八向整合來源與一次/循環模式可重播；保留該向分項缺陷與未知，作者尚未驗收

### atk01／S／R052／實際步驟紀錄

[原始紀錄](research/experiments/R052/workflow-events.jsonl)

- F02／design：DONE、PASS。固定14原生點與42＋2來源，布角／斜線分開歸因
- F02／generate：DONE、NOT_APPLICABLE。0產圖、0新美術候選；修正記錄狀態值，不重跑診斷
- F02／compose：DONE、PASS。六單層／六prefix／六omit，沿完整父臂及歷史scope追來源
- F02／frame_review：DONE、REVIEW。三底確認兩因；省整袖座會開頸孔，只作反事實診斷
- F02／archive：DONE、REVIEW。兩因來源歸層完成；18診斷可重播，0修圖候選

### atk01／S／R053／實際步驟紀錄

[原始紀錄](research/experiments/R053/workflow-events.jsonl)

- F02／design：DONE、PASS。預鎖65點與單一候選，不碰尖角／混端
- F02／generate：DONE、NOT_APPLICABLE。0模型呼叫，沿既有完整RIGHT同座標RGBA
- F02／register：DONE、PASS。三舊承載層只清mask，完整袖面另層置甲前
- F02／compose：DONE、PASS。新透明畫布標準合成，65點內等完整父，外0差
- F02／frame_review：DONE、REVIEW。三底中央線減弱，殘線兩端與尖角保留，只留局部候選
- F02／sequence_review：DONE、REVIEW。同F01/F03之間只換F02；三格320ms是診斷，未驗完整攻擊
- F02／archive：DONE、REVIEW。保留65點袖內帶局部候選；殘線與尖角保留，主八向不改

### atk01／S／R054／實際步驟紀錄

[原始紀錄](research/experiments/R054/workflow-events.jsonl)

- F02／design：DONE、PASS。固定範圍的原生分片順序對照
- F02／compose：DONE、PASS。固定範圍的原生分片順序對照
- F02／frame_review：DONE、REVIEW。固定範圍的原生分片順序對照

### atk01／NW／R009／歷史F05：新增使用者否決，見逐格檢查

[原始紀錄](research/experiments/R009/checkpoints/C001/inventory.json)

- F05／design：DONE、REVIEW。沿用NW/F05主斬動作；使用者動作正評不擴成完整八格驗收。
- F05／guide：DONE、REVIEW。有3D與掌指導引；這格與其他相位的缺口仍保留。
- F05／generate：DONE、FAIL。兩次雙靴回圖均改善方角，但投影未通過；呼叫回圖成功不等於美術成功。
- F05／register：DONE、PASS。固定局部裁圖與非零座標；含3D預覽只供定位，不作成果。
- F05／compose：DONE、PASS。新透明畫布只讀正式五層；guide像素0、重播差異0、靴區外差異0。這是技術結果。
- F05／frame_review：DONE、FAIL。Astra發現鞋底斜向不符；仍保留edge-fringe等旗標，使用者未驗收新圖。
- F05／sequence_review：NOT_STARTED、NOT_RUN。這份試驗只有單格，沒有完整八格連播結果。
- F05／archive：DONE、NOT_APPLICABLE。失敗試驗已封存，來源與中間產物保留；封存不等於採用。
- F05／frame_review：DONE、FAIL。新增回饋（R012，原R009-V002）：使用者指出原R009-V002兩靴都像左鞋；成對外觀FAIL，各靴鞋楦側別UNKNOWN，後靴不能當RIGHT通過。
