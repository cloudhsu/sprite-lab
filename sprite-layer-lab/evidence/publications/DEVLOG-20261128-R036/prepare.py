"""L044: actual contact-window generation and the failure seen only after pasting."""
from pathlib import Path
import hashlib
import json
import shutil
from PIL import Image

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    trial=APP/'evidence/experiments/R036';outcome=read(trial/'outcome.json')
    assert read(trial/'checks/final-validation.json')['original_native_calls']==2
    assert read(trial/'contracts/hold-close-receipt.json')['remaining_image_call_budget']==0
    series=read(APP/'devlogs/series.json');assert max(int(s['post_id'][1:]) for s in series['entries'])==43
    title='握劍畫順了，貼回去才看見袖口斷接'
    folder=APP/'devlogs'/('L044_'+title);metadata=APP/'evidence/publications/LAYER-SERIES/posts/L044'
    folder.mkdir();metadata.mkdir()
    for name in ['assets','checks','reviews']:(BASE/name).mkdir()
    crop=(400,288,544,432);assets=[]
    for source,name in [(trial/'inputs/source-whole-hand-front1024.png','old-window.png'),
        (trial/'previews/A-window-replacement-diagnostic1024.png','A-pasted-window.png'),
        (trial/'previews/B-window-replacement-diagnostic1024.png','B-pasted-window.png')]:
        im=Image.open(source).convert('RGBA');bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im)
        dst=BASE/'assets'/name;bg.crop(crop).resize((576,576),Image.Resampling.NEAREST).save(dst)
        assets.append({'source':source.relative_to(ROOT).as_posix(),'source_sha256':sha(source),'output':dst.relative_to(ROOT).as_posix(),
            'output_sha256':sha(dst),'same_canonical_crop':list(crop),'display_scale':4,'bbox_fit':False})
    src=trial/'previews/pre-review-fixed-window-comparison.png';dst=BASE/'assets/actual-window-comparison.png';shutil.copyfile(src,dst)
    assets.append({'source':src.relative_to(ROOT).as_posix(),'source_sha256':sha(src),'output':dst.relative_to(ROOT).as_posix(),'output_sha256':sha(dst),'copy_only':True})
    save(BASE/'asset-receipt.json',{'status':'REAL_GENERATED_WINDOWS_AND_FIXED_COORDINATE_PASTES','assets':assets,'illustration_image_calls':0,
        'yellow_outline':'Fixed replacement window, not an occlusion mask','no_coordinate_fit':True})
    heading='【'+series['theme']+'】'
    facebook=heading+'\n\n'+title+'\n\n'+'''這次兩張新圖的手指都能連續握住劍柄，原本以為終於可以往前走了。貼回原來的手臂後，其中一張卻多出一道深藍袖布，把銀灰護臂切成兩截。

前一輪把手指拆得太細，劍柄沿著遮罩切進指腹。我們這次改成讓整個握持接觸區一起生成，先保住手、柄與護手之間的關係，再看它能不能接回完整部件。

Codex固定同一格、同一組完整臂手與劍，取出96×96的編輯窗。A的主底圖只有臂手，B先把原劍放到同座標。其餘三張參考相同，兩組都看得到原劍，所以這裡比較的是主編輯圖有沒有同位劍，不能說A完全沒看過劍。

Luna沿用原會話，各呼叫一次產圖，沒有重試；Astra先看來源、標可見特徵，再覆核兩張結果。底層影像模型沒有公開，我們把它記為未知。

兩張回圖都是1254×1254，原圖完整保存。Codex照事先固定的映射縮回原視窗，直接替換RGBA四通道。沒有照外框重新塞滿，也沒有挪手、縮劍或羽化邊緣；窗外每個像素都和原基準相同。

單看新圖，兩張都有連續屈指，拇指與柄的遮擋也有可讀依據。但A把深藍袖布畫進窗底，貼回去後，袖布下面卻又接到原本的灰色護臂。這是回到完整上下文才顯露的錯誤，A因此退回。

B的灰色護臂能接回原圖，局部視覺較好，仍然沒有全部通過。四個定位特徵裡，護手左端與柄尾的誤差區間獲得支持，護手右端與袖口仍是未知。

袖口還揭露一個量測限制：來源與新圖的註記半徑，換算後合計已超過固定的3像素容差。沿用這份註記，即使中心完全重合，也無法判為通過。我們保留未知，沒有縮小半徑或反覆標點求過關。這代表資料精度不足，不能直接說圖一定畫錯。

這一格留下的改善，是把連續接觸區一起生成，並把單看原圖和貼回原部件的檢查分開。兩張有連續握持，只有B的前臂材質能接回；每組只有一張，還不能推成普遍成功率。

目前B只保留為局部候選，沒有新增正式人物或動畫。完整臂長、拳內握軸與八方向仍待驗。接下來先用同一組身體和肩甲做全身對照，分清楚共用肩臂的問題，和這個握持窗自己的問題。
'''.strip()+'\n\n#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'
    threads=['1/3 '+heading+'\n\n'+title+'\n\nCodex固定同一格手劍，Luna沿用原會話產兩張接觸窗，各一次、無重試，Astra覆核。A主底只有手，B主底先放同位原劍；其他參考相同，兩組都看得到劍。兩張都有連續握持，貼回原臂後，A卻多出一道深藍袖布，接不上灰色護臂，退回。底層影像模型未公開。',
        '2/3 B的灰色護臂能接回原圖，四個定位特徵卻只有兩項獲得支持，另兩項未知。袖口的來源與候選註記半徑合計，已超過固定3像素容差；沿用這份註記，即使中心完全重合也不能通過。我們保留未知，沒有縮半徑求過關。這是資料精度不足，不代表已證明圖畫錯。',
        '3/3 這次按固定映射把新圖縮回原窗，直接替換RGBA，窗外像素完全保留，沒有挪手或羽化。程式保護了原圖，窗內的袖布仍可能畫錯。B只留局部候選，沒有新正式人物或動畫；兩組各一張不能推廣勝率。下一步才做全身對照，分開找共用肩臂與局部握持窗的缺陷。 #精靈圖']
    assert all(len(t)<=420 for t in threads)
    txt=facebook+'\n\n'+'═'*22+'\nThreads：主文與依序回覆\n'+'═'*22+'\n\n'+'\n\n'.join(threads)+'\n'
    (folder/'發文內容.txt').write_bytes(b'\xef\xbb\xbf'+txt.encode())
    asset=lambda n:{'path':(BASE/'assets'/n).relative_to(APP).as_posix(),'kind':'ACTUAL_RESEARCH_COMPARISON'}
    story={'number':44,'post_id':'L044','lab_id':'layer','series_theme':series['theme'],'title':title,'folder':folder.relative_to(APP).as_posix(),
        'facebook':facebook,'threads':threads,'status':'draft','production':'COPY_READY_IMAGES_PENDING','published_platforms':[],'images':[],
        'concept':'layers','source_job':BASE.relative_to(APP).as_posix(),'publication_authority':series['publication_authority'],
        'problem':'手指握持連續了，局部新增的袖布卻接不上窗外灰色護臂。',
        'change':'同位接觸區一起生成，再原位貼回，檢查上下邊界。',
        'remaining':'B只保留局部候選；兩定位點未知，正式人物與動畫仍0。',
        'problem_remaining':'完整臂手與劍保留，接觸窗是局部場景，不當完整新部件。',
        'steps':[['固定同一格與接觸窗','A主底臂手／B主底同位劍；兩組都能看到原劍。'],['各一次生成並原位回貼','原圖保存，固定映射，直接替換RGBA，窗外逐位保留。'],['先看接續，再讀定位','A新增袖布退回；B局部支持，定位兩項仍未知。']],
        'lesson':['局部畫順，仍要貼回原部件看。','未知保留，不改註記求通過。','兩張局部圖不能代表八方向成功。'],
        'evidence':[asset('A-pasted-window.png')],'problem_evidence_caption':'A的真實回貼：新深藍袖布下面又接灰色護臂。',
        'cover_evidence':asset('actual-window-comparison.png'),'cover_caption':'真實同格對照：原基準／A退回／B局部候選。','cover_kind':'實際產圖與回貼診斷／非正式人物',
        'pair_evidence':[asset('A-pasted-window.png'),asset('B-pasted-window.png')],'pair_labels':['A／袖布斷接，退回','B／局部較好，定位未知'],
        'comparison_caption':'同一144×144裁窗、同倍率4×。A有新增布邊；B灰護臂接回。',
        'flow_evidence':asset('actual-window-comparison.png'),'flow_caption':'黃框是固定96×96替換窗；上看刃線，下看前臂材質接續。',
        'result_rows':[['實際呼叫','2次／2張局部圖，零重試；同一SE/F03。'],['A／B去留','A袖布斷接退回；B局部視覺支持。'],['B定位','2項區間支持／2項未知，未全過。'],['正式成果','0新正式人物／動畫；作者尚未接受。']]}
    save(metadata/'post.json',story);save(BASE/'stories.json',{'id':BASE.name,'series_theme':series['theme'],'stories':[story]})
    names=['outcome.json','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','contracts/trial-v1.json','checkpoints/C001/inventory.json',
        'checks/feature-report.json','checks/precision-budget.json','checks/candidate-observation-lock.json','checks/final-validation.json',
        'checks/A-full-artifact-path.json','checks/B-full-artifact-path.json','checks/diagnostic-recipes.json','contracts/hold-close-receipt.json',
        'reviews/astra-final-review.json','inputs/METHOD-after-0.26.snapshot.md','previews/pre-review-fixed-window-comparison.png',
        'attempts/R036-SE-F03-CONTACT-A-A01/raw.png','attempts/R036-SE-F03-CONTACT-B-A01/raw.png']
    sources=[{'path':(trial/n).relative_to(ROOT).as_posix(),'sha256':sha(trial/n)} for n in names]
    facts={'id':'L044-FACTS','status':'DRAFT_PENDING_INDEPENDENT_REVIEW','sources':sources,
        'observed':{'image_calls':2,'case_count':1,'candidates':2,'AI_visible_grip_supported':2,'A_rejected':1,'B_retained_local_only':1,'B_supported_features':2,'B_unknown_features':2,'new_final_characters':0,'new_animations':0,'owner_accepted':0},
        'audience':'用分層與局部修圖製作2D遊戲人物的開發者','promise':'看懂局部握持連續後，為何回貼接續與不確定量測仍會擋下採用',
        'structure':'實際回貼缺陷→固定上下文對照→保留未知→下一張全身診斷','voice_basis':'既有作者layer日誌與同系列L043',
        'roles':{'Codex':'契約、固定映射、RGBA回貼、檢查及文圖','Luna':'既有會話各生成一次；角色model gpt-6-luna，底層image model UNKNOWN','Astra':'既有會話原生觀測、結果去留，本文六卡待獨立審'},
        'limits':['n1各組，同一姿勢；兩組均看到原劍','B兩必要定位點UNKNOWN','完整臂長與拳內軸未解','新八方向與使用者接受未完成'],
        'could_not_verify':['Unexposed backing image model','Hidden grasp-axis and original complete-arm proportion'],
        'claims':'本格兩張有連續握持，只有B材質接續；非一般上下文勝率','publication':'DRAFT;no external posting',
        'rights_privacy':'本專案自製研究素材，公開七檔不含桌面、帳號或其他專案內容','illustration_image_calls':0}
    save(BASE/'source-receipt.json',facts);save(metadata/'sources.json',facts)
    save(BASE/'handoff.json',{'mode':'New technical-case draft, local series only','audience':facts['audience'],'reader_question':facts['promise'],
        'materials':'19 direct sources, actual frozen R036; asset receipt records fixed crops','author_example':'Existing L043 same-series draft',
        'style_and_format':'Traditional Chinese;oneTXT FB+3Threads;6PNG1080x1350flat','threads_length_rule':'<=420 Pythoncharacters editorial budget, not a platform-limit claim',
        'writer':'root','reviewer':'existing /root/astra_art_review','actual_approver':'User;not reviewed','could_not_verify':facts['could_not_verify'],
        'must_preserve':'Old43authorposts and01–06FB/Threads publication status','next':'Render6actualcards;independentcopy+visualreview;registerdraft'})
    parent=BASE.parent/'DEVLOG-20261128-R034-R035'
    shutil.copyfile(parent/'render.html',BASE/'render.html')
    (BASE/'render-cards.mjs').write_bytes((parent/'render-cards.mjs').read_text('utf-8').replace(parent.name,BASE.name).encode())
    print(json.dumps({'status':'L044_COPY_AND_ACTUAL_ASSETS_AUTHORED','source_hashes':len(sources),'six_cards':'PENDING'}))


if __name__=='__main__':main()
