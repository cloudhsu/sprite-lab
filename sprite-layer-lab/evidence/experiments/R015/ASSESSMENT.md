# R015 方法評估與剩餘限制

文件狀態：試產選版完成，使用者美術接受NOT_REVIEWED。METHOD仍0.16，未把這輪變成普遍成功規則。

| 步驟／變更 | 實際改善 | 不足／下輪可驗 |
| --- | --- | --- |
| 同一3D動作換七相機 | 八方向相位與相機有共同來源，不鏡射 | 不能保證AI保住肩、腳、掌與投影 |
| BODY6＋完整RIGHT7 | 保存遮住前的全臂／全刃，能獨立定位與重組 | BODY常自行放大；需原生觀測、整層登錄。手指證據不足 |
| 窄工作格固定crop | SE實測無系統橫壓，肩肘護手尖能回投 | 畫布尺寸正確仍可能局部改投影；N短刃需另修 |
| 洋紅bodycontext | 右臂尺度較isolated來源穩；身體RGB不進正式圖 | chroma spill需處理；去key不是解剖認證 |
| 最近表面Z | 避免SE膝／脛處刃心斷裂與髮切護臂 | AI形狀不等於3D面；肩甲需實圖曲線override |
| 全真銀甲曲線覆袖根 | 比部分ROI硬切連續，SE/NE/E已有實圖比較 | 規則不是任意角度的完整人體排序；S缺肩帶姿勢不能只修mask |
| 定向來源修正 | N正背步與投影改善，S抬肩、SW收肘改善 | 單張尺寸未照要求、局部定位仍要整片平移；S頸接縫等仍REVIEW |
| F01整臂剛性reuse預試 | 在產圖前以殘差25px拒絕不適合的SW F07替換 | 有一張合理來源不代表所有相位能靠位移得到 |
| 機器＋AI實圖分工 | 程式抓到來源UUID／alpha區外異動／連通碎片等；AI找到錯向與肩缺失 | bbox錨點、填色ROI會誤報；finger/鞋別不能由命名通過 |

每向選版與具體殘差見[選擇契約](contracts/selected-directions-v1.json)、[Astra最終複核](reviews/ASTRA-final-eight-directions.md)、[15議題ledger](reviews/issue-ledger.json)。手別／鞋楦證據不足一律UNKNOWN，不以右手字樣當解剖證明。

完整2D骨架重建與3D骨長獨立比對尚未執行；這輪做的是實圖代理點、整層變換與depth metadata，不宣稱線代能從單視圖唯一還原隱藏肢體。遊戲真正顯示尺寸、collision center及移動向量未提供；128/256/512為review顯示，root motion由runtime負責。底層影像模型未公開。

本輪保存整套提示詞、引用hash、原圖、失敗、圖層、mask、配方與討論演進，供後續討論／技能優化。沒有修改或匯出Skill；目前只是本機證據，不是成效因果證明或已接受release。
