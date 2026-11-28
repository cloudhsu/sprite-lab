"""L049: raster ownership diagnosis and one bounded local RGB contrast."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))

def save(p,v):
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    study=APP/'evidence/experiments/R044';facts=read(study/'outcome.json');counts=facts['counts']
    assert counts['image_tool_attempts']==0 and counts['changed_final_RGB_pixels']==99
    assert len(read(study/'checkpoints/C001/inventory.json')['files'])==117
    series=read(APP/'devlogs/series.json');assert max(int(x['post_id'][1:]) for x in series['entries'])==48
    title='紫邊在肩甲旁，來源卻在袖座';folder=APP/'devlogs'/('L049_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L049';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    assetrows=[]
    for name in ['diagnostics/source-attribution-8x.png','previews/edge-pair-8x-teal.png','previews/edge-pair-8x-light.png','previews/fullbody-pair-512-teal.png']:
        src=study/name;dest=BASE/'assets'/src.name;shutil.copyfile(src,dest);assetrows.append({'source':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'copy_only':True})
    for group in ['CONTROL','RGB-B']:
        src=study/'composites'/(group+'.png');im=Image.open(src).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);dest=BASE/'assets'/(group+'-same-window8x.png');bg.crop((514,580,574,614)).resize((480,272),Image.Resampling.NEAREST).save(dest)
        assetrows.append({'source':src.relative_to(ROOT).as_posix(),'sha256':sha(src),'copy':dest.relative_to(ROOT).as_posix(),'output_sha256':sha(dest),'fixed_native_window':[514,580,574,614],'display_scale':8,'bbox_fit':False})
    heading='【'+series['theme']+'】';hashtags='#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    facebook=heading+'\n\n'+title+'\n\n'+'''肩甲下面一直有一小段紫邊。我原本準備修肩甲的透明邊緣，先把圖層拆開看，才發現修補對象選錯了。

銀色肩甲移開後，紫帶還在。沿著那幾個點回查，真正有顏色的是底下的袖座；有些點甚至幾乎不透明。如果只檢查接近透明的邊緣像素，就會漏掉最醒目的那一段紫紅。

這輪由Codex核對各層像素、寫程式重組，Astra獨立看圖。沒有請Luna重新產圖，也沒有動已經接得上的肩根。

我們先鎖住一個很小的範圍：99個像素，只改RGB。顏色從同一片袖座內側的深藍布面取，原有透明度、位置、疊圖順序和其他四層全部保留。正常布面與金屬墨線另設保護點，候選只做一份。

結果在淺底、深藍底和青底的放大對照裡，兩段明顯的紫紅色減弱了。程式讀回也是袖座與最終圖各99點RGB改變，透明度和範圍外都是0差。這是同一次修改，不能相加成198個問題。

但右端仍有一小段偏平的灰紫色帶，深藍底也有微紫。最近的取色點被重複用在幾個像素上，原本的陰影可能被抹平；因此還要看有沒有新增色階或墨線缺口。Astra在這次看的條件下未見新斷口，仍只保留局部候選。

縮到512全身觀看，差異其實很小。我們又把原版和候選放回同一組前後格，保留90、140、65毫秒的節奏，播一次停在末格。三格內容與時長可以驗證，動起來是否閃色還不能只靠程式宣布通過；它也不是完整八格攻擊。

這次最有用的改善，是動手前多做了逐層歸因。看見哪裡不順，先查那個像素究竟由哪一層貢獻，再決定修什麼。紫色從原畫、去背還是其他處理來，現在還不知道，先不替它編原因。

原圖層、99點遮罩、取色座標、兩份合成與短動畫都留著。下一步先看短序列的色邊變化，再決定是否值得處理剩下那段；這一格還沒經我正式接受，其他方向也不能套這份遮罩。'''.strip()+'\n\n'+hashtags
    threads=['1/3 '+heading+'\n\n'+title+'\n\n原本想修肩甲的紫邊，移開銀色肩甲才發現紫帶仍在，來源其實是底下袖座；部分像素幾乎不透明。Codex逐層核對和合成，Astra獨立看圖，這輪沒有請Luna重產。',
    '2/3 先鎖99點，只從同一片深藍布面取RGB，透明度、座標、疊序和其他四層不動。三底放大對照的兩段紫紅減弱；程式核對alpha與範圍外0差。右端仍有短灰紫和平色，512全身差異很小，暫留局部候選。',
    '3/3 原版與候選已放回同一組前後格，90／140／65ms播一次。三格內容和時長驗證不等於動起來無閃色，也不是完整八格攻擊。原圖、遮罩、取色表與合成都保留；下一步先看短序列，我還沒正式接受。先查像素來自哪一層，再修那一層。 #精靈圖']
    text=facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n';(folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+text.encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_SOURCE_OR_RGB_CONTRAST_DIAGNOSTIC'}
    s={'number':49,'post_id':'L049','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'銀色肩甲拿掉，下面的紫帶為什麼還在？','change':'先逐層找來源，再只改袖座99點RGB。','remaining':'短灰紫帶仍在，512 全身差異很小；實際播放是否閃色仍待目視。','problem_remaining':'alpha不變，只證明沒有切邊；美術效果要另看。',
      'steps':[['先查來源層','移開頂層，紫帶仍在袖座下弧。'],['鎖99點再動手','同布面取RGB，保護alpha與其他四層。'],['三底與短序列','看殘色、新色階；三格不是完整攻擊。']],
      'lesson':['先核對實際貢獻的圖層。','高alpha像素也可能有可見色邊。','保留輪廓後，仍要檢查新色階。'],
      'evidence':[asset('source-attribution-8x.png')],'problem_evidence_caption':'實際同窗分層：右上移開銀色肩甲，紫帶仍在；下方是袖座與肩甲單層。',
      'cover_evidence':asset('edge-pair-8x-teal.png'),'cover_caption':'同一原生座標窗放大8倍；左原色、右99點RGB候選。','cover_kind':'真實圖層對照／局部候選',
      'pair_evidence':[asset('CONTROL-same-window8x.png'),asset('RGB-B-same-window8x.png')],'pair_labels':['原色／袖座紫帶','99點RGB／仍有殘色'],'comparison_caption':'兩段紫紅減弱；不是全部消失。透明度與輪廓完全保留，不能當整格接受。',
      'flow_evidence':asset('fullbody-pair-512-teal.png'),'flow_caption':'相同512全身尺度，改善很小；肩根與動作沒有改。',
      'result_rows':[['來源定位','主要在袖座，部分近不透明。'],['實際修改','99點RGB；alpha與範圍外0差。'],['局部結果','三底紫紅減弱，仍有灰紫／平色。'],['動作／接受','兩條三格診斷；作者尚未驗收。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[s]})
    names=['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','contracts/target-mask1254.png','contracts/donor-map.json','contracts/short-sequence-addendum.json','diagnostics/source-attribution.json','reviews/astra-source-localization.json','reviews/astra-preflight.json','reviews/astra-art.json','checks/unit-tests.json','checks/composition.json','checks/replay.json','checks/short-sequence.json','checks/viewer-browser.json','composites/CONTROL.json','composites/RGB-B.json','checkpoints/C001/inventory.json']
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':(study/n).relative_to(ROOT).as_posix(),'sha256':sha(study/n)} for n in names],'observed':counts,'causal_limits':['One local RGB candidate in one fixed SE/F03 case, not general pipeline success rate','Unknown origin of originalpurple','Exact alpha and outside mask protect geometry, do not establish aesthetics','Nearest donor fanout may flatten shadow; rightarc remains graypurple','512 effectvery small; live motionnotaccepted; seven APNGfiles only two diagnosticsequences','No newimagecall/model claims; blocked R043 request not retried or altered'], 'roles':facts['roles'],'voice_basis':'Existing designated series style, ownerhashtags retained; no claim allprior prose owner-written','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST','new_illustration_calls':0}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':assetrows,'new_illustration_calls':0,'concept_art':False,'crop_policy':'Same60x34nativewindow 8x, no bbox fit'})
    old=BASE.parent/'DEVLOG-20261128-R042';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L049_PREPARED','sources':len(names),'illustration_calls':0}))

if __name__=='__main__':main()
