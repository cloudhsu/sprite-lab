# R026：依圖生成與原位材質重繪

文件ID：R026-WORKFLOW｜版本2｜2026-11-27｜狀態A_MAPPED_E_PENDING｜維護root｜覆核既有Astra｜美術接受使用者。

1. 已完成：核工作樹與main/origin為b1fddc9，讀AGENTS、治理、registry、METHOD0.21、R025結果及R015/R016使用者回饋。前一goal turn為progress，原品質與八向動畫目標尚未達成。
2. 已完成：固定SE/F03、全1024畫布、完整右臂／手／劍，複製四張相同參考。A/E兩實際封包的refs順序、檔案內容和路徑完全相同；不拿歷史較好回圖當新控制。
3. 已完成：A保留原Generate開句；E只將同一連續句換成原位材質重繪並保留袖根／肘／柄尾／護手／尖端位置與各段投影長度。single-factor-report檢查替換回原句後整份prompt逐字相同。這是文字任務對照，工具沒有揭露可宣稱的硬像素鎖定模式。
4. 已完成：新契約從當前必要欄位建立，A/E同全畫布像素中心映射；沒有沿用R025的V視窗欄位。沿用已覆核null與軸線量測，程式只改輪次／組名／契約路徑與共同座標欄名，lineage留hash。45項標準測試通過。
5. 已完成：既有Astra核實際輸入／精確封包後MODEL_TRIAL_ALLOWED，root建立29份bound文件proof及A/E各1call allowance。結論只能歸整句指令，不拆成REPAINT一詞或宣稱硬像素鎖定。
6. 進行中：A已一次回1254 RGBA且actual packet／exact artifact配對通過，E才按原包送出。root送E後才看A；原生尺寸與alpha保留，不重送未知回執。
7. 未執行：Astra先在原生圖看七點、半徑、手別／握持／2D完成度／軸線，不能辨認的xy/radius留null。再依兩組相同映射量測，SOURCE必要門檻未過就停止正式合成，UNKNOWN不當PASS。
8. 未執行：若有可用來源，再以原身體／左手／腳／肩甲與已驗座標流程組合，按方向相位正確遮擋；有完整證據再擴相鄰格與八向。若兩組都失敗，停止本輪開句微調，另凍結分組／上下文試驗，評估合併日誌而非每張湊篇。

```mermaid
flowchart TD
  A["1｜固定全畫布四參考"]
  B["2｜只換開頭任務句"]
  C["3｜核對字元與hash"]
  D["4｜Astra審精確封包"]
  E["5｜新A與E各一次"]
  F["6｜原生觀測與共同座標"]
  G["7｜決定來源與合成去留"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
```

已改善：開句任務變因可逐字核對，其餘輸入完全固定。仍不足：尚無新回圖，不宣稱重繪指令能鎖像素或修好比例、手別。原64格與使用者接受0保留，其他動作維持既有規劃。

[本輪優先順序](PRIORITIES.md) · [凍結契約](contracts/trial-v1.json) · [實際提示詞差異](checks/single-factor-report.json)。
