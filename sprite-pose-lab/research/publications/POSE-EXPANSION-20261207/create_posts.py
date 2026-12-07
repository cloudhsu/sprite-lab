"""Five distinct observed cases; real images only, no new generation or publication."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[4];APP=ROOT/'sprite-pose-lab';PUB=APP/'research/publications'
THEME='2D 精靈圖研究｜骨架引導整圖實驗';TAGS='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
def frame(r,action,direction,n):return f'research/experiments/{r}/exports/{action}/{direction}/native-cells/F{n:02}.png'
def runframe(r,n):return f'research/experiments/{r}/exports/move/E/frames/F{n:02}.png'
def pair(title,a,b,la,lb,text,limit,footer=None):
    card={'title':title,'images':[{'path':p,'box':[58+i*504,345,460,450]}for i,p in enumerate([a,b])],
      'text':[{'text':t,'xy':[58+i*504,295],'size':27,'width':460}for i,t in enumerate([la,lb])]+
      [{'text':text,'xy':[58,835],'size':31},{'text':limit,'xy':[58,1040],'size':28}]}
    if footer:card['footer']=footer
    return card
def assertion(r,key,value):return {'path':f'research/experiments/{r}/outcome.json','keys':[key],'value':value}
def save(number,title,folder,body,threads,cards,sources,assertions):
    title=title.replace('_','，')
    post=f'P{number:03}';base=PUB/f'POSE-MOTION-{post}';base.mkdir(exist_ok=False)
    facebook=f'【{THEME}】\n\n{title}\n\n'+body.strip()+'\n\n'+TAGS
    threads=[f'1/3 【{THEME}】\n\n{title}\n\n'+threads[0],'2/3 '+threads[1],'3/3 '+threads[2]]
    all_sources=set(sources)|{'@repo/tools/build_pose_story.py','research/publications/POSE-R001-P001/build.py',Path(__file__).relative_to(APP).as_posix()}
    all_sources.update(image['path']for c in cards for image in c['images'])
    def resolve(p):return ROOT/p[6:]if p.startswith('@repo/')else APP/p
    story={'post_id':post,'number':number,'theme':THEME,'title':title,'folder':post+'_'+folder,'status':'draft','footer':'真實 AI 研究圖｜作者尚未驗收',
      'facebook':facebook,'threads':threads,'cards':cards,'counts':{'facebook_characters':len(facebook),'threads_characters':[len(t)for t in threads],'new_image_calls_for_cards':0},
      'assertions':assertions,'sources':[{'path':p,'sha256':hashlib.sha256(resolve(p).read_bytes()).hexdigest()}for p in sorted(all_sources)]}
    (base/'story.json').open('x',encoding='utf-8').write(json.dumps(story,ensure_ascii=False,indent=2)+'\n')
    (base/'EDITORIAL.md').open('x',encoding='utf-8').write(f'''# {post} 寫作與審查交接

2026-12-07｜新公開技術日誌草稿；未發布，作者尚未驗收。主要讀者為使用AI製作2D角色動畫的開發者。中心為「{title}」，不和其他篇重複覆蓋統計。

Codex從既有實測整理文圖，原Luna提供所用原始人物，原Astra結果紀錄作可見判讀來源；本篇新文字／六卡另待原Astra獨立覆核。每卡是實際來源圖的明示排版，沒有新模型圖、補手或改人物。資料圖、alpha1及未知掌指／承重照原強度表達；沒有新作者反應、一般成功率或新模型比較。固定hashtags沿原系列。

assertions和sources在story；數據重讀並驗hash。敘事為案例解釋／可見對照，非發文準備檢查表。不可觀測／report-only限制在各篇公開文中，原文與配圖只有一TXT六PNG同層。沒有影片或reel，遵循作者本系列固定檔案集。來源非第三方，權利沿既有AI研究素材；作者決定公開，未代發。

重建：python -B -X utf8 tools/build_pose_story.py --story {str((base/'story.json').relative_to(ROOT)).replace(chr(92),'/')} --write。移址後既有文稿也可用同入口不帶--write逐位元檢查。不能改來源以追認觀察。\n''')
    subprocess.run([sys.executable,'-B','-X','utf8',str(ROOT/'tools/build_pose_story.py'),'--story',str(base/'story.json'),'--write'],cwd=ROOT,check=True)

dash=lambda d,n:frame('R024','dash',d,n)
cast=lambda d,n:frame('R025','cast',d,n)
save(13,'衝刺不是把跑步播快一點','衝刺不是把跑步播快一點', '''做完移動的試圖後，衝刺還需要單獨看。跑步要有左右腳交替的循環；衝刺則要能讀出蓄力、蹬出、伸展、煞停、回站。如果只把跑步縮短播放時間，動作的起落和停止仍然不會出現。

這批由原Luna產出完整人物，Codex依同一套3D相位切格，Astra再逐方向看可見的身體和武器。東向五個相位已可分辨，西南向也看得到蹬出後伸展，再把前腳收回煞停。每格的人物都保留在完整畫布，沒有逐格重新置中。

五格也不是各播一樣久。這批依序停100、65、80、95、120毫秒，共460毫秒，播放一次後停在回站。中段較快，末端多留一些時間，讓診斷時能分清是在衝刺途中，還是已經停下。

動勢出來了，定位卻還沒有全部解決。西北向第三格到第四格的可見靴底上提約21像素；東向第五格也比第一格高。這些都保留審查，不靠每格補位消掉。3D相位正確，也不能直接當作生成角色的承重正確。

八方向各有一張回圖，共40個來源格、八段診斷。可見方向與持劍關係有Astra的支持，腳底接合和遊戲尺寸下的自然度仍待驗，作者尚未驗收。這段研究留下的重點是先把動作主題分清，再看播放節奏和定位，不能只改速度。''',[
 'Codex整理3D相位、原Luna產人物、Astra覆核。跑步是交替循環，衝刺要能分出蓄力、蹬出、伸展、煞停、回站，不能只縮短播放時間；這批仍是待驗收診斷。',
 '五格依序100、65、80、95、120ms，共460ms，單次停在回站。東向與西南向的動勢可辨，但沒有逐格置中來讓定位看似穩定。',
 '八方向共8次回圖、40來源格。西北向第三到第四格的可見靴底上提約21px，仍保留審查；3D相位不等於生成角色承重正確，作者尚未驗收。 #精靈圖'],[
 pair('衝刺不是把跑步播快一點',dash('E',1),dash('E',3),'蓄力／東向','伸展／東向','先壓低身體，再把動勢送出去；它需要自己的動作相位。','原Luna人物、Codex切格、Astra可見判讀；作者尚未驗收。'),
 pair('蹬出與伸展要分清楚',dash('SW',2),dash('SW',3),'第二格／蹬出','第三格／伸展','同一西南角度，接連姿勢表達的是短促衝刺，不是重複站姿。','隱藏掌指、真實握力與腳部承重沒有從輪廓推成通過。'),
 pair('向前之後，還需要能停下',dash('SW',3),dash('SW',4),'伸展','煞停','起動和停止一起看，前腳收勢也是動作的一部分。','西南方向可見持劍與空手分工支持，作者尚未驗收。'),
 pair('第五格要讀得到回站',dash('E',4),dash('E',5),'第四格／煞停','第五格／回站','這一批播放460ms一次，末段有120ms，停在回站。','可辨回站不表示兩端定位已完全接好；東向仍待查。'),
 pair('後斜角，也要看中途的接合',dash('NW',3),dash('NW',4),'西北／伸展','西北／煞停','第三到第四格可見靴底上提約21px，保留審查。','不逐格挪腳修平，也不把固定地線當承重真值。'),
 pair('八向有圖，仍各有待驗項目',dash('N',3),dash('S',3),'正背／中段','正面／中段','八次回圖、40來源格；各460ms單次，是診斷覆蓋。','前後側腳的相位偏差、接合與主觀自然度仍分開列。')],
 ['research/experiments/R024/outcome.json','research/experiments/R024/reviews/astra-eight-views-A01.md','research/experiments/R024/attempts/POSE-R024-DASH-NW-A01/inputs.json'],
 [assertion('R024','actual_image_calls',8),assertion('R024','native_sources',40),assertion('R024','duration_each_ms',460)])

save(14,'施法時空手抬起_持劍手還在嗎','施法時空手抬起_持劍手還在嗎', '''白髮劍士要施法，這次先不加光球、粒子或魔法陣。畫面要先看得清楚：左手是施法的空手，右手仍拿著劍。如果靠特效遮住掌和手臂，就很難知道動作本身有沒有成立。

這批原Luna的完整人物沿六個相位生成，Codex切格保留來源，Astra覆核可見連接。西南向可以看到空手先收近胸前，再向左前伸出施放；另一側低位護手與劍刃仍在。東南向則保留朝右前的臉胸，近側低位持劍，另一臂抬掌，沒有觀察到中途換手。

同一動作轉到背面，能看到的部位會不一樣。背面左空手落在畫面左邊、右劍在畫面右邊；左後斜角的持劍手有些被身體遮住。不能為了證明劍還拿著，就要求它穿到身體前面露出整個握柄。

六格依序100、130、180、90、120、140毫秒，共760毫秒，播放一次。聚集到伸展的相位要分得出來，但這不是握力或每根手指已驗證的意思。看不到、看不清的地方，仍照實保留。

八向已有診斷，東南與西南的人物尺度還不同；各自連播可讀，也不能直接當轉向已經接好。這篇只整理沒有特效遮掩時的手臂分工與動作相位，作者尚未驗收這批動畫。''',[
 '原Luna產完整人物，Codex切格，Astra覆核。先不加特效，確認左空手施法、右手仍持劍；這批是待驗收的六相位診斷。',
 '西南向空手先收胸，再往左前施放，另一側低位護手與刃仍可追。轉到背面或後斜角，遮住的握柄不能為了檢查而穿到身體前面。',
 '八向共48來源格；每向6格、760ms單次。可見分工有支持，細指序與握力仍看不清，跨向尺度也待改善，作者尚未驗收。 #精靈圖'],[
 pair('先拿掉特效，看清雙手分工',cast('SW',3),cast('SW',4),'空手收胸','空手伸展施放','左空手完成動作，另一側低位劍仍保留；先看人物本身。','沒有新增光球、粒子或魔法陣遮住手部。'),
 pair('東南的持劍臂要留在同一側',cast('SE',1),cast('SE',4),'準備','伸展','臉胸朝右前，低位持劍與抬掌的兩臂分工可見。','未觀察到中途換手，不代表細指或握力已認證。'),
 pair('背面，畫面左右另讀',cast('N',3),cast('N',4),'正背／聚集','正背／施放','背向鏡頭時，空手與劍分在畫面左右，跟正面不能照搬。','仍以解剖持有關係與可見連接判讀，不靠鏡像交換。'),
 pair('後斜角不要求握柄全露出',cast('NW',3),cast('NW',4),'西北／收近','西北／伸出','遠側右護手留在髖旁，近側空手從胸前伸出，遮擋按視角保留。','看不清的掌指維持未知，不為了檢查搬到身體前。'),
 pair('施放之後，也要有收勢',cast('SW',4),cast('SW',6),'伸展施放','回收收勢','六格共760ms，單次播放留住準備到回收的順序。','這裡是角色動作診斷，魔法特效另做。'),
 pair('能播完，跨方向仍可能變大',cast('SE',4),cast('SW',4),'東南／同相位','西南／同相位','各段可讀，兩向的頭身尺度仍不同，要另外改善。','八向可檢視不等於跨向接合或作者驗收通過。')],
 ['research/experiments/R025/outcome.json','research/experiments/R025/reviews/astra-eight-views-A01.md'],
 [assertion('R025','actual_image_calls',8),assertion('R025','native_sources',48),assertion('R025','duration_each_ms',760)])

save(15,'圖上最低的點_不一定是鞋底','圖上最低的點_不一定是鞋底', '''檢查動畫有沒有滑腳，很容易先找每張圖最下面的實色點。但這個角色手上拿劍，最低點也可能是劍尖。量到輪廓變高，不能立刻說腳向上滑了同樣距離。

這批衝刺圖有一個直接的例子。原Luna畫的東北向第三格到第四格，最低全輪廓從383到361，看起來少了22像素；Astra覆核指出，第四格最下面的是刀尖。這個數字描述的是人物加武器的整個輪廓，不能冒充鞋底位移。

西北向是另一種情況：可見靴底第三格約400、第四格約379，確實有約21像素的上提，需要保留接合審查。兩組數字很接近，但量的東西不同，不能放在同一欄就當成同一種錯。

固定地面基準仍然有用，它讓每格在同一畫布、同一根點下比較；但3D投影的兩腳可能前後站位，也可能有抬腳或收身。地線不是人體承重的證據，更不是要求兩隻鞋每格都貼在同一水平線。

Codex保留原圖和量測，沒有把每格重新置中；原Luna的實際人物與Astra的可見判讀也分開記。接下來判斷定位時，得先說清楚量的是劍尖、鞋底，還是整體輪廓，再回到動作相位看這個變化是否合理。實際承重與主觀一倍速觀感仍待驗，作者尚未驗收。''',[
 'Codex整理定位檢查，原Luna人物交由Astra覆核。找整張圖最低的實色點，不一定找得到鞋底；拿劍角色的最低點可能是刀尖，這批仍待驗收。',
 '衝刺東北向第三到第四格，最低全輪廓383→361，但第四格最低的是刀尖，不能叫22px滑腳。西北向量到可見靴底400→379，才是約21px的靴部接合問題。',
 '固定地線幫忙對照共同畫布，不能代替承重證據。先標清楚量的是哪個部件，再判動作是否合理；沒有逐格挪腳來消掉差異，作者尚未驗收。 #精靈圖'],[
 pair('圖上最低的點，不一定是鞋底',dash('NE',3),dash('NE',4),'東北／第三格','東北／第四格','全輪廓最低點383→361，第四格最低部件是刀尖。','不能將22px輪廓差稱作22px滑腳。'),
 pair('劍會隨動作改變最低點',dash('E',3),dash('E',5),'伸展','回站','低位持劍時，人物加武器的包圍範圍不是腳部接觸範圍。','這裡只展示實際回圖，不從輪廓填入不可見踝點。'),
 pair('量到鞋底，才談靴部接合',dash('NW',3),dash('NW',4),'西北／靴底約400','西北／靴底約379','這裡可見靴底上提約21px，保留定位審查。','它與東北的22px輪廓差，不是同一個量測對象。'),
 pair('前後站位，兩腳不必同高',dash('W',4),dash('SW',4),'側面煞停','斜面煞停','地面基準固定，腳的投影仍會受前後站位與相位影響。','固定根點不是碰撞地形，也不是實際承重真值。'),
 pair('回收抬腳，仍要回到相位看',dash('S',3),dash('S',4),'正面／伸展','正面／煞停','先說清楚量的是什麼，再決定這個變化是動作還是漂移。','不把整格重新置中，避免連合理的姿勢變化一起抹掉。'),
 pair('共同畫布保留問題讓人看',dash('NW',4),dash('NW',5),'煞停','回站','原圖、固定畫布與原始判讀保留，接點仍需要改善。','承重、掌指和主觀一倍速觀感仍未認證。')],
 ['research/experiments/R024/outcome.json','research/experiments/R024/reviews/astra-eight-views-A01.md'],
 [{'path':'research/experiments/R024/outcome.json','keys':['ai_visible_findings','NE'],'contains':'不能稱22px滑腳'},{'path':'research/experiments/R024/outcome.json','keys':['ai_visible_findings','NW'],'contains':'21px保留REVIEW'}])

cards=[
 pair('程式說有邊緣，代表人物畫壞了嗎？',dash('S',1),dash('S',3),'正面／第一格','正面／第三格','這兩格被程式標記matte；三種底色覆核未見成片背景。','原警示不刪，也不把AI覆核當作者驗收。'),
 pair('先在不同底色重看同一格','research/experiments/R024/checks/dash/S/light-atlas.png','research/experiments/R024/checks/dash/S/dark-atlas.png','淺底／同原圖窗','深底／同原圖窗','相同來源換底色，檢查邊緣是否真的帶著背景或亮邊。','這是診斷展示裁窗，不改原始RGBA或產生另一個模型樣本。'),
 pair('alpha很小，也不等於零',dash('S',2),'research/experiments/R024/exports/dash/S/native-cells/UNUSED06.png','實際人物格','未用格／保留原像素','八張衝刺圖共有32個未用窗，最大alpha仍有1。','看似空白與所有像素alpha=0，必須分開記。'),
 pair('旗標有分母，不能直接當壞圖數',dash('N',2),dash('NE',2),'正背／來源格','後斜／來源格','160次模式檢查，39個fringe與2個matte旗標。','同一格可被多種模式標記，不能把旗標數當獨立失敗呼叫。'),
 pair('原圖保留，再判讀可見問題',dash('SW',3),dash('NW',3),'西南／伸展','西北／伸展','沒有為了讓程式綠燈而修掉原圖，問題與未知仍可追。','邊緣、相位、持劍與定位是不同的審查項目。'),
 pair('通過一項檢查，也不等於全身正確',dash('E',4),dash('W',4),'東向／煞停','西向／煞停','邊緣旗標提供線索，關節、遮擋與腳底接合還要另看。','這批是AI研究診斷，作者尚未驗收。')]
cards[1]['images'][0]['display_crop']=[0,0,418,418];cards[1]['images'][1]['display_crop']=[0,0,418,418]
save(16,'程式說有邊緣_代表人物畫壞了嗎','程式說有邊緣_代表人物畫壞了嗎', '''透明人物回來之後，程式會檢查裁邊、散點、背景殘留與邊緣。但有旗標要怎麼處理？不能直接把它當成壞圖，也不能因為肉眼第一眼沒看到，就把警示刪掉。

這批衝刺八向共有40個來源格，每格跑四種模式，合計160次檢查，留下39個fringe和2個matte旗標。這是檢查次數與警示次數，不是41張獨立模型失敗圖；同一格可能被不同模式重複標記。

正面第一格與第三格的matte警示，Astra在淺、深、青底下重看，未見成片背景。這項觀察有留下來，原來的程式警示和RGBA也保留。它能支持的是這次可見覆核，不能推成所有背景殘留問題都只是誤報。

另一個細節在未用窗。八張圖共有32個未用窗，最大alpha仍有1，視覺上幾乎空白，也不等於每個像素都是完全透明。若後續要清理，那會是另一個有配方、有前後比較的處理；這批原圖沒有先被清掉再拿去檢查。

原Luna負責人物回圖，Codex保留切格與原始檢查，Astra判讀可見現象。各項結論分開後，才知道是需要修圖、調整檢查門檻，還是先把看不清楚的地方留下來。腳底接合、相位與細指仍有自己的問題，這批動畫也仍待作者驗收。''',[
 '原Luna人物回圖後，Codex保留程式檢查，Astra再看三種底色。邊緣旗標是待判讀線索，不是直接等於模型畫壞；這批動畫仍待作者驗收。',
 '40來源格×4模式=160次檢查，留下39個fringe與2個matte旗標。正面兩格的matte在三底未見成片背景，原警示和RGBA照樣保留，不推成一般誤報率。',
 '32個未用窗最大alpha仍有1，看似空白不等於全透明。原圖未先清理，若要修邊需另記配方與前後比較；程式、AI覆核、作者接受分開。 #精靈圖'],cards,
 ['research/experiments/R024/outcome.json','research/experiments/R024/reviews/astra-eight-views-A01.md'],
 [assertion('R024','checker_invocations',160),assertion('R024','fringe_flags',39),assertion('R024','matte_flags',2),assertion('R024','unused_cells',32),assertion('R024','unused_max_alpha',1)])

r39='research/experiments/R039';correct=lambda n:r39+f'/inspection/move/E/A02/F{n:02}-guide.png';wrong=r39+'/exports/move/E/native-cells/F01-guide.png'
save(17,'借用前四格_底稿也要跟著來源走','借用前四格_底稿也要跟著來源走', '''跑步兩張圖接續的研究裡，有一版沿用了前四格，只重做後四格。人物來源有保存，檢視器卻出現另一種錯：八格都拿了新後半的尺寸參照來顯示，讓前半的生成上下文被標錯了。

這不是原Luna又畫歪了一次。Astra對回實際送出的參照後，指出前四格的底稿應該來自舊前半，後四格才用新模板。若只看新圖有沒有載入，不會發現這種來源錯配；同一個相位編號，也不代表它一定用了同一張參考。

Codex修正時，按兩個來源各自的有序參照取回四欄，先核對原檔hash，再依當時固定的完整畫布與座標取圖。原先顯示錯的導引和收據沒有覆寫，另留一份更正，檢視器改連到正確的逐格底稿。

前四格和後四格的參照角色也要說清楚。人物實圖提供的是大小與畫法，3D動作圖才是目標相位；拿第一格人物當尺寸參考，不代表第五格就應該照抄第一格的腿。這仍是跑步試驗裡尚未解決的問題。

這次只改檢視用導引，沒有重新產人物。八張人物和動畫的hash保持原值，Astra逐格確認底稿能對回各自提交的參照。後來也補了同來源重新發布的檢查，避免刷新網頁時把已保存的逐格覆核洗回待審。

它留下的教訓是，借用一段動作時，也得帶著那段真正使用過的上下文。人物、底稿、檢查和接受狀態都要追得到各自來源；把檢視器修好，仍不表示跑步的尺度和左右換腳已解決，作者尚未驗收。''',[
 'Codex整理跑步新舊來源時，Astra發現：前四格人物沿用舊圖，檢視器卻全部顯示新後半的參照。這是顯示來源錯配，不是原Luna新增一次產圖失敗。',
 '改成按各半實際提交的參照驗hash、取回對應四欄，另存更正，不覆寫原導引收據。八張人物與動畫完全沒改，也沒有新模型呼叫。',
 '實圖參照管大小與畫法，3D圖管目標相位。底稿追對來源，仍不代表跑步的尺度與換腳問題已解決；這批動畫作者尚未驗收。 #精靈圖'],[
 pair('借用前四格，底稿也要跟著來源走',wrong,correct(1),'原先誤顯示的參照','前半真正使用的參照','人物沿用前半，檢視器不能整段改用新後半的模板。','這兩張是參照圖，不是兩次新增人物生成。'),
 pair('第一格要追到前半的生成上下文',runframe('R039',1),correct(1),'沿用前半人物','前半實際參照','修正底稿來源，人物本身沒有重畫或移位。','前半逐RGBA等於原來源，畫面差異不冒充新模型結果。'),
 pair('第五格有自己的新參照',runframe('R039',5),correct(5),'新後半人物','後半實際參照','實圖模板提供大小與畫法，並不代表要照抄模板的抬腿。','第五格是否完成對側腳接地，仍無法可靠確認。'),
 pair('姿勢與尺寸參照，是不同角色',r39+'/guides/move/E/F05/volume.png',correct(5),'第五相位／3D目標','實圖／大小與畫法','同一格可同時有相位導引及外觀上下文，兩者不互相代替。','3D底稿正確，不代表生成結果所有肢體都已對應。',footer='程式繪製3D導引／既有AI人物參照｜作者尚未驗收'),
 pair('不改人物，仍可修正檢視來源',runframe('R039',4),runframe('R039',5),'原樣保留／第四格','原樣保留／第五格','這次只更正逐格底稿，八張人物格與 APNG 的 hash 都不變。','尺度接點仍有缺陷，沒有因為顯示修好就當動畫通過。'),
 pair('刷新時，既有覆核也要留下',runframe('R039',1),runframe('R039',5),'已有逐格判讀','已有逐格判讀','同來源與同審查版本重播，保留評語、選用狀態與導引更正。','換圖或換審查版本須重新待審，作者接受仍另記。')],
 [r39+'/inspection/move/E/A02/receipt.json',r39+'/reviews/join-astra-A01.md',r39+'/outcome.json',r39+'/inspection/move/E/A02/script-snapshots-A01.json'],
 [{'path':r39+'/inspection/move/E/A02/receipt.json','keys':['image_calls'],'value':0},{'path':r39+'/inspection/move/E/A02/receipt.json','keys':['art_changes'],'value':0}])

subprocess.run([sys.executable,'-B','-X','utf8',str(ROOT/'tools/devlog_series.py'),'--lab','pose'],cwd=ROOT,check=True)
