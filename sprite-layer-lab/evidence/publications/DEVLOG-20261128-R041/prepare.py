"""L047: source-history evidence changes next artistic intervention."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    study=APP/'evidence/experiments/R041';assert read(study/'outcome.json')['image_calls']==0;assert len(read(study/'checkpoints/C001/inventory.json')['files'])==79
    series=read(APP/'devlogs/series.json');assert max(int(s['post_id'][1:]) for s in series['entries'])==46
    title='先別急著修最細的那一格';folder=APP/'devlogs'/('L047_'+title);folder.mkdir();metadata=APP/'evidence/publications/LAYER-SERIES/posts/L047';metadata.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    assets=[]
    for name in ['component-same-window-pair.png','final-same-window-pair.png','A-old-planned-support-crop.png']:
        source=study/'previews'/name;dst=BASE/'assets'/name;shutil.copyfile(source,dst);assets.append({'source':source.relative_to(ROOT).as_posix(),'sha256':sha(source),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'copy_only':True})
    for group in ['A-old','B-current']:
        source=study/'previews'/(group+'-component-measured1254.png');dst=BASE/'assets'/(group+'-same-window.png');Image.open(source).crop((475,175,635,465)).resize((480,870),Image.Resampling.NEAREST).save(dst);assets.append({'source':source.relative_to(ROOT).as_posix(),'sha256':sha(source),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'same_native_window':[475,175,635,465],'display_scale':3,'bbox_fit':False})
    theme=series['theme'];heading='【'+theme+'】'
    facebook=heading+'\n\n'+title+'\n\n'+'''上一輪發現，舉劍那格在實圖最細，在既定3D投影卻最寬。但光看這三格，還不知道落差從哪裡開始。直接把最細那格補寬，可能只是讓它跟著舊問題走。

這次先回頭找同一個預定姿勢的舊來源。

舊版來自完整手臂、手掌和劍的圖集；現行版本用後來的完整武器來源，再接回人物。Codex把父圖集、完整部件、原映射和合成配方一起留下，沒有只抓最後那張人物圖來比。

Astra先從舊圖獨立辨認可見刃根和刃尖，沒有拿新圖座標套上去。兩份來源各沿自己的刀身軸，取35%、50%、65%截面，保留三個alpha門檻及有限端點擾動。搜尋框內先確認只有刀身；成圖與完整部件仍分開檢查。

中點、alpha128的結果，舊來源約寬25.66像素，現行約14.18像素，同一預定姿勢的網格約13.60像素，都是原生1254畫布單位。

如果前後格照舊，舊版三格約是23.65、25.66、19.34像素；換成現行來源後，是23.65、14.18、19.34。舉劍格從最寬變成最窄，確實伴隨來源替換而出現，不只是看動畫時的錯覺。

另外兩個截面和alpha門檻64、192，舊來源也都比較寬，同組有限擾動範圍彼此分開。現行來源的729組設定，則與上一輪封存結果完全一致，沒有為了這次對照重新調點。

但這不是一次只改拆層方式的生成實驗。兩份來源的呼叫、上下文、原生細節和抗鋸齒都不同；同一份3D導引，也不能保證模型畫出完全相同的刀身轉角。因此，不能把這個差距全歸因於「劍分開產」或某一句提示詞。

舊刀外墨線較寬、亮面較柔；現行輪廓較窄，兩個明暗面分得更清楚。後者符合我們暫定的清楚線稿方向，但比較接近網格的數字，仍不等於美術合格。

接下來先保留現行舉劍格作比較，另試前一格的完整可見刀刃：外緣與鋼材明暗一起處理，握手、護手和人物圖層固定。寬度不會硬套舉劍格的14.18像素。這個候選還沒產；外緣和材質一起改，之後也不能把效果只算給其中一項。

還要先解決一個圖層問題：刀身若變窄，空出的舊刀像素應該回到背景或原本的白髮，不能留下雙墨邊，也不能順手把頭髮清掉。

本輪零產圖、原人物未改。直接相關的8個標準測試通過，兩路各1,458筆只是同兩份來源的參數設定，不是獨立成功圖。新舊來源、失敗歷史及下一個試驗理由都已保存；完整八方向和使用者美術接受仍未完成。
'''.strip()+'\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads=['1/3 '+heading+'\n\n'+title+'\n\n同一預定舉劍姿勢，舊來源中點刀寬約25.66px，現行14.18px，網格13.60px（alpha128，原生1254畫布）。前後格相同時，舉劍格從最寬變最窄，伴隨來源替換出現。這輪零產圖，原人物未改。',
    '2/3 Codex保留父圖集、完整部件、映射與配方；Astra先獨立標舊刃根和尖端，再比較三截面、三alpha與有限端點設定。舊來源皆較寬，現行729組也與前輪封存一致。但歷史呼叫、上下文和抗鋸齒不同，不能把差距歸因於拆層或單一句提示詞。數字更近網格，也不等於美術過關。',
    '3/3 下一輪先固定舉劍格，試前一格完整可見刀刃，外緣與明暗一起處理；握手、護手不動，寬度不硬套14.18px。候選還沒產，也要先確認移除舊刀會露出正確背景或白髮，不留雙墨邊。本輪8直接測試通過，每路1,458筆是參數設定，不是成功率。完整八方向仍待做。 #精靈圖']
    assert all(len(v)<420 for v in threads)
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_SOURCE_HISTORY_MEASUREMENT'}
    story={'number':47,'post_id':'L047','lab_id':'layer','series_theme':theme,'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'同一個舉劍姿勢，新舊來源的刀身差在哪？','change':'回到完整父來源對照，再決定下一格改什麼。','remaining':'歷史上下文與AA混雜；下一個整刃候選尚未生成。','problem_remaining':'新來源較窄，但不能直接判哪一格應補寬。',
    'steps':[['舊圖重新標點','Astra獨立標刃根與尖；搜尋框內先確認只有刀身。'],['同規則查兩份來源','各沿自身刃軸取三截面；現行729組與前輪exact。'],['先留原圖再選介入','下一輪試前一格整刃；先查舊刀空出的背景／白髮。']],
    'lesson':['先查差異從哪份來源開始。','同一份導引，不保證同一份生成幾何。','輪廓更近網格，仍不等於美術合格。'],
    'evidence':[asset('final-same-window-pair.png')],'problem_evidence_caption':'兩張實際成圖的同一原生裁窗、同3倍顯示；人物未重新對齊或縮放。','cover_evidence':asset('component-same-window-pair.png'),'cover_caption':'真實新舊部件截線／同裁窗同倍率；不是新產人物。','cover_kind':'歷史來源對照／本輪零產圖',
    'pair_evidence':[asset('A-old-same-window.png'),asset('B-current-same-window.png')],'pair_labels':['舊完整手劍來源','現行完整武器來源'],'comparison_caption':'中點α128：25.66→14.18px；網格13.60px。兩份歷史來源，無法單獨歸因於拆層。',
    'flow_evidence':asset('A-old-planned-support-crop.png'),'flow_caption':'三條青線由上至下65%、50%、35%；先鎖點位與搜尋範圍再量。',
    'result_rows':[['新舊來源','三截面×三alpha，舊來源皆較寬。'],['數值回歸','現行729組，與前輪封存逐項一致。'],['本輪檢查','8項直接測試；每路1,458筆參數設定。'],['去留與下一步','零產圖、原圖未改；整刃候選尚未生成。']]}
    save(metadata/'post.json',story);save(BASE/'stories.json',{'id':BASE.name,'series_theme':theme,'stories':[story]})
    names=['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/proposal-v1.json','contracts/trial-v1.json','reviews/astra-old-landmarks.json','reviews/astra-support.json','reviews/astra-results.json','measurements/REPORT.md','measurements/summary.csv','checks/input-provenance.json','checks/width-controls.json','checks/replay.json','checks/final-validation.json','checkpoints/C001/inventory.json']
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':(study/n).relative_to(ROOT).as_posix(),'sha256':sha(study/n)} for n in names],'observed':'Sameintendedpose oldsourcewider across9sets;B729exact regression;zeroimagecalls','inference':'Source replacement accompanies observedwidthorderingchange, not just fixedcameraprojection','limits':['Historicalcontexts/native detail/AA confounded','Sameguide not samegenerated3Dpose','No artpass threshold or owneracceptance','Finite sensitivity not confidencebounds','Nextcompletevisibleblade trial notrun'],'voice_basis':'Existing authorL046voice andhashtags','roles':{'Codex':'Sources,projectionprofiles,replay,viewer,writingandcards','Astra':'Existing session independentoldpoints,identity/support/results;postreviewpending','Luna':'Notcalledthisround,backingimagemodelUNKNOWN'},'publication':'DRAFT_LOCAL_ONLY','new_illustration_image_calls':0}
    save(BASE/'source-receipt.json',receipt);save(metadata/'sources.json',receipt);save(BASE/'asset-receipt.json',{'assets':assets,'image_calls':0,'actual_sources':True,'crop_policy':'Same160x290nativewindow,3xnearest display, no bboxfit'})
    old=BASE.parent/'DEVLOG-20261128-R040';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf-8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L047_PREPARED','sources':len(names),'new_illustration_calls':0}))
if __name__=='__main__':main()
