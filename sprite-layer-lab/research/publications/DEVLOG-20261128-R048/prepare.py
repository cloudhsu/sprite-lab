"""L052: a real failed preflight explains why retained source is not yet usable."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    study=APP/'evidence/experiments/R048';facts=read(study/'outcome.json');counts=facts['counts'];inventory=read(study/'checkpoints/C001/inventory.json')
    for row in inventory['files']:assert sha(study/row['path'])==row['sha256']
    assert counts['image_calls']==0 and counts['representative_controls']==16 and counts['representative_ablation_diagnostics']==12 and counts['not_applicable_cases']==4 and counts['full_direction_policy_candidates']==0
    assert read(study/'reviews/astra-nw-preflight.json')['status']=='REJECTED_NW_EIGHT_PHASE_SOURCE_POLICY'
    series=read(APP/'devlogs/series.json');assert max(int(v['post_id'][1:]) for v in series['entries'])==51
    title='有肩甲來源，為什麼還不能撤圖層？';folder=APP/'devlogs'/('L052_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L052';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    assets=[];font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19)
    def grid(name,source,columns,labels):
        src=Image.open(source).convert('RGBA');dest=Image.new('RGBA',(360*len(columns),800),'#007f7f');d=ImageDraw.Draw(dest)
        for row in range(2):
            for col,original in enumerate(columns):
                # Only replace the diagnostic header; art evidence below it is
                # copied at the same displayed pixel scale, never painted over.
                crop=src.crop((original*360,row*400+40,(original+1)*360,(row+1)*400));dest.alpha_composite(crop,(col*360,row*400+40));d.text((col*360+7,row*400+8),labels[row][col],font=font,fill='white')
        p=BASE/'assets'/name;dest.save(p);assets.append({'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'output':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'operation':'Diagnosticheader relabel only, artcopied atsame displaypixelscale','columns':columns})
    src=study/'diagnostics/NW-F07-failed-prefix-teal.png'
    grid('NW-source-vs-front.png',src,[1,2],[['疊完袖座：舊甲連續','再疊手臂片：銀面被切'],['同一原生局部／原值','同一原生局部／原值']])
    grid('NW-before-front.png',src,[1],[['疊完袖座：舊甲連續'],['同一原生局部／原值']])
    grid('NW-after-front.png',src,[2],[['再疊前側手臂：切入銀面'],['同一原生局部／原值']])
    grid('N-same-direction-two-phases.png',study/'diagnostics/N-F03-F05-source-dependence.png',[0,1],[['北向舉劍：原合成','撤甲後只剩深色袖座'],['北向主斬：原合成','撤甲後仍有舊甲']])
    grid('SE-zero-alpha-flag-loses-cap.png',study/'diagnostics/SE-F03-F05-source-dependence.png',[0,1],[['東南舉劍：原合成','撤新甲診斷'],['東南主斬：原合成','無退縮警示仍失甲']])
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''西北向的原身體圖裡，肩甲明明還在。把多疊的新甲拿掉，看起來可以沿用舊甲；但逐格查到回收動作時，一小片深藍手臂卻切進了銀色甲面。

這輪原本是接著東北向的結果，確認哪些方向也有重複肩甲。Codex固定來源和座標，輸出八方向各兩個代表姿勢；Astra沿原會話獨立看圖。16格裡有12格能關閉指定新甲，另外4格沒有那片獨立甲，保持原配方。本輪沒有請Luna產新圖。

先看到的差異已經不能用方向一刀切。北向舉劍格拿掉新甲，只剩深色袖座；同樣北向的主斬格，身體原圖卻還留著銀灰舊甲。東、東南、南向的代表格則需要新甲，撤掉後會失去可辨的金屬面。

透明度檢查也沒有辦法獨自判斷。東與東南的主斬格，撤甲後都沒有像素從近乎不透明變成近乎透明，但肩頭原來的金屬面已經變成暗布。畫面不透底，部件仍然可能不對。

接著檢查西北向完整七個不同姿勢，原身體層裡都看得到舊甲。真正擋下整段擴展的是第七格：累加到身體、袖座都還連續，再疊上前側手臂分片，藍色尖角才切進舊甲。原本最後加上的新甲，剛好把它遮住。

Astra指出位置後，Codex再查三個原生像素：銀色來自身體層，藍色來自前側手臂；袖座和後側手臂在那些點都是透明。這能確認來源，實際布料的三維前後仍要另查，不能直接把整支手臂挪到甲後面。

所以西北向八格候選先停下，保留原圖、指定撤層對照、累加前綴和失敗原因。已寫好的整段輸出程式沒有執行，也沒有邊看邊修到它通過。原有64格照舊，這輪沒有新增可採用的西北向動畫。

方法因此多了一道門檻：先認出可用部件，再看它經過所有存留圖層之後，是否仍然接得起來。下一輪會只查這一格的甲與手臂分片遮擋，另立對照再動手；我還沒驗收這些人物圖。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n西北向原身體層都有舊甲，卻在第七格出問題。Codex做來源重播，Astra獨立看完整疊序：前側手臂一片藍色尖角切進銀面，最後的新甲原來遮住了它。Luna本輪沒有產圖。',
    '2/3 八方向兩姿勢共16格，12格有指定新甲可關，4格不適用。北向舉劍格需要新甲，主斬格卻還有舊甲；東與東南主斬撤甲時，透明度警示0仍只剩暗布。不透底，不能當成部件正確。',
    '3/3 西北向整段候選先停，保留第七格的原層、撤甲與累加證據，沒有新增完整動畫。方法補上「看完整存留疊序」這一關。下一輪另查甲與手臂分片的遮擋，原64格保留；我還沒驗收人物圖。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_FAILED_PREFLIGHT_SOURCE_DIAGNOSTIC'}
    s={'number':52,'post_id':'L052','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'原圖層有甲，組合後仍可能被別層切壞。','change':'保留來源之外，逐相位檢查完整存留疊序。','remaining':'西北向八格候選未輸出，原有版本保留；作者尚未驗收。','problem_remaining':'不透底不等於有甲，同方向也要逐格看。','steps':[['先認部件','銀甲、暗布分清楚；只撤指定來源。'],['再看完整疊序','身體→袖座→手臂片，找切角何時出現。'],['失敗就留證據','停止整段候選，新契約才比較遮擋修正。']],'lesson':['有來源，還要組起來可用。','透明度不能認部件身份。','預審擋下，照實留下失敗。'],'evidence':[asset('N-same-direction-two-phases.png')],'problem_evidence_caption':'北向真實對照：舉劍撤甲後只剩袖座，主斬撤甲卻仍有舊甲。不能只按方向判定。','cover_evidence':asset('NW-source-vs-front.png'),'cover_caption':'西北回收格：左邊疊完袖座，右邊再加手臂片。藍色切角只在後一步出現。','cover_kind':'真實來源診斷／整段候選停止','pair_evidence':[asset('NW-before-front.png'),asset('NW-after-front.png')],'pair_labels':['袖座之後：甲緣連續','再疊手臂片：銀面被切'],'comparison_caption':'相同原生視窗，原像素與座標不動。此處只追來源，布料三維深度仍待另查。','flow_evidence':asset('SE-zero-alpha-flag-loses-cap.png'),'flow_caption':'東南主斬撤甲後仍不透底，但已失去甲面；警示0不能替代看圖。','result_rows':[['代表對照','16控制／12撤層／4不適用。'],['阻擋位置','西北第7格，前側手臂片切甲。'],['實際輸出','保留診斷，整段候選未輸出。'],['品質／接受','原人物問題保留；作者未驗收。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[study/n for n in ['contracts/trial-v1.json','contracts/AD001-failed-preflight-evidence.json','inputs/source-index.json','outcome.json','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','reviews/astra-exploration.json','reviews/astra-final.json','reviews/astra-nw-preflight.json','reviews/astra-package.json','checks/representative.json','checks/failed-preflight.json','checks/native-front-intrusion.json','checks/replay.json','checks/unit-tests.json','checks/viewer-browser.json','checkpoints/C001/inventory.json']]
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'observed':counts,'claims':'Sourceexists vs usable aftercomplete survivingorder; failedpreflight notnewanimation','limitations':['No newly adoptedNWart or fullNWsequence','Threepointsourceattribution notreal3Ddepth','16representatives and64topology not64anatomypasses','OwnerNOT_REVIEWED distinct fromunobservedlive1xquality','No money/time/successrate claim fromzeroimagecalls'],'roles':facts['roles'],'voice_basis':'Existing series connecteddevelopment story andunchanged ownerhashtags','reel':'NOT_REQUESTED; userrequiresoneTXT+sixPNG publicset','new_illustration_calls':0,'publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST'}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assets,'new_illustration_calls':0,'concept_art':False})
    old=BASE.parent/'DEVLOG-20261128-R047';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L052_PREPARED','sources':len(sources),'new_image_calls':0}))

if __name__=='__main__':main()
