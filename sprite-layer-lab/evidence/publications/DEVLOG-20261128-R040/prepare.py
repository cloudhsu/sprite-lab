"""L046 uses actual read-only width evidence; no generated illustration."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(path,v):
    with path.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    research=APP/'evidence/experiments/R040';assert read(research/'outcome.json')['image_calls']==0
    series=read(APP/'devlogs/series.json');assert max(int(p['post_id'][1:]) for p in series['entries'])==45
    title='刀身變細，不能只怪透視';folder=APP/'devlogs'/('L046_'+title);folder.mkdir();metadata=APP/'evidence/publications/LAYER-SERIES/posts/L046';metadata.mkdir()
    for name in ['assets','checks','reviews']:(BASE/name).mkdir()
    assets=[]
    for name in ['component-three-sections.png','final-three-sections.png','mesh-three-sections.png','F02-planned-support-crop.png']:
        src=research/'previews'/name;dst=BASE/'assets'/name;shutil.copyfile(src,dst);assets.append({'source':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'copy':dst.relative_to(ROOT).as_posix(),'copy_sha256':sha(dst)})
    theme=series['theme'];heading='【'+theme+'】'
    facebook=heading+'\n\n'+title+'\n\n'+'''上一輪把刀身內部換成新材質，邊界保住了，明暗接縫卻沒過。原圖留下後，還有一個問題要先查：舉劍那格看起來比較細，會不會只是正常透視？

這輪沒有產新圖，也沒有把刀拉寬。我們拿原本三格、完整持劍部件和當時的3D相機來比較。Codex負責量測與來源紀錄，Astra先確認哪裡真的是刀身，再覆核結果。

量法先固定。從可見刃根到刃尖，取35%、50%、65%三個位置，沿著垂直刀身的方向找兩側邊。斜著的刀不能直接量畫面左右寬度，3D也要保留刀身厚度，不能只拿一個平面的傾斜角來算。

部件圖和整張人物分開看。部件搜尋區只有刀身，就能量完整外緣；人物成圖附近有白髮，如果髮絲黏上刀邊，那一側就先記未知。不能看到一整段不透明輪廓，便把它全算成刀寬。

結果有了。以中點、alpha門檻128為例，三格部件約寬23.65、14.18、19.34像素。同相機的3D網格則約12.54、13.60、11.04像素，都是原生1254畫布的單位。

中間的舉劍格，在網格裡最寬，實圖卻最窄。前後兩格的相對次序沒有變。另兩個截面和alpha門檻64、192也呈現相同排序；根尖的有限擾動有逐組保存，沒有挑出最接近預期的一條。

所以，這三格的量測落差，不能只靠既定相機投影解釋。

但這也不表示中間那格就該補寬。實圖外緣包含墨線和抗鋸齒，網格只有幾何邊；可見刃根和網格根部的定義也有差異。這些數字還分不出刀身轉角、畫風或實際尺寸，各自造成了多少影響。3D是比較依據，還不是唯一美術標準。

程式的131個標準測試通過，包含斜刀、側面厚度、搜尋窗截斷和單側黏髮。那是在驗證量法，沒有讓人物自動過關。每條路徑各2,187筆，是同三格不同參數的截線設定，也不能算成幾千張成功圖。

下一步先比較同一舉劍姿勢的新舊武器來源，查這個落差是否早就存在，再選要介入的來源。原人物這輪完全沒改，完整八方向與使用者美術接受也還沒完成。
'''.strip()+'\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads=['1/3 '+heading+'\n\n'+title+'\n\n上一輪材質退回後，先查舉劍格變細是否正常投影。這輪零產圖、原人物未改。Codex固定三格與相機，Astra先確認部件搜尋區只有刀身。沿刀身垂直方向量三個中段截面，完整部件和可能黏到白髮的人物成圖分開。',
    '2/3 中點、alpha128：三格部件約23.65／14.18／19.34px，同相機網格約12.54／13.60／11.04px（原生1254畫布）。舉劍格在網格最寬、實圖最窄；另兩格相對次序沒變。三個截面、三alpha的排序一致，有限端點擾動也保留。投影單獨不足解釋，但還不能指定哪格補寬或削窄。',
    '3/3 墨線、抗鋸齒和刃根定義都與網格不同，3D還不是唯一美術標準。131測試驗量法，不是人物合格；每路2,187筆是同三格的參數設定，不是獨立成功圖。髮絲黏邊留下未知。下一步先比同姿勢新舊武器來源，原圖照留，完整八方向仍未完成。 #精靈圖']
    assert all(len(v)<420 for v in threads)
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    def asset(name):return {'path':(BASE/'assets'/name).relative_to(APP).as_posix(),'kind':'ACTUAL_MEASUREMENT_OVERLAY'}
    story={'number':46,'post_id':'L046','lab_id':'layer','series_theme':theme,'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],
    'problem':'舉劍格看起來最細，能只用透視解釋嗎？','change':'先量完整部件與原相機網格，不急著改刀身。','remaining':'投影不足解釋排序；仍未定位尺寸、轉角或畫風原因。','problem_remaining':'量法通過不等於美術通過；原人物未改。',
    'steps':[['先確認截線身份','只有刀身的完整部件；人物黏髮側另記未知。'],['保留厚度與誤差','同相機3D三角形截面；三alpha、81組端點設定。'],['比較後才選來源','F03投影最寬、實圖最窄，尚不指定補寬哪格。']],
    'lesson':['看起來變細，先分開輪廓與投影。','可重算的數值，仍有語意與風格限制。','先比同姿勢來源，再決定怎麼改。'],
    'evidence':[asset('final-three-sections.png')],'problem_evidence_caption':'真實三格成圖截線；固定原生裁窗、同為3倍顯示，未縮放人物。',
    'cover_evidence':asset('component-three-sections.png'),'cover_caption':'真實完整部件的中段裁窗／青線為截線；非新產人物。','cover_kind':'研究量測疊圖／原人物未改',
    'pair_evidence':[asset('component-three-sections.png'),asset('mesh-three-sections.png')],'pair_labels':['實圖部件／含墨線與AA','既定3D／只含幾何外緣'],
    'comparison_caption':'中點α128部件23.65／14.18／19.34px；網格12.54／13.60／11.04px。各自根尖語意不同，不當絕對美術標準。',
    'flow_evidence':asset('F02-planned-support-crop.png'),'flow_caption':'事前固定搜尋框與截線，不依數值重新調點。採樣步長不代表輪廓精度。',
    'result_rows':[['中點名目寬度','舉劍格：網格最寬，部件最窄。'],['數值設定','每路2,187截線；非獨立候選或成功率。'],['檢查與未知','131測試驗量法；黏髮側保留未知。'],['目前去留','原人物未改；零產圖，完整八方向待做。']]}
    save(metadata/'post.json',story);save(BASE/'stories.json',{'id':BASE.name,'series_theme':theme,'stories':[story]})
    names=['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','reviews/astra-method-before-data.json','reviews/astra-search-regions.json','reviews/astra-results.json','measurements/REPORT.md','measurements/summary.csv','measurements/all-profiles.json','checks/replay.json','checks/unittest.json','checks/measurement-execution.json','checks/input-provenance.json']
    sources=[{'path':(research/n).relative_to(ROOT).as_posix(),'sha256':sha(research/n)} for n in names]
    receipt={'status':'DRAFT_PENDING_SIX_CARD_AND_COPY_REVIEW','sources':sources,'audience':'2D遊戲分層素材製作者','observed':'固定三格排序差異，零生成，未改人物','inference':'既定投影單獨不足解釋量測排序','limitations':['alpha輪廓與3D幾何語意不同','81組為有限敏感性非信賴區間','原點估點3–5px','無獨立樣本勝率','無新人物／完整八方向／作者接受'], 'future':'同姿勢舊F03與F03B來源比較，尚未執行','voice_basis':'沿用作者L045口吻及hashtags','roles':{'Codex':'來源固定、量測、程式控制、文件與六卡','Astra':'既有會話事前身份核查、真實量測及結論覆核','Luna':'本輪未呼叫，底層影像模型UNKNOWN'},'publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POSTING','public_layout':'OneTXTplus6PNGflat','illustration_image_calls':0}
    save(BASE/'source-receipt.json',receipt);save(metadata/'sources.json',receipt);save(BASE/'asset-receipt.json',{'assets':assets,'annotation':'Real source measurement overlays; crop windows constant per pose and common3x display, no bbox fit','new_image_calls':0})
    parent=BASE.parent/'DEVLOG-20261128-R038-R039';shutil.copyfile(parent/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((parent/'render-cards.mjs').read_text('utf-8').replace(parent.name,BASE.name).encode())
    print(json.dumps({'status':'L046_PREPARED','source_count':len(sources),'new_image_calls':0}))
if __name__=='__main__':main()
