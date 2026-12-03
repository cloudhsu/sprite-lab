# R012 真正動作產製

文件ID：POSE-R012-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。

S01：依作者「製作完成」執行['atk02', 'atk03']、['NW']，共2個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。

S02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。

S03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。

S04-atk02-NW：原Luna1次內建回圖，raw SHA `b853684c1e50fb03f3b2c2b17b77526852f903a9fd4e26e4ac3f538164ef47f9`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。6原生來源／6曝光、605ms，無逐格變換。24mode檢查／6旗標，三底已輸出，原Astra與作者覆核尚待。

S04-atk03-NW：原Luna1次內建回圖，raw SHA `bba4f3f74adfc899ace4199ea265682dec0d67a0973d68b6587be04673c2108f`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。7原生來源／7曝光、755ms，無逐格變換。28mode檢查／7旗標，三底已輸出，原Astra與作者覆核尚待。

S05-A01：CHAIN_ART_REGISTRATION_FAIL。精確世界網格接點是必要參考；不能保證新2D像素接點一致。改R019完整姿勢參照及全段共享校準。 詳outcome.json及reviews/root-recorded-astra-results-A01.md。
