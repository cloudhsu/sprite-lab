# R023 真正動作產製

文件ID：POSE-R023-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。

S01：依作者「製作完成」執行['move']、['E', 'W', 'NW', 'SE', 'N', 'NE', 'S', 'SW']，共8個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。

S02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。

S03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。

S04-move-E：原Luna1次內建回圖，raw SHA `a9341eb2bde34be2f06850af28862400c8928276df7f68660d62048a1fabbc2f`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。8原生來源／8曝光、680ms，無逐格變換。32mode檢查／24旗標，三底已輸出，原Astra與作者覆核尚待。

S04-move-W：原Luna1次內建回圖，raw SHA `a6c4db1a7a6b4379c6cd7066d6c8b47f1e123b08cc909b14e9a8238866be345a`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。8原生來源／8曝光、680ms，無逐格變換。32mode檢查／8旗標，三底已輸出，原Astra與作者覆核尚待。

S05-A01：MOVE_PILOT_EXPANSION_STOPPED。兩個不同失敗分欄；其餘六向未派發不是失敗。保留全部raw和24/8程式旗標，不靠清底或逐格置中通過。 詳outcome.json及reviews/root-recorded-astra-results-A01.md。
