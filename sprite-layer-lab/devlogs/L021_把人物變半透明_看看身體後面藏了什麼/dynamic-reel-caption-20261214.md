# L021 把人物變半透明，看看身體後面藏了什麼 動態 Reel 文案

狀態：動態 Reel 已由 Hsu 於 2026-12-14 核准，尚未排程／發布；排程仍需核准卡。格式 1080x1920、30fps、12 秒、靜音，八格精靈圖實際連播。原始文案與素材保留不動。

File: L021-dynamic-reel.mp4 / preview L021-dynamic-reel-preview.jpg

English hook: Make the sprite see-through — what is hiding behind the body?

English subtitles (burned in):
- Make the sprite see-through.
- Final art on the left. Layer x-ray on the right.
- Hidden arms and sword, back in view.
- Only saved layers show. Nothing is invented.

Facebook Reel caption:

Make the sprite see-through — what is hiding behind the body?

【2D 精靈圖研究｜分圖層生成實驗-21】

把人物變半透明，看看身體後面藏了什麼

看完整合成圖時，身體會把後面的手臂和劍遮住。這是成圖需要的效果，卻也會讓檢查變得不方便。

所以我最近請 AI 把預覽右側改成半透明，並加上圖層透視。不是只把整張人物淡化，而是讀回保存的來源層，按照原來位置，讓各層以半透明方式疊在一起。

這樣就可以看見身體下面還保留哪些部件，也比較容易看出接點和遮擋。左側動畫仍顯示正式成圖，右側負責檢查，想看正常結果時也能切回完全不透明。

這次沒有重新產角色圖，也沒有修改原始素材。改的是觀察的方法：把原本被遮住、但確實保存在圖層裡的像素顯示出來。

當然，來源沒有畫出的部分，不會因為開了透視就突然出現。這是一個比較方便的檢查工具，不是替人體正確性多蓋一個章。

#獨立遊戲 #遊戲開發 #開發日誌 #開發工具 #Claude #Codex #AI協作 #AIAgent

Sprite Lab：https://github.com/cloudhsu/sprite-lab
