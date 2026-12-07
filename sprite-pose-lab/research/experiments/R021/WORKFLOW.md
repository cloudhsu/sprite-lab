# R021 真正動作產製

文件ID：POSE-R021-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。

S01：依作者「製作完成」執行['atk03']、['NW']，共1個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。

S02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。

S03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。

S04-atk03-NW：原Luna1次內建回圖，raw SHA `81ec7fa5fbe561103a193f1bef1543e3b9d553b03b97038ca0d3c81d77148cad`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。7原生來源／7曝光、755ms，無逐格變換。28mode檢查／7旗標，三底已輸出，原Astra與作者覆核尚待。

S05-A01：INTERNAL_ROW_REGISTRATION_FAIL。一個全段矩陣無法消除相反方向的內部行跳，禁止逐格補位。改R029單排試驗，未宣稱修好。 詳outcome.json及reviews/root-recorded-astra-results-A01.md。
