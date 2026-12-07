# R038：受擊E的未用額度恢復

2026-12-07｜root準備、原Luna執行、原Astra覆核；作者尚未驗收。

S01：原POSE-R026-HURT-E-A01在第一個await loader throw，已覆核0image/0raw。舊claim／失敗／關閉receipt不改；新job只承接未使用的一次影像額度，沒有重試已執行的影像呼叫。

S02：為沿用現有round-local guard，三ref逐位元組搬存副本，實際packet只變三個路徑字串。原packet SHA另存，prompt與ref順序／影像hash相等；不是整份packet bytes相同，詳inputs/equivalence.json。

S03：字面prompt、三圖、實際packet、wrapper、新目的地及停止條件完成；精確預審前不生成。

S04-hurt-E：原Luna1次內建回圖，raw SHA `5b4c9738529f031e229490abbff1a111dbb2fe19e84e4b7319ac57c35756d910`、[1254, 1254]，精確call_id output_hint完整來源/SHA核對；保留原圖與所有9窗。4原生來源／4曝光、400ms，無逐格變換。16mode檢查／4旗標，三底已輸出，原Astra與作者覆核尚待。

S05：原Astra實讀四相位、三底及APNG，支持E與原七向組成八向診斷。4fringe及空窗487點alpha1保留；掌指／承重／主觀1x仍未驗，作者尚未驗收。見outcome和reviews/astra-result-A01.md。
