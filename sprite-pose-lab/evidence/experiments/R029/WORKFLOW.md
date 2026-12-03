# R029 真正動作產製

文件ID：POSE-R029-WORKFLOW｜版本1.0｜2026-12-03｜狀態 PREPARED／人物尚未生成｜維護 root｜審查 原Astra｜美術接受 使用者。

S01：依作者「製作完成」執行['atk03']、['NW']，共1個有界工作。每方向完整一張3×3圖集，原生來源格數及曝光分列。

S02：同一套保留世界比例／左右鞋掌與深度渲染重定向到新姿勢。所有相位八向包絡程式通過，完整網格／關節、色塊、線稿和深度可追溯。骨架正確不算成圖正確。

S03：固定角色身份、目標相位與視角上下文三ref；字面prompt、wrapper及來源hash保存。下一步原Astra核精確preflight，root保留active hold只開當批1–2call。人物尚未生成，不將準備當完成。

S03a更正：本輪經strip-context-builder將上文初始3×3改為8×1、要求3344×418，第8窗透明；原準備留history。原Astra核26hash／三ref／單call wrapper後允許一次，後端版型支援UNKNOWN，不合width=8height不猜切格。

S05-A01：REQUESTED_LAYOUT_FAIL_NO_EXTRACTION。要求3344×418／8×1正方格，實得2172×724／3:1。只有一次呼叫，0重試；width!=8height依契約停止抽格，raw仍完整保存及計時。後續如研究全高等欄，只能另立零生成衍生契約，原FAIL不改。 詳outcome.json及reviews/root-recorded-astra-results-A01.md。
