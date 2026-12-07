"""L048: actual cleanplate restoration and rejected full-source geometry."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    study=APP/'evidence/experiments/R042';outcome=read(study/'outcome.json');assert outcome['image_calls']==1 and outcome['new_candidate_composites']==0;assert len(read(study/'checkpoints/C001/inventory.json')['files'])==160
    series=read(APP/'devlogs/series.json');assert max(int(v['post_id'][1:]) for v in series['entries'])==47
    title='先看完整刀刃，再談遮擋';folder=APP/'devlogs'/('L048_'+title);folder.mkdir();meta=APP/'evidence/publications/LAYER-SERIES/posts/L048';meta.mkdir()
    for n in ['assets','checks','reviews']:(BASE/n).mkdir()
    rows=[]
    for n in ['full-source-length-pair.png','CLEARED-clearance-reading.png','REINSERTED-clearance-reading.png','SLOT-clearance-reading.png']:
        src=study/'previews'/n;dst=BASE/'assets'/n;shutil.copyfile(src,dst);rows.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'copy_only':True})
    for src,n in [(study/'inputs/F02-original1254.png','original-same-window.png'),(study/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png','raw-full-blade-same-window.png')]:
        im=Image.open(src).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);dst=BASE/'assets'/n;bg.crop((510,315,625,640)).resize((345,975),Image.Resampling.NEAREST).save(dst);rows.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'same_native_crop':[510,315,625,640],'display_scale':3,'bbox_fit':False})
    theme=series['theme'];heading='【'+theme+'】'
    facebook=heading+'\n\n'+title+'\n\n'+'''這次拿到的刀刃，亮銀和冷灰兩面很清楚，外墨線也完整。但它還是退回了：刀尖只偏約2像素，刃根卻比原護手入口低了約82像素。

如果直接用遮罩把下端切掉，再貼到護手後面，畫面可能暫時接得上；完整來源的長度問題卻會被藏起來。分圖層原本就是為了先把完整部件弄合理，再用遮擋表達動作，不能反過來用遮擋替錯誤收尾。

這次試的是整片可見刀刃，外緣和明暗一起重畫。握手、護手與人物圖層固定，原護手上緣有約3像素的混色帶無法分清歸屬，先保留並標未知，不硬清成乾淨邊。

產圖前，Codex先找回原本的圖層。舊人物合成圖已經含有刀身，直接蓋一片新細刃，兩側仍可能留下舊墨邊。把原持劍層移開後，才確認BODY原圖保留了那裡的白髮和透明背景。

我們先做了清底，再把原刀放回。全圖RGBA差異是0。Astra看原生圖和放大同窗，確認舊尖與兩側長墨邊消失、白髮尖回復，護手兩翼和握手也保持連續。這一步改善的是替換底層，還沒有新人物可以驗收。

預審另外抓到一個程式漏洞：模型若回傳較大的原圖，先縮圖再查範圍，某個不透明越界像素可能被最近鄰縮圖丟掉。於是保留第一版程式和封包，改成先查原生全部像素，再查合成座標。全套139項標準測試通過，其中8項直接檢查本輪流程；修正時還沒產圖。

接著，Luna沿用既有會話產圖一次，沒有重抽。原圖是1254×1254 RGBA，有真正透明背景；工具沒有提供底層影像模型名稱。提示詞、四份參照、唯一回傳檔與原圖雜湊都核對後，才進來源檢查。

結果有2,630個顯著alpha像素落在允許區外。這是同一張圖的數值紀錄，不是2,630個人眼缺陷；原生和合成檢查得到同值，也不能算成兩張失敗圖。

Astra再從完整原圖獨立標點：新刀的畫面軸長約279像素，原來約197像素，單位都是原生1254畫布像素。它是一片完整、畫法清楚的刀刃，卻沒有守住這格需要的刃根位置。

整層位移也查過了。對齊根、尖需要的位移不一致，無法只移動整片刀就同時接上兩端。因此沒有把它裁短、縮放或藏入護手；原圖留下，原F02保留，這輪沒有新合成或動畫。

下一輪會只換第四份參照：把重複的局部放大圖改成同畫布、同座標的單刃幾何導引，讓刃根的終止邊更容易讀。其他三份參照、允許區與定位門檻照舊。這個新候選還沒產，效果也還不知道。

這輪留下兩種結果：原圖層可以精確還原被遮住的白髮；新刀刃的完整幾何仍不合用。程式、AI和使用者接受分開記，完整八方向也還沒完成。
'''.strip()+'\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads=['1/3 '+heading+'\n\n'+title+'\n\nLuna一次產出完整刀刃，兩面steel很清楚；Astra看完整來源後卻退回。刀尖只偏約2px，刃根低約82px，畫面軸長279px對原197px（原生1254畫布）。沒有用遮罩裁到護手後面，讓錯長度暫時藏住。',
    '2/3 Codex先找原BODY清底，移除舊刀後白髮能回復；原刀放回，全圖RGBA差0。護手3px混色帶仍保留未知。預審又修了先縮圖會丟掉越界點的漏洞，現先查原圖全部像素。139全套測試通過，其中8項直接檢查本輪；這些都不是人物美術驗收。',
    '3/3 真實原圖有2,630個顯著alpha像素越界，是一張圖的數值，不是幾千個人眼缺陷。整層位移也無法同時對齊根尖，因此未合成。原圖、提示詞、失敗與原圖層都留下。下一輪只換第4參照為同畫布單刃guide，尚未產圖；完整八方向仍待做。 #精靈圖']
    assert all(len(v)<420 for v in threads)
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+(facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n').encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_SOURCE_OR_CLEARANCE_DIAGNOSTIC'}
    s={'number':48,'post_id':'L048','lab_id':'layer','series_theme':theme,'title':title,'folder':folder.relative_to(APP).as_posix(),'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],'problem':'刀尖接近原位，刃根卻低了約82px，怎麼貼？','change':'先還原原圖層，再檢查完整來源，拒絕裁短掩錯。','remaining':'完整刀刃來源退回；3px護手混色仍未知。','problem_remaining':'清底可重播，沒有因此產生可驗收的新人物。',
      'steps':[['原BODY清底／原刀回放','白髮和背景有原層可用，原刀放回RGBA差0。'],['原生圖先檢查','v1漏檢在0call修正；139全套、8直接控制通過。'],['完整來源先判定','尖偏2px、根偏82px；不裁短、不縮放，未套用。']],
      'lesson':['完整來源合理後，再談遮擋。','移除舊部件，先找真正的底層。','兩端一起看；位移救不了這張長刃。'],
      'evidence':[asset('CLEARED-clearance-reading.png')],'problem_evidence_caption':'實際清底診斷：只用原BODY還原白髮，護手與握手保留；不是新合成人物。',
      'cover_evidence':asset('full-source-length-pair.png'),'cover_caption':'左為原人物局部，右為完整模型刀刃來源；同窗同3倍，右圖未套用。','cover_kind':'真實來源對照／未採用候選',
      'pair_evidence':[asset('original-same-window.png'),asset('raw-full-blade-same-window.png')],'pair_labels':['原F02／護手入口','完整新刀刃／來源退回'],
      'comparison_caption':'新畫面軸長約279px，原約197px；根偏82px、尖偏2px。沒有剪到允許區後宣稱貼合。',
      'flow_evidence':asset('REINSERTED-clearance-reading.png'),'flow_caption':'原刀放回全圖差0只驗重播；切分身份另由Astra看圖，混色帶仍未知。',
      'result_rows':[['實際產圖','1call／1raw，0重試；完整來源退回。'],['清底重播','原刀放回RGBA差0；沒有猜補髮絲。'],['來源範圍','2,630像素越界；不是人眼缺陷個數。'],['合成／接受','0新合成、0動畫；作者尚未接受。']]}
    save(meta/'post.json',s);save(BASE/'stories.json',{'id':BASE.name,'series_theme':theme,'stories':[s]})
    names=['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','contracts/interpretation-v2.json','contracts/preflight-v1.json','checks/clearance-proof.json','checks/core-lineage-amendment.json','checks/raw-source-report.json','checks/translation-invariance.json','checks/replay.json','checks/preflight-unit-v2-result.json','reviews/astra-clearance.json','reviews/astra-preflight-v1.json','reviews/astra-preflight.json','reviews/astra-source.json','checkpoints/C001/inventory.json','attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png','composites/F02-no-blade-diagnostic1254.png','composites/F02-original-blade-reinserted1254.png','checks/CANDIDATE-full-artifact-path.json','attempts/R042-SE-F02-VISIBLE-BLADE-A01/selected-execution-evidence.json']
    receipt={'status':'DRAFT_PENDING_SIX_CARD_REVIEW','sources':[{'path':(study/n).relative_to(ROOT).as_posix(),'sha256':sha(study/n)} for n in names],'observed':{'case_count':1,'image_calls':1,'raw_images':1,'source_rejected':1,'clearance_reinsert_RGBAchanges':0,'source_extent_pixels':2630,'preflight_bug_fixed_beforecall':1,'standard_suite':139,'direct_controls':8,'new_composite_frames':0,'new_eightframe_animations':0,'owner_accepted':0},'causal_limits':['Thisrawnative1254, nativefix doesnotcauseitsrejection; nativebugcounterexample separate','Onecombinedcontour/materialintervention, no generalrate','Sourcefinishsupported butgeometryrejected','Rawbaseversusvisibleguardentry notphysical3Dbladeproof','3pxmixedseamidentityUNKNOWN','Newguidecandidate notgenerated'], 'roles':{'Codex':'Originalstackrestore,sourcegates,trace,math,viewer,writing/sixcards','Luna':'Existinggpt-6-luna onecall;exactbackingimagemodelUNKNOWN','Astra':'Existingrole clearance/preflightv1blocked/v2approved, native2Dsourcejudgement;publicationpending'},'voice_basis':'ExistingauthorL047voice andunchangedhashtags','publication':'DRAFT_LOCAL_ONLY_NO_EXTERNAL_POST','new_illustration_calls':0}
    save(BASE/'source-receipt.json',receipt);save(meta/'sources.json',receipt);save(BASE/'asset-receipt.json',{'actual_assets':rows,'conceptual_new_illustration_calls':0,'raw_not_modified':'Only separate diagnosticbackground/crop; originalraw bytes retained','crop_policy':'Same115x325nativewindow nearest3x, no bboxfit'})
    old=BASE.parent/'DEVLOG-20261128-R041';shutil.copyfile(old/'render.html',BASE/'render.html');(BASE/'render-cards.mjs').write_bytes((old/'render-cards.mjs').read_text('utf-8').replace(old.name,BASE.name).encode())
    print(json.dumps({'status':'L048_PREPARED','source_hashes':len(names),'research_image_calls':1,'new_illustration_calls':0}))
if __name__=='__main__':main()
