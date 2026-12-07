# R036 連續握持窗：A退回，B保留局部候選

文件ID：LAYER-R036-WORKFLOW｜2026-11-28｜狀態：2call/2raw；A退回、B幾何UNKNOWN，正式人物0。

1. 讀AGENTS、治理、METHOD0.25及R035失敗。分類上輪為PROGRESS：兩輪控制與分割揭露真缺口，43日誌、0.25及原始資料已推送920bee1；完整目標未完成。
2. 選同一SE/F03原完整arm與sword，保留原生及共同1024版本。固定96視窗[432,304,528,400)，全手／護手／柄尾在窗內，刃上緣、前臂下緣延伸是預期scene-crop，不能當完整新部件。
3. A主底只有手，B主底加同位原劍；其餘三參考相同，兩組都見到劍。記錄source-over引入的主圖像素差，不稱純層數因果。兩份taskcore相同，actualprompt/reforder/hash各自保存。
4. 沿用Luna原session做唯讀健康檢查，真turncontext為gpt-6-luna、工具image_gen__imagegen可用，舊defaultcwd已失效所以全部工具明指新D路徑。底層影像模型UNKNOWN，不由Luna名稱猜測。
5. Astra實看輸入，先標源圖四個可見2D特徵及半徑。沒有用3D骨點補不可見握軸；源點在呼叫前鎖定。後續interval固定3canonicalpx，舊比例UNKNOWN保留。
6. 48檔exactcandidate及外部測試hash由既有Astra核對，116標準測試通過。核准A/B各1call、先A後B、0retry；finalproof加審查檔共49bind。只安裝這兩額度，hold仍active，無關狀態不動。
7. A在既有Luna執行精確function-call.js。root一次載入envelope未完成exit0，尚未送MQ；改PowerShell讀同封包後首次送出，與實際turn核對。Luna也曾以cmd讀PowerShellhere-string失敗，再以one-linePython核對；這些是產圖前I/O，非image重試。
8. A一次生成1254RGBA後，先核唯一toolcode、實際packet、完整output_hint原路徑與rawSHA位元。root與Astra未看A美術前就按原條件送B，不因A外觀改案。B同樣一次，兩call均唯一映射。
9. 保存兩份原圖、gui-result、選定execution與exactpath收據，關閉兩個已用額度，剩餘0，全域hold仍active。未清理rawalpha/RGB、未改尺寸、未搜索latestartifact。
10. 兩call完成後才首次看圖。保存原生淺／深／青綠三底；用固定NN縮回96，直接四通道替換COPY的window。窗內逐像素等於候選縮回，窗外等於舊基準；不以候選alpha再當paste遮罩，無fit/位移/羽化/補環。
11. Astra先看未加新點的raw與回貼，標四特徵與native半徑，另記RIGHT、可見握持、腕口及上下跨窗材料／輪廓；觀測hash鎖住後才算誤差。兩張屈指連續，但A新增navy帶接回銀灰護臂，A退回。B灰護臂可接回，保留局部視覺候選。
12. A左翼interval下界3.023004高於3，仍FAIL、不四捨五入過關；其餘3點UNKNOWN。B左翼/柄尾兩點支持，右翼/袖口兩點UNKNOWN。B袖口合併半徑3.12485超過容差，追加精度分析但不換點／縮半徑。
13. 14分析／PNG在隔離runtime以原raw/cached觀測精確重播一致，沒有新AI或imagecall。原父arm/sword皆保留，完整人體／動畫／使用者接受均0。sharedviewer新增R036-A/B，可看原生、實際點、三底與原位回貼。
14. 既有Astra核最終數值和去留，允許0.26只採研究解讀。下一輪另立零生成同相機全身對照，確認是共同肩臂還是新window出問題；不再反覆重標無法精確的袖口中點。新主題合寫L044六卡草稿。

```mermaid
flowchart TD
A["同源完整手劍；固定96窗"]
B["A手only／B同位劍；其他參考相同"]
C["Astra精確預審；Luna各1call"]
D["兩原圖與完整artifact逐位核對"]
E["原位RGBA回貼；原生觀測先鎖"]
F["A材質斷接退回；B局部支持但定位未知"]
G["0.26研究規則與下一張全身對照"]
A --> B
B --> C
C --> D
D --> E
E --> F
F --> G
```
