"""Project-owned review decision and one catalog for the pixel experiment viewer."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image
from pixel_sweep_catalog import add_cases as add_sweep_cases

ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';RESEARCH=APP/'research';VIEW=APP/'viewer'
DECISION=RESEARCH/'reviews/OWNER-20261215-02/decision.json'
UI=RESEARCH/'ui/REVIEW-20261215'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def rel(p):return p.relative_to(ROOT).as_posix()
def url(p):return '../'+p.relative_to(APP).as_posix()


def record():
    raw=RESEARCH/'experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png';box=RESEARCH/'experiments/R006/BOX/final.png';near=RESEARCH/'experiments/R006/NEAREST/final.png';redraw=RESEARCH/'experiments/R007/A02/final.png';alias=RESEARCH/'experiments/R005/B/P1/final.png'
    if sha(box)!=sha(alias):raise ValueError('Accepted BOX alias differs')
    asset=lambda p:{'path':rel(p),'sha256':sha(p)}
    decision={'id':'PIXEL-OWNER-20261215-02','date':'2026-12-15','source':'User conversation','original_user_wording':['B的圖跟B的Box轉換ok,其他不行','AI看圖重畫也是完全不行'],
        'accepted':[{'id':'B_RAW','label':'模型生成的B像素風原圖',**asset(raw)},{'id':'B_BOX','label':'B的BOX轉換',**asset(box)}],
        'accepted_identical_aliases':[{'id':'R005_B_P1','same_as':'B_BOX','basis':'Exact PNG bytes/SHA-256 identical, not an additional independent owner judgment',**asset(alias)}],
        'rejected':[{'id':'B_NEAREST','label':'最近鄰轉換',**asset(near)},{'id':'B_REDRAW_A02','label':'AI看B從空白畫布重畫',**asset(redraw)}],
        'workflow_decision':{'continue_baseline':'B pixel-style raw → BOX reduction with the accepted fixed palette/alpha/placement','stop_current_redraw_branch':'R007 root-AI blank-canvas redraw implementation is rejected; no further unsolicited repair/generation','retain':'All versions, stages, layers and previous AI reviews remain as comparison history'},
        'scope':'Current single front-facing character and shown final results. Does not accept animation, all directions, every B intermediate, or a universal model/tool quality claim.',
        'specific_reason':'NOT_PROVIDED; do not invent a defect or attribute AI hypotheses to owner','new_image_calls':0,'historical_records_rewritten':False}
    put(DECISION,decision)
    for rid in ['R004','R006','R007']:
        put(RESEARCH/f'experiments/{rid}/amendments/OWNER-REVIEW-20261215-A02.json',{'id':f'PIXEL-{rid}-OWNER-REVIEW-A02','decision_source':rel(DECISION),'decision_sha256':sha(DECISION),'latest_owner_wording':decision['original_user_wording'],'status':{'R004':'B_RAW_ACCEPTED','R006':'BOX_ACCEPTED_NEAREST_REJECTED','R007':'REDRAW_REJECTED_BRANCH_STOPPED'}[rid],'retention':'Original outputs and AI review receipts unchanged','scope':decision['scope']})
    # Snapshot the previous source, not another public website or extra sprite copy.
    files=['index.html','front-methods.js','front-methods.json','reference-comparison.js','reference-trial.json','paintings.js','paintings.json','scope-overview.js']
    rows=[]
    for name in files:
        p=VIEW/name;q=UI/'before'/(name+'.snapshot');q.parent.mkdir(parents=True,exist_ok=True)
        with q.open('xb')as s:s.write(p.read_bytes())
        rows.append({'source':rel(p),'snapshot':rel(q),'sha256':sha(p)})
    posts=[{'path':rel(p),'sha256':sha(p)}for p in sorted((APP/'devlogs').glob('*/*'))if p.is_file()and p.suffix in ['.txt','.png']]
    put(UI/'before.json',{'viewer_files':rows,'author_assets':posts,'generation_hold_sha256':sha(ROOT/'sprite-layer-lab/runtime/generation-hold.json')})
    print('Owner decision appended; previous viewer and',len(posts),'author assets preserved by hash.')


def build():
    index=RESEARCH/'reviews/index.json'
    entries=json.loads(index.read_bytes())['decisions']if index.exists()else[{'path':rel(DECISION),'sha256':sha(DECISION)}]
    judgments={};decisions=[]
    for entry in entries:
        source=(ROOT/entry['path']).resolve()
        if not source.is_relative_to(RESEARCH/'reviews')or sha(source)!=entry['sha256']:raise ValueError('Changed owner decision source')
        decision=json.loads(source.read_bytes());decisions.append((source,decision))
        for status,key in [('ACCEPTED','accepted'),('REJECTED','rejected'),('PREFERRED','preferred')]:
            for row in decision.get(key,[]):
                path=(ROOT/row['path']).resolve()
                if not path.is_relative_to(APP)or sha(path)!=row['sha256']:raise ValueError('Owner decision image changed')
                judgments[rel(path)]={'status':status,'row':row,'source':source}
        for alias in decision.get('accepted_identical_aliases',[]):
            original=next(r for r in decision['accepted']if r['id']==alias['same_as'])
            path=(ROOT/alias['path']).resolve()
            if not path.is_relative_to(APP)or sha(path)!=alias['sha256']or alias['sha256']!=original['sha256']:raise ValueError('Invalid explicit identical alias')
            judgments[rel(path)]={'status':'ACCEPTED','row':alias,'source':source}
    def asset(p,title,kind='native',fallback='NOT_REVIEWED',note='',links=None):
        h=sha(p);judgment=judgments.get(rel(p.resolve()));state=judgment['status']if judgment and judgment['row']['sha256']==h else fallback
        links=dict(links or {})
        if judgment:
            links['本圖作者回饋']=url(judgment['source'])
            reasons=judgment['row'].get('reason_components',[])
            if reasons:note+=' 作者不接受：'+'、'.join(reasons)+'。'
            if state=='PREFERRED':
                note=note.replace('此新輸出作者尚未驗收。','此BOX獲作者相對偏好，尚未確認接受。')
                note+=' '+judgment['row'].get('scope','作者較偏好，尚未確認接受。')
        with Image.open(p)as im:dim=list(im.size)
        return {'path':url(p),'sha256':h,'title':title,'kind':kind,'dimensions':dim,'owner_status':state,'note':note,'links':links}
    r4=RESEARCH/'experiments/R004';r5=RESEARCH/'experiments/R005';r6=RESEARCH/'experiments/R006';r7=RESEARCH/'experiments/R007'
    raw=asset(r4/'attempts/PIXEL-R004-PIXEL-B01/raw.png','B：模型生成的像素風原圖','raw',note='直接以原角色身份參照生成，原始1254×1254；這裡只縮覽。',links={'身份參照原圖':url(r4/'inputs/identity.png'),'實際產圖提示詞':url(r4/'attempts/PIXEL-R004-PIXEL-B01/prompt.txt'),'產圖收據':url(r4/'attempts/PIXEL-R004-PIXEL-B01/gui-result.json')})
    box=asset(r6/'BOX/final.png','B：BOX轉換',note='與R005 B/P1的PNG位元相同；沒有局部重畫。')
    near=asset(r6/'NEAREST/final.png','B：最近鄰轉換',note='只換取樣器，色盤、位置與透明門檻保持。')
    def redraw(rev):
        a=asset(r7/rev/'final.png','AI看B重畫 '+rev,fallback='REJECTED_METHOD',note='這支原生重畫方法已被否決；保留階段與圖層。')
        source=json.loads((r7/f'drawing-{rev}.json').read_bytes())
        a['stages']={'base':url(r7/rev/'01-base.png'),'shading':url(r7/rev/'02-shading.png'),'final':a['path']}
        a['links']={'繪圖指令':url(r7/f'drawing-{rev}.json'),'操作收據':url(r7/rev/'receipt.json'),**{'圖層 '+l['id']:url(r7/rev/'layers'/(l['id']+'.png'))for l in source['layers']}}
        return a
    cases=[]
    def case(id,title,question,change,fixed,flow,panels,summary,status,group='research',choices=None,notes=None):
        obj={'id':id,'title':title,'question':question,'change':change,'fixed':fixed,'flow':flow,'panels':panels,'summary':summary,'status':status,'group':group,'choices':choices or [],'notes':notes or [],'links':{}}
        cases.append(obj);return obj
    case('baseline','已接受的製作基準','目前保留哪條流程？','從像素風B原圖，以BOX轉成可用小圖。',['同一白髮劍士','正面靜態','透明128×128成品'],['身份參照','模型直接產像素風B','BOX縮格＋固定色盤','128²透明成品'],[raw,box],'你已接受B原圖與BOX轉換。最近鄰和AI重畫不採用；原圖、失敗及過程都保留。','ACCEPTED','current')
    add_sweep_cases(ROOT,APP,RESEARCH,asset,case,url,sha)
    r10=RESEARCH/'experiments/R010';manifest=r10/'viewer-integration-A02.json'
    if manifest.exists():
        proposal=json.loads(manifest.read_bytes());diagnostic_choices=[]
        for part in proposal['variants']:
            for stage in reversed(part['stages']):
                panels=[]
                for item in stage['assets']:
                    p=ROOT/item['path']
                    if sha(p)!=item['sha256']:raise ValueError('Diagnostic asset changed')
                    parent='父圖原B已接受。'if item['case_id']=='original-B'else'父圖重產1／BOX已否決；其原圖尚未驗收。'
                    links={'完整父圖':url(ROOT/item['parent_path']),'裁切與座標':url(r10/'roi-mappings.json')}
                    links.update({r['label']:url(ROOT/r['path'])for r in part['references']})
                    panels.append(asset(p,('已接受原B'if item['case_id']=='original-B'else'R009重產1')+'｜'+stage['label'],'raw-crop'if stage['id']=='raw'else'crop',fallback='REFERENCE_ONLY',note='既有圖的診斷裁切，不當新增人物候選。'+parent,links=links))
                diagnostic_choices.append({'id':part['id']+'-'+stage['id'],'label':part['label']+'｜'+stage['label'],'panels':panels})
        c=case('R010','R010｜頭髮、鞋子與手從哪裡變了？','原圖造型差異，還是縮格後的細節流失？','只裁切既有圖的相應範圍作診斷，沒有新生成或修圖。',['原B與被否決的重產1','原始圖／既有BOX均不更動','四個相同畫布ROI','按各自歷史座標回溯raw'],['保留原圖與BOX','標頭髮／雙手／鞋ROI','回溯各自原圖範圍','分開看原圖與BOX局部'],diagnostic_choices[0]['panels'],'髮束、手緣與靴面在raw已不同；BOX又減少可見細線。這是AI描述性觀察，尚不能判定你不喜歡的造型由哪一步造成。','DIAGNOSTIC',choices=diagnostic_choices,notes=['原B raw與BOX已獲接受；重產1 BOX被否決，重產1 raw未驗收；局部裁切不是新的美術驗收。','四個ROI包含裝備與背景脈絡，不是部件mask；不同raw與數值變換沒有跨圖逐像素配準。','建議切8×／12×看BOX局部；這些裁切不會被貼回人物，沒有更動幾何。'])
        c['links'].update({'診斷座標與來源':url(r10/'roi-mappings.json'),'原B raw接受範圍更正':url(r10/'RESULTS-AMENDMENT-A02.md')})
    r13=RESEARCH/'experiments/R013'
    if (r13/'analysis-index.json').exists():
        data=json.loads((r13/'analysis-index.json').read_bytes());samples={s['sample_id']:s for s in data['samples']};reference_choices=[]
        for number in [1,2]:
            for kind,label in [('BOX','BOX成品'),('raw','模型原圖')]:
                panels=[]
                for ordinal,(arm,title) in enumerate([('ORIGINAL','原角色圖作參照'),('ACCEPTED','已接受B圖作參照')],1):
                    prefix='A'if arm=='ORIGINAL'else'B';sample=samples[f'{arm}-{prefix}{number:02}'];p=ROOT/sample['BOX_path'if kind=='BOX'else'raw_path']
                    attempt=(ROOT/sample['raw_path']).parent;source=json.loads((attempt/'inputs.json').read_bytes())['references'][0]
                    note=f"同一B提示詞，生成{sample['image_tool_elapsed_ms']/1000:.3f}秒；此新輸出作者尚未驗收。"+(' 此控制圖沿用R012，沒有再次產圖。'if sample['reused_control']else'')
                    panels.append(asset(p,f'比較圖{ordinal}｜{title}｜第{number}組｜{label}','native'if kind=='BOX'else'raw',note=note,links={'這次提供的參照':url(Path(source['path'])),'實際提示詞':url(attempt/'prompt.txt'),'產圖與耗時':url(ROOT/sample['call_receipt']),'BOX配方':url((ROOT/sample['BOX_path']).parent/'receipt.json')}))
                reference_choices.append({'id':f'{number}-{kind}','label':f'第{number}組｜{label}','panels':panels})
        c=case('R013','R013｜只換參照圖片','已接受的B作參照，能否保住頭髮、鞋子與手？','原角色身份圖 ↔ 已接受B圖；提示詞逐字相同。',['每種參照各2張、每次1張參照','相同正面站姿／持劍側要求','原Luna直接呼叫產圖技能','同BOX／固定色盤／透明規則'],['同一B提示詞','兩種參照來源','原圖各2張','同BOX後製再比較'],reference_choices[0]['panels'],'4張原圖及4張BOX均待作者驗收；「已接受B」只指參照來源。原角色第1張沿用R012，R013新產其餘3張。','PENDING',choices=reference_choices,notes=['B參照同時帶有造型、站姿和像素風資訊，不能把差異單獨歸因於風格。','跨已記錄批次各取2張，seed與底層模型UNKNOWN；靜態參照重現不代表跨姿勢或動畫泛化。'])
        c['links'].update({'前置環境失敗（0產圖）':url(RESEARCH/'experiments/R011/RESULTS.md'),'R012控制圖與收存相容紀錄':url(RESEARCH/'experiments/R012/RESULTS.md')})
        preferred=[p for choice in reference_choices for p in choice['panels']if p['owner_status']=='PREFERRED']
        if preferred:
            c['status']='DECIDED'
            c['summary']='第二組比較圖2（上下排版的下圖）／B02 BOX獲作者相對偏好，尚未確認接受；其餘7個raw／BOX作者尚未驗收。'
            c['notes'].append('作者原話「這次第二組第二張感覺比較好」，並澄清「box的」。圖卡編號不隨上下／左右排版改變；此次偏好不表示其他圖被否決，也未確認勝過既有B基準。')
    r9=RESEARCH/'experiments/R009';jobs=['PIXEL-R009-B-REPEAT-01','PIXEL-R009-B-REPEAT-02']
    if all((r9/f'processed/{j}/final.png').exists()for j in jobs):
        choices=[]
        for number,j in enumerate(jobs,1):
            receipt=json.loads((r9/f'attempts/{j}/gui-result.json').read_bytes())
            for kind,name,baseline in [('raw','原圖',raw),('BOX','BOX成品',box)]:
                p=r9/f'attempts/{j}/raw.png'if kind=='raw'else r9/f'processed/{j}/final.png'
                candidate=asset(p,f'重產{number}：{name}','raw'if kind=='raw'else'native',note=f"同B請求，獨立產圖{receipt['image_tool_elapsed_ms']/1000:.3f}秒。",links={'實際封包':url(r9/f'attempts/{j}/tool-packet.json'),'產圖與耗時收據':url(r9/f'attempts/{j}/gui-result.json'),'BOX配方':url(r9/f'processed/{j}/receipt.json')})
                choices.append({'id':f'{number}-{kind}','label':f'重產{number}｜{name}','panels':[baseline,candidate]})
        reviewed=[v for v in choices if v['panels'][1]['owner_status']in ['ACCEPTED','REJECTED']]
        summaries=[v['label']+'：'+('作者接受'if v['panels'][1]['owner_status']=='ACCEPTED'else'作者不接受')for v in reviewed]
        summary='；'.join(summaries)+f'。其餘{len(choices)-len(reviewed)}項作者尚未驗收；原因與精確圖檔見各圖的作者回饋。'if reviewed else'原圖與成品均等待你逐張判斷；生成成功或機械通過不等於美術接受。'
        c=case('R009','R009｜同樣的B請求再產兩次','同一請求，能否穩定延續已接受的B？','獨立重產兩次；原圖與BOX分開看。',['原B prompt及身份圖位元','同一Luna／built-in路徑','同P1色盤／BOX規則','正面自然站姿'],['讀取核准封包','兩次獨立生成','原圖與基準對照','同BOX轉換再對照'],choices[0]['panels'],summary,'DECIDED'if reviewed else'PENDING',choices=choices,notes=['底層模型版本與seed UNKNOWN；只測同請求路徑，不保證模型固定。','n=2，不能推估長期成功率；各靜態稿按同一整體fit規則，尚未擴動畫。'])
        for source,decision in decisions:
            if decision.get('experiment_id')=='R009':c['links']['本輪作者回饋']=url(source)
    r8=RESEARCH/'experiments/R008'
    if (r8/'statistics.json').exists():
        wrong=asset(r8/'attempts/PIXEL-R008-B-REPEAT-01/raw.png','R008：實際偏離B提示詞的回圖','raw',fallback='INVALID',note='實際送出A插畫Style，精確wrapper檢查攔到。不是有效B重產樣本，也不是作者否決這張新圖。',links={'預定封包':url(r8/'attempts/PIXEL-R008-B-REPEAT-01/tool-packet.json'),'實際送出封包':url(r8/'attempts/PIXEL-R008-B-REPEAT-01/actual-tool-packet.json'),'偏差與耗時收據':url(r8/'attempts/PIXEL-R008-B-REPEAT-01/deviation-result.json')})
        case('R008','R008｜封包不符，停止這批','為什麼這張不能當B重產結果？','預定B像素風卻實送A插畫風，屬執行偏差。',['原角色身份圖','原Luna','原圖逐位元保存'],['預定B封包','實際prompt偏離','收存檢查攔下','保留失敗並停第2張'],[raw,wrong],'1次產圖、0個有效B重產樣本。沒有因此新增作者美術判定；下一輪用檔案封包與一次領取修正。','INVALID',notes=['此圖未做BOX或修繪，不把無效樣本混入同條件統計。'])
    case('R006','R006｜只換縮格方式','BOX與最近鄰，差在哪？','唯一改動：縮格取樣器 BOX ↔ NEAREST。',['同一B原圖','同一32色色盤','同一裁切與位置','同一透明規則'],['B原圖','BOX／NEAREST取樣','同色盤與透明處理','並排比較'],[box,near],'你的結論：BOX可接受，最近鄰不接受。保留兩張作為本輪對照。','DECIDED')
    case('R007','R007｜看B從空白重畫','重新畫，能否保住B的造型？','由AI看模型B原圖重新設計格點；左邊BOX僅作已接受成品對照。',['模型B原圖作參照','128²畫布','同一色盤','只做正面'],['模型B原圖（視覺參照）','空白原生畫布','AI安排色群／10層','一次握柄局改'],[box,redraw('A02')],'你的結論：AI看圖重畫完全不接受。這支方案停止延伸，A01／A02與全部圖層保留。','REJECTED',choices=[{'id':'A02','label':'A02｜握柄修訂後','panels':[box,redraw('A02')]},{'id':'A01','label':'A01｜初稿（保留失敗）','panels':[box,redraw('A01')]}],notes=['AI曾判斷局部可讀性改善，與你的整體美術否決分開記錄。','103操作／10層或程式通過，都沒有使這張圖獲得接受。'])
    def ref_pair(stage):
        if stage=='raw':return [asset(r4/'attempts/PIXEL-R004-ILLUSTRATION-A01/raw.png','A：一般2D插畫參照','raw',fallback='REFERENCE_ONLY',note='A分支成品已否決，原參照只作來源展示。'),raw]
        return [asset(r4/f'processed/A/{stage}.png','A：一般2D來源',fallback='REJECTED_METHOD'),asset(r4/f'processed/B/{stage}.png','B：像素風來源',note='這個中間版本未單獨列入接受；可用基準是B原圖與BOX。')]
    case('R004','R004｜模型先畫哪種圖','一般2D與像素風來源有何不同？','生成時的媒材提示：A一般2D插畫，B直接像素風。',['相同身份參照','相同正面站姿要求','同一Luna角色','後續共用Python規則'],['原角色身份圖','A一般2D／B像素風','共用縮格／減色','各自小範圍修繪'],ref_pair('raw'),'先前你否決A，偏好B；最新明確接受的是B原圖與BOX成品。','DECIDED',choices=[{'id':'raw','label':'模型原參照','panels':ref_pair('raw')},{'id':'converted','label':'共用規則轉換後','panels':ref_pair('converted')},{'id':'retouched','label':'局部修繪後','panels':ref_pair('retouched')}],notes=['各條件一張，實際比例與筆觸也不同，不能據此推成通用成功率。'])
    def palette_pair(arm):return [asset(r5/f'{arm}/P0/final.png',arm+'：自適32色',fallback='REJECTED_METHOD'if arm=='A'else'NOT_REVIEWED'),asset(r5/f'{arm}/P1/final.png',arm+'：自適30＋兩個藍色',fallback='REJECTED_METHOD'if arm=='A'else'NOT_REVIEWED',note='B/P1與你接受的BOX成品為相同PNG。'if arm=='B'else'')]
    case('R005','R005｜只換色盤分配','預留藍色色位，有何影響？','色盤分配：自適32色 ↔ 自適30色＋兩個藍色。',['每組同一原圖','同一縮格與位置','同樣最多32色','沒有新產圖'],['沿用A／B原圖','固定BOX縮格','兩種色盤','成品對照'],palette_pair('B'),'B/P1與已接受BOX是相同圖；其他中間版本沒有因此自動通過。','DECIDED',choices=[{'id':'B','label':'B來源（像素風）','panels':palette_pair('B')},{'id':'A','label':'A來源（保留失敗）','panels':palette_pair('A')}])
    paintings=json.loads((VIEW/'paintings.json').read_bytes());historical=[]
    for study in paintings['studies']:
        v=study['variants'][-1];p=(VIEW/v['stages'][-1]['path']).resolve();a=asset(p,study['label']+' '+v['id'],fallback='REJECTED_METHOD'if study['id']=='R003'else'NOT_REVIEWED',note='歷史直接繪圖試稿，不是後來模型生成的B。');a['links']={'繪圖指令':v['source'],**{'圖層 '+l['id']:l['path']for l in v['layers']}};historical.append(a)
    case('R002-R003','R002／R003｜早期直接繪圖','沒有模型設計圖，AI能畫到什麼程度？','一般比例與Q版的幾何、人物高度都改了。',['128²空白畫布','直接工具指令','0次影像模型呼叫'],['角色身份參照','AI寫格點與色群','工具原生繪製','局部修稿'],historical,'Q版造型被否決；一般比例未另驗收。這是歷史探索，沒有採為目前基準。','ARCHIVED','history')
    case('R001','R001｜早期縮圖動畫','既有動作插畫如何縮成像素？','取樣濾鏡：NEAREST與LANCZOS。',['同一Pose來源','固定16色含透明','固定128²','原始非等速時間表'],['既有動作圖','兩種取樣','同色盤與錨點','逐格／連播檢查'],[],'歷史前處理研究；不是原生像素生成，也沒有因新B可用就通過此動畫。','ARCHIVED','history',notes=['地面與pivot是名義參考，不證明實際足底接觸。'])
    case('references','外部像素風格參考','可以參考哪些年代與細緻度？','官方遊戲畫面／人物圖，供觀察樣式。',[],['官方來源','風格觀察','同角色試稿','作者選樣'],[],'外部參考，不是本Lab產出或可直接使用的遊戲素材。','REFERENCE','history')
    for c in cases:
        if len(c['id'])==4 and c['id'][0]=='R'and c['id'][1:].isdigit():
            p=RESEARCH/'experiments'/c['id']/'RESULTS.md'
            if p.exists():c['links']['完整研究紀錄']=url(p)
            review=RESEARCH/'experiments'/c['id']/'reviews/astra-results.json'
            if review.exists():c['links']['Astra意見（非作者驗收）']=url(review)
    output={'schema':'pixel-review-catalog-1','decision_source':rel(DECISION),'decision_sha256':sha(DECISION),'owner_decision_sources':entries,'baseline_scope':'目前只接受這張正面B原圖與BOX成品；不代表四向／八向動畫驗收。','cases':cases,'owner_labels':{'ACCEPTED':'作者接受','REJECTED':'作者不接受','REJECTED_METHOD':'此方法不採用','PREFERRED':'作者較偏好｜尚未確認接受','NOT_REVIEWED':'作者尚未驗收','REFERENCE_ONLY':'僅作來源參照'},'provenance_policy':'機械檢查／AI意見／作者判斷分開；每輪資料保留，後續結論追加。'}
    (VIEW/'experiment-catalog.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Catalog built:',len(cases),'cases; accepted unique hashes:',len({v['row']['sha256']for v in judgments.values()if v['status']=='ACCEPTED'}))


def publish():
    before=json.loads((UI/'before.json').read_bytes());index=next(r for r in before['viewer_files']if r['source'].endswith('/index.html'));current=VIEW/'index.html';template=UI/'index.html.template'
    if sha(current)!=index['sha256']:raise ValueError('Viewer changed after snapshot; reconcile before publish')
    for row in before['author_assets']:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Author asset changed: '+row['path'])
    current.write_bytes(template.read_bytes())
    put(UI/'publish-receipt.json',{'old_index_sha256':index['sha256'],'current_index_sha256':sha(current),'template_sha256':sha(template),'catalog_sha256':sha(VIEW/'experiment-catalog.json'),'old_author_assets_unchanged':len(before['author_assets']),'new_image_calls':0,'single_web_entry':'sprite-pixel-lab/viewer/index.html'})
    print('Published review UI in the same index; old author assets unchanged.')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['record','build','publish']);a=p.parse_args();{'record':record,'build':build,'publish':publish}[a.command]()
