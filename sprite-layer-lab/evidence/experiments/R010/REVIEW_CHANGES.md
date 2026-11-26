# R010審查後的規劃變更

文件ID：DOC-R010-CHANGES｜版本：1｜日期：2026-11-19｜來源：沿用Astra審查與root整合

| 初稿／原有差異 | 問題 | 採用處置與影響 |
| --- | --- | --- |
| catalog把idle排1，但完整循環在M4 | 若只依數字排程會先做完idle，拖住atk01 | 完整交付順序改atk01→atk02→atk03→idle→move→dash→cast→hurt；idle的M0錨點準備與M4完整交付分欄 |
| cast寫施法手與劍安置待定，共用規格卻是右手始終持劍 | 後續可能暗改換手或收劍 | 本案預設右手持劍、左手不持物施法；法術類型／格數仍待定；變更持劍方式須另有過渡設計 |
| R009單格F05=160ms，atk01相位權威F05=65ms | 複製舊viewer時長會破壞M1播放節奏 | 正式8格由action-timeline讀值，總745ms；歷史診斷檔不改 |
| 連段到M3才實作 | 若M1只留下回idle的成品，第二段缺乏完整銜接依據 | M1即保存隨揮／收勢完整姿勢與運動方向；具體分支格號在實際連播後定，補格另計 |
| M0仍有靴投影FAIL、RIGHT軸REVIEW與原BODY布局FAIL | 不能因完成規劃就升格成美術全過 | 全部保留；先處理來源與新導引，後見登錄與真實觀測分開，不重設R009失敗預算 |

規劃初稿到1.1的文字變化在此依實際審查重建，這份表不是原始初稿的逐byte快照。catalog與當前計畫／入口修改前的實際bytes另在history以hash保存；R010準備度v1引用的是盤點當時catalog草案，可由該hash歷史檔取回。

[審查原稿](reviews/ASTRA-production-plan.md) · [整體規劃1.1](../../../ACTION_PRODUCTION_PLAN.md) · [逐步記錄](WORKFLOW.md)
