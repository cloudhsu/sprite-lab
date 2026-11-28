# R051 檢視器讀側演化

素材選版契約v1未重寫。原綁viewer/motion-reference.js逐byte保存在inputs/motion-reference-before.js；AD001補當格宣告，AD002修首格借線與快取，AD003綁352個原相機／底稿／父件參照，AD004補缺首格仍留有效當格及主入口once、模型未回傳用語。各階段前版與收據保留。

checks/ground-before-defects.json是在實際舊AD001載入碼用合成metadata重現兩反例：有效current940畫960、缺current仍畫960。不是實際人物有這些數值；原圖沒動。Astra後續靜讀發現首格讀不到會清當格，AD004再修，不能把先前6案例PASS冒充已涵蓋缺基準。

最終checks/ground-browser.json涵蓋10個合成情境（有效但不同Y、缺宣告、錯canvas/pivot、越界/非有限Y、缺／無canvas／不同canvas首格、缺當格），另驗R004舊相機、真格與toggle前後src/尺寸/座標。缺失URL是刻意合成測試，非正式素材缺檔。cache啟用，實際R051.2 JS hash讀回吻合。前版9案例與AD002全向QA收據另存history，最終版又跑完整全向QA。

橘線是宣告地面基準或原相機世界原點投影，不是雙足同Y落地／實際承重線。首格十字只用來比pivot，當格圓與線由當格有效配方/宣告決定；首格失效省比較，不造假Δ=0。世界位移由引擎管理，這輪不另加入任何像素位移，未提供數值不猜零。

新主R051-INTEGRATED是無hash預設，依atk01只播一次停末格。R051-INTEGRATED-LOOP明列循環診斷、共用同64PNG，不另當方向候選。原lineart/color/complete-parent是歷史參照，不列正式合成層；3D亦只讀metadata。工具未回傳的底層影像模型名稱記UNKNOWN，不推成供應商未公開的事實。
