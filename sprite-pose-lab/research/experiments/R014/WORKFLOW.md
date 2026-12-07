# R014 真正動作產製

文件ID：POSE-R014-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。

S01：依作者「製作完成」執行['idle']、['W', 'NW', 'SE', 'N', 'NE', 'E', 'S', 'SW']，共8個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。

S02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。

S03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。

S04-idle-W：原Luna1次內建回圖，raw SHA `2c8ef45460fbf9e4183700ce2965b29aec3f44cd90b22ab01d6084ced2020831`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。3原生來源／4曝光、2000ms，無逐格變換。12mode檢查／9旗標，三底已輸出，原Astra與作者覆核尚待。

S04-idle-NW：原Luna1次內建回圖，raw SHA `fd80f3e7bab6bf540f3a841634664471993fcedd32f5cdd224869553c8760825`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。3原生來源／4曝光、2000ms，無逐格變換。12mode檢查／9旗標，三底已輸出，原Astra與作者覆核尚待。

S05-A01：NATIVE_GRID_FAIL。停止其餘六個舊job；R020改完整人物同座標重複模板＋獨立3D呼吸導引。 詳outcome.json及reviews/root-recorded-astra-results-A01.md。
