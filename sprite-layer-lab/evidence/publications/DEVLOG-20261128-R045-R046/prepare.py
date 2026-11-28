"""L050: one-frame source cleanup exposes adjacent-frame design inconsistency."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    study=APP/'evidence/experiments/R046';earlier=APP/'evidence/experiments/R045';facts=read(study/'outcome.json');c=facts['counts']
    assert c['image_tool_calls']==0 and c['B_C_changed_RGBA']==0 and c['C_D_changed_alpha_pixels']==1
    assert sha(study/'checkpoints/C001/inventory.json')=='85daf5bb55f797d2c6463e347042784397de41b2dded7a01dda5e04bb66a2f63'
    assert sha(earlier/'checkpoints/C001/inventory.json')=='7fc77c2ea14b2512594e7c1096073a044073bc7472cb9168553b23b155118cfd'
    series=read(APP/'devlogs/series.json');assert max(int(x['post_id'][1:]) for x in series['entries'])==49
    title='一格少了銀邊，前後格卻沒跟上';folder=APP/'devlogs'/('L050_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L050';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    assets=[]
    for src in [earlier/'diagnostics/control-omit-top-source6x.png',study/'previews/four-stage-shoulder6x-teal.png',study/'previews/ordered-shoulders-NE3x-teal.png',study/'previews/wholebody-A-D512-teal.png']:
        dest=BASE/'assets'/src.name;shutil.copyfile(src,dest);assets.append({'source':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'copy_only':True})
    for key in ['A','D']:
        src=study/'composites'/(key+'.png');im=Image.open(src).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);dest=BASE/'assets'/(key+'-same-window6x.png');bg.crop((625,558,725,646)).resize((600,528),Image.Resampling.NEAREST).save(dest);assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'output_sha256':sha(dest),'native_window':[625,558,725,646],'display_scale':6,'bbox_fit':False})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''東北向舉劍這一格，肩甲下面有內外兩道亮銀弧。先前已把它記成風格待檢查，這次先弄清楚：兩道線究竟畫在同一片甲上，還是兩份來源疊出來的？

我們固定原六層，只關掉最上面的新甲。外圈還在，因為BODY保留著較大的舊甲；較小的新甲貼上去，又補了一圈內邊。逐層累加和原生像素都能對上，不能只憑圖層檔名就認定舊甲已清掉。

這輪由Codex做來源核對、拆層和合成，Astra獨立看圖，沒有請Luna重新產圖。關掉冗餘新甲後，袖根和上背在看過的範圍仍連得上，因此接著試原甲能不能獨立控制。

先鎖住能辨認的2,418個銀灰金屬像素，把完整RGBA原值搬到另一層，BODY同位置清空。深色外框、暗折線和混有衣料的邊先留在BODY，所以還不能說整片肩甲都分乾淨了。

這裡分三步看：撤掉新甲，雙銀弧就消失了；把舊甲核心拆出、仍放原層位，全圖RGBA差0；最後才把同一批核心移到袖根前，247個交疊像素因此改變。不能把少一圈銀邊的改善，都算成最後那次改順序的功勞。

取整也留下了一個小差異：原來源alpha沒重畫，改序後最終圖仍有1點從253變254。未取整的透明度相同，逐層以8位元合成，中間取整的順序不同。這點照實保留，沒有再補數值讓結果看起來完全一致。

Astra看三種底色和512全身後，未辨出候選新增的切布、墨線斷口或背景縫。但也沒有認為搬到前面後，比單甲基準更自然。拆層得到的是控制能力，美術效果要另外判。

真正讓這份候選暫緩的，是前後格。

把原版與候選放回同方向的三格對照，保留90、140、65毫秒。看有序靜格時，前一格的內銀圈，到中間格消失，下一格又回來。512全身仍看得出甲面突然變素；肩袖沒斷，服裝設計卻沒接上。

這不是已經實看一倍速、認定它會閃動。我們目前能確認的是三格設計有落差，實際速度的感受仍待目視。因此單格拆層留下，原動畫先不替換。

下一輪會逐格核對整個東北向的肩甲來源，再試一致的單甲政策，不把這格的遮罩直接複製到其他姿勢。原圖、四階段配方、金屬核心遮罩、短動畫和未通過的理由都保留。原有八方向版本照舊，我還沒正式接受這份替換。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n舉劍格的兩道銀弧，分層後確認是較大的BODY舊甲加上較小新甲。關掉頂層就少一圈，接著才試拆原甲。Codex負責核對與合成、Astra覆核，本輪沒有請Luna產圖。',
    '2/3 只搬2,418個可辨金屬像素的完整RGBA，暗線和混邊仍留BODY。原層位重播差0，改到袖根前有247個交疊像素改變；最終alpha另有1點取整差。單格未見新斷口，但不能把撤掉重複新甲的改善，全歸功於搬層。',
    '3/3 放回同方向三格，前後格仍有內銀圈，中格單圈，512有序靜格就看得出紋飾落差。因此保留單格候選，原動畫不替換。一倍速是否閃動仍待目視；下一輪先核整方向的來源政策，不複製這格遮罩。我還沒正式接受。 #精靈圖']
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_SOURCE_PARTITION_AND_ORDERED_FRAME_DIAGNOSTIC'}
    s={'number':50,'post_id':'L050','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'單格只剩一片甲，為什麼還不能替換動畫？','change':'分開來源、拆層與疊序，再看相鄰設計。','remaining':'前後格仍雙圈、中格單圈；序列暫緩，一倍速未知。','problem_remaining':'單格接合可留，跨格紋飾仍有落差。','steps':[['先關頂層查來源','外弧在BODY，內弧來自新甲。'],['原值拆層，再改順序','原位RGBA差0；改序影響另量。'],['放回原來的前後格','中格銀圈消失又出現，暫緩替換。']],'lesson':['撤冗餘來源與改序分開歸因。','完整RGBA搬層，先證明原位重播。','服裝紋飾也要跨格檢查。'],'evidence':[asset('control-omit-top-source6x.png')],'problem_evidence_caption':'真實同窗：上排完整／關頂層，下排新甲單層／BODY舊甲。兩份來源疊出雙弧。','cover_evidence':asset('ordered-shoulders-NE3x-teal.png'),'cover_caption':'真實同方向有序三格：上排原版，下排只改中格；一倍速感知尚未確認。','cover_kind':'真實逐格診斷／暫緩動畫替換','pair_evidence':[asset('A-same-window6x.png'),asset('D-same-window6x.png')],'pair_labels':['原版／兩份甲來源','候選／單甲核心可控'],'comparison_caption':'少一圈的改善已由撤除新甲產生；拆層與順序另驗，不當整套美術通過。','flow_evidence':asset('four-stage-shoulder6x-teal.png'),'flow_caption':'A原雙甲→B單甲→C原位拆層→D改序；B/C圖像相同，配方責任不同。','result_rows':[['來源選擇','撤新甲後，外圈仍屬BODY。'],['原值拆層','2,418點搬移；原位RGBA差0。'],['改變疊序','247點變動，含1點alpha取整差。'],['跨格去留','中格紋飾落差；原動畫不替換。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    sources=[earlier/n for n in ['WORKFLOW.md','outcome.json','checks/native-arc-attribution.json','checks/ablation.json','checkpoints/C001/inventory.json']]+[study/n for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','contracts/verified-metal-core-mask1254.png','checks/composition.json','checks/alpha-order-rounding.json','checks/unit-tests.json','checks/replay.json','reviews/astra-art.json','reviews/astra-preflight.json','contracts/short-sequence-addendum.json','checks/short-sequence.json','checks/viewer-browser.json','checkpoints/C001/inventory.json','composites/B.json','composites/C.json','composites/D.json']]
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in sources],'observed':c,'causal_limits':['R016 previously recordeddoubleedges STYLE REVIEW; newcontribution is measured sourceattribution','2418isverifiedmetalcore, mixedboundary stillBODY; not completecapasset','A_Bremovalsource visualeffect precedes B_Cownership and C_Dorder','247RGBAincludes1alpha253to254, sourceRGBAoriginalvalues preserved','LocalDnotprovedmore natural thanB; sequence withheld fordesign discontinuity','Orderedstills do not establish live1x flicker; owner notaccepted'],'roles':{'Codex':'Source/counterfactuals, originalRGBApartition, standardtests, replay, exactalpha check, viewer, documentation andsocialdraft','Luna':'Existingrole retained; imagecalls0','Astra':'Existing role selection/source/preflight/native3backgrounds andorderedsequence reviews; publicationpending'},'voice_basis':'Designated existing series structure and unchanged ownerhashtags; no claim all prior generated copy ownerauthored','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST','new_illustration_calls':0}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assets,'new_illustration_calls':0,'concept_art':False})
    old=BASE.parent/'DEVLOG-20261128-R044';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L050_PREPARED','sources':len(sources),'image_calls':0}))

if __name__=='__main__':main()
