"""Document this one SW head-context correction; do not claim a general rate."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def pic(path,box):return {'path':path,'box':box}
def text(t,y,size=30):return {'text':t,'xy':[58,y],'size':size,'width':960}
OLD='evidence/experiments/R006/exports/SW/raw-cells/'
NEW='evidence/experiments/R008/exports/SW/raw-cells/'
HEAD='evidence/experiments/R007/'
story={'post_id':'P004','number':4,'theme':'2D 精靈圖研究｜骨架引導整圖實驗','title':'從SE臉修到SW：先確認頭，再看整段','folder':'P004_從SE臉修到SW_先確認頭再看整段','status':'draft','footer':'AI 生成研究圖｜單次SW改善候選｜作者尚未驗收',
 'counts':{'new_image_calls':2,'head_reference_calls':1,'full_atlas_calls':1,'new_head_references':1,'new_atlases':1,'new_raw_candidate_cells':8,'selected_exposures':8,'selected_source_cells':7,'automatic_retries':0,'new_owner_accepted_cells':0},
 'facebook':'''【2D 精靈圖研究｜骨架引導整圖實驗】

從SE臉修到SW：先確認頭，再看整段

前一篇的SW圖集，劍與跨步都往左，臉卻還在看右。我直接指出：「SW的臉是往SE方向。」這回先縮小到這個問題，保留原圖，另做一輪面向修正。

猜想是：原B雖然提供了可用的角色外觀，它本身是SE方向，模型可能連頭的方向也一起沿用。但這只是待驗假設，還不能把前一張失敗直接歸因到身份參考。

第一步只產頭和短頸。從原B裁出頭部供白髮、藍眼和畫風，再把同一SW相機的3D頭局部放大。臉部前平面朝左，方向箭頭放在輪廓外，避免箭頭擋住鼻尖，或讓我們只因有箭頭就以為頭畫對了。

這張新頭像出來後，Astra先獨立看鼻尖、臉部中線、兩頰和眼睛的可見比例，再看耳、下顎和頸根。它能單靠頭像讀成左前三分之四，也仍可辨為原B的角色，才進下一步。這個門檻只是讓它能當方向參照，沒有把頭像升成已驗收美術。

第二步重新產整張SW動作圖集。三張參考各自分工：原B管服裝和人物比例，原SW的3D圖集管每格姿勢與相機，新頭像管頭部方向。成品仍是模型一次畫出的完整人物，沒有把頭裁下來貼回身體，也沒有鏡像手腳。

這一次F05的鼻線、下顎、前踏和出劍都朝左。F06比較接近正面，但鼻尖仍偏左，沒有重現舊版SE的臉。Astra也逐格看了F01到F04、F07和原生F08，認為左前朝向可辨，頭部大小接近，沒有大肖像被塞進每個身體的外觀。

面向有改善，動作偏差仍在。F04的導引要求刀尖在握手左上，新舊兩版卻都畫成右上；F06的持劍臂也比導引更直、握點更外伸。掌指解剖側別、承重和實際連播的美術接受，仍留著不硬判通過。

還有一個流程不足要記。頭像的原生透明檢查做得太晚，已經拿去當下一輪參考後才跑。matte程式命中了大量近灰白像素；Astra看淺、深、青三底，這些區域沿銀髮的高光和分束延伸，髮間隙會隨底色改變，未確認有固定棋盤殘底。旗標保留，也不能逐點認證全部命中像素。後續會把原生檢查與旗標覆核移到參照准入之前。

這輪是兩次新呼叫：一張方向頭像、一張SW圖集，抽出八個原生候選格。頭像不是第九個sprite格；其他七方向沒有重產，W跨格、N隨揮遮擋等問題也還在。V001保留，V002只換SW，同一網頁能同格左右看。

R006和這次R008用相同格位、要求尺寸與整張生成方式，這次改的是新增頭參照和提示詞的角色分工。不過各只有一張，模型本身的變異也還在，所以結論只限這一次回圖哪些格有改善、哪些仍不對。新頭像、新SW與整段動畫都維持候選，沒有把AI覆核當成作者美術接受。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent''',
 'threads':[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

從SE臉修到SW：先確認頭，再看整段

我指出舊SW臉朝SE後，這回先做SW方向頭像。原B頭裁圖管身份，同相機3D頭管方向。Astra看鼻線、遠近眼頰、耳顎頸都支持左前視角，才讓它成為下一輪參照。''',
'''2/3 再把原B服裝、原SW完整姿勢圖集、新頭像一起提供，重新生成完整人物。沒有貼頭或鏡像手腳。

這一次F05鼻線、踩步、出劍同向左，F06未再回SE。但F04刀角度仍和導引不同，F06臂也較直。面向改善沒有讓其他項目自動通過。''',
'''3/3 共兩次新呼叫：1頭參照＋1圖集，8個新候選格。V002只換SW，其他七向沿V001及其缺陷，原版仍可同格比較。

頭像QC做晚了，matte旗標三底未確認殘底，仍保留；未來先QC再准入參照。同格位同解析度、各一張，只談這次觀察，不推一般成功率，新SW也尚未驗收。 #精靈圖'''],
 'cards':[
 {'title':'從SE臉修到SW，先看同一格','images':[pic(OLD+'F05.png',[58,330,460,630]),pic(NEW+'F05.png',[562,330,460,630])],
  'text':[text('左：V001　右：V002，均為SW/F05',280,28),text('新版鼻線、踏步與出劍同向左側。\n只保留為本次改善候選，沒有宣稱整段全對。',1010,30)]},
 {'title':'頭像本身能辨向，才繼續','images':[pic(HEAD+'guides/B-head-style.png',[58,350,460,570]),pic(HEAD+'attempts/POSE-R007-SW-HEAD-A01/raw.png',[562,350,460,570])],
  'text':[text('左：原B身份裁圖　右：新SW頭部參照',290,27),text('鼻中線向左，兩眼、近頰、耳與頸根同向。\n這裡只比較身份與方向，展示尺寸不是比例量測。',980,29),text('頭像只當參照，不是直接貼合到身體的圖層。',1170,25)]},
 {'title':'把目標視角說清楚','images':[pic(HEAD+'guides/SW-head-orientation.png',[58,315,964,785])],
  'text':[text('同SW相機的3D頭與face-forward投影箭頭。\n箭頭在輪廓外；最終頭像必須自己能辨向。',1130,27)]},
 {'title':'三種參照，生成一整段人物','images':[pic('evidence/experiments/R008/attempts/POSE-R008-SW-ATLAS-A01/raw.png',[58,315,964,780])],
  'text':[text('B管服裝／比例，原guide管姿勢，新頭管方向。\n這是模型重畫的完整圖集，原始檔不修補。',1130,27)]},
 {'title':'臉轉對，刀的角度仍有偏差','images':[pic(NEW+'F04.png',[58,330,460,610]),pic(NEW+'F04-guide.png',[562,330,460,610])],
  'text':[text('左：新SW/F04　右：同相位導引',280,27),text('導引刀尖在握手左上，回圖仍畫右上。\nF06也較直臂／外伸；掌指、承重繼續分列未知。',1000,29)]},
 {'title':'旗標要覆核，檢查也要做在前面','images':[pic(HEAD+'checks/NATIVE-A01/light.png',[58,330,460,610]),pic(HEAD+'checks/NATIVE-A01/dark.png',[562,330,460,610])],
  'text':[text('同一頭像：淺底／深底；另有青底覆核',280,26),text('matte命中164,289近灰白像素，三底未確認殘底。\n旗標保留；這次QC做晚，後續移至參照准入前。',1000,29)]}
 ]}
paths={'evidence/publications/POSE-R001-P001/build.py','evidence/publications/POSE-R003-P002/build.py','evidence/publications/POSE-R008-P004/build.py','evidence/amendments/OWNER-SW-FACING-20261130/feedback.json','evidence/amendments/SW-HEAD-CONTEXT-20261130/assessment-V002.json',HEAD+'outcome.json',HEAD+'WORKFLOW.md',HEAD+'reviews/astra-results.md',HEAD+'reviews/astra-native-flag.md',HEAD+'checks/NATIVE-A01/receipt.json','evidence/experiments/R008/contract.json','evidence/experiments/R008/outcome.json','evidence/experiments/R008/WORKFLOW.md','evidence/experiments/R008/reviews/astra-results.md','evidence/experiments/R008/reviews/astra-preflight.md','evidence/experiments/R008/exports/SW/extraction.json','evidence/experiments/R008/checks/ATLAS-NATIVE-SW-A01/receipt.json'}
for card in story['cards']:
    for image in card.get('images',[]):paths.add(image['path'])
story['sources']=[{'path':p,'sha256':sha(APP/p)}for p in sorted(paths)]
p=BASE/'story.json';assert not p.exists();p.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'post_id':'P004','sources':len(paths),'cards':6,'new_art_calls_for_cards':0}))
