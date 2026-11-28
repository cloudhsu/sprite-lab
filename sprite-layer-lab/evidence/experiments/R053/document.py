"""Describe the bounded result; register in existing viewer without replacing master."""
import json,copy,sys,shutil
from datetime import datetime,timezone
from prepare import BASE,APP,read,save,sha
def write(p,text):
    with p.open('x',encoding='utf8') as f:f.write(text)
def main():
    assert read(BASE/'reviews/astra-art.json')['status']=='RETAIN_LOCAL_SLEEVE_BAND_CANDIDATE_WITH_LIMITS';report=read(BASE/'checks/composition.json');assert report['changed_RGBA_pixels']==65 and report['mask_outside_RGBA_changes']==0
    outcome={'status':'LOCAL_CANDIDATE_RETAINED_PARTIAL_CENTRAL_LINE_REDUCTION','method_used':'0.38','method_after':'0.39','counts':{'input_files':29,'image_calls':0,'raws':0,'art_frame_candidates':1,'control_frame_outputs':1,'candidate_frame_outputs':1,'derived_carrier_layers':3,'derived_samecoordinate_patch_layers':1,'original_layer_placements':6,'candidate_layer_placements':7,'mask_points':65,'RGBA_changed_points':65,'mask_outside_changes':0,'APNG_files':4,'APNG_decoded_exposures':12,'diagnostic_exposures_per_group':3,'diagnostic_total_ms':320,'AI_candidates_reviewed':1,'AI_local_candidates_retained':1,'AI_whole_frame_anatomy_passes':0,'owner_reviews':0,'owner_acceptances':0},'fixed_mask':{'path':'masks/sleeve-interior-band1254.png','sha256':sha(BASE/'masks/sleeve-interior-band1254.png'),'bbox':[516,582,542,596],'complete_parent_alpha_range':[248,252],'no_alpha255_fill':True},'program_result':'EverymaskRGBA equalscompleteRIGHT, outsidebaselineexact;3carriersoriginalplusmask reversible;BODY/SOCKET/cap untouched;tip/gap/protect/excluded540582 unchanged','visual_result':'Threebackgrounds supportcentralreduction withoutobservednewband/box/sleeveedgegap; tworemainingstubsappear moreisolated.512difference small.','unchanged_defects':['Axillarysocketpoint','Shortlineends514595,540582,546581','Otherinheritedcolor/outline issues andhand/footunknowns'],'temporal_scope':'SameF01,F03neighborstills plus12APNGdecodedexposures.3phase90/90/140ms=320msnotfullattack;softwareUIreceipt separate,live1xUNKNOWN.','roles':{'root':'Freeze65mask,derive4layers,actual7layertransparentcompose andchecks','Astra':'Existingrole preflight/threebackgroundnative/orderedstillsreview','Luna':'Existingrole notinvoked','backing_image_model':'UNKNOWN_HISTORICAL_TOOL_NOT_EXPOSED'},'master_replacement':'NONE_KEEP_R051_ORIGINAL_S_DIRECTION','next':'Investigate remaininglineends andcompositingcontributors separatelybeforenewmaskorfullS8; socketpointanotherfactor. Do notwiden current65mask afterseeingresult.','journal':'R052cause+R053partialrepair newlesson suitable foroneL055,notpublished yet','owner_review':{'status':'NOT_REVIEWED'}};save(BASE/'outcome.json',outcome)
    write(BASE/'WORKFLOW.md','''# R053：同座標完整袖面65點的單因素對照

文件ID：LAYER-R053-WF｜2026-11-28｜局部候選保留，未替換主版本，作者尚未驗收。

| 步驟 | 做了什麼 | 改善／不足與下一步 |
| --- | --- | --- |
| 1 接來源診斷 | R052已封存100檔，分開袖座尖角和分片重採樣斜線。 | 移開整袖座會開頸孔，不採用；只試斜線。 |
| 2 先定mask規則 | [516,580,547,596)內，完整RIGHT alpha≥240、split虧≥12、前後片均>0；歷史BODY及現BODY/袖座/甲 alpha全0，取530587的8連通。 | 排除540582及tip3/gap1/protect5；未依候選結果擴罩。 |
| 3 凍結實際輸入 | 29檔、65點mask/bbox[516,582,542,596)與逐點清單hash，預算1候選0生成。 | 不是全臂595差點通用修補。 |
| 4 原Astra預審 | 65點全無其他層供色，完整父件alpha248–252，前4線點含、末點排除。 | 只允許同座標RGBA，未強填255、移位或重採樣。 |
| 5 做可重播圖層 | ORIGINAL/back/front三承載層只清65點，完整父件同點抽出patch，置cap之前；其他三層原檔不改。 | 原6層控制、7層候選只是這格實際配置，不推固定層數最優。 |
| 6 真透明畫布合成 | compose_locked讀正式來源，在新透明畫布重組。mask內逐RGBA等父，外等原；65點改、外0差。 | 無成圖後補像素，原完整臂／手／劍與全部來源保留。 |
| 7 分開alpha與形狀 | 65點alpha增加12–62，完整來源原alpha248–252保留。tip/gap/protect/540582逐值原樣。 | 沒把內部透明缺口當衣服形狀刪掉，也沒修尖角。 |
| 8 原生與縮覽 | 三底4倍、512全身、同鄰格三格板；原Astra另看原生兩圖和實際差分。 | 中央亮線／透青線減弱，兩端殘線較孤立；未見新橫縫／方斑／袖緣缺口，512差小。 |
| 9 三格包裝 | 同F01/F03，只換F02；90/90/140ms共320，兩組once/診斷loop四APNG、12曝光解碼一致。 | 是前三相位局部診斷；loop的F03→F01不是完整攻擊循環，live1x仍未知。 |
| 10 單一網頁 | 兩單格與兩三格一次播放版本放既有viewer；三底／mask／layers／APNG來源可開。R051預設與原entry不改。 | 實際播放、來源連結與地面基準另有瀏覽器收據，不用存在檔案推已顯示。 |
| 11 去留與後續 | 保留唯一局部候選，停止本mask調整；不替換主八向。 | 兩端線／尖角與人體未知保留；下一輪先查末端貢獻者再立契約。擬與R052合寫一篇L055。 |

```mermaid
flowchart TD
A["R052分開兩因／完整父臂保留"] --> B["先定規則／29來源與65點hash"]
B --> C["原Astra預審／1候選0生成"]
C --> D["三承載層清罩／同座標父RGBA另層"]
D --> E["7層真透明合成／內等父外等原"]
E --> F["三底與512／中央線減弱"]
F --> G["兩端殘線與尖角保留"]
E --> H["同鄰格3曝光／320ms／12解碼"]
G --> I["只留局部候選／不換主八向"]
H --> I
```
''')
    write(BASE/'STATISTICS.md','''# R053 統計與分母

29輸入檔是來源與權威，不是樣本。0產圖、0raw、1新美術格候選、1控制輸出，兩張原生1254PNG。3派生承載層＋1同座標patch共4張新中間PNG，不當4候選或4模型成功。原6貼放、候選7貼放，未比較成本最優。

預鎖65點，65RGBA變點，罩外0差；罩內等完整父件，原alpha248–252保留，增加12–62，沒有強填255。四個線點改善數值，第五點及3tip＋1gap＋5protect保留；不當四個獨立人物成功。

2組×3曝光＝6診斷曝光；同F01/F03重用，只F02不同。90/90/140ms共320，4APNG＝兩組×once/診斷loop，12曝光逐RGBA/時長解碼同，不是4新動畫製作或4新樣本。3底實看同一候選，不能把它算3次成功。

AI覆核1候選、保留局部1、整格人體通過0、作者審閱0／接受0。保留兩端殘線、尖布角、其他掌足未知；512差異小與live1x未實看限制照錄。程式通過與AI局部去留不當使用者美術接受。
''')
    write(BASE/'ASSESSMENT.md','''# R053 改善、限制與下一輪

實測改善：在沒有其他層供色的65點內，完整父袖面RGBA替換分片合成資料，淺底亮線與青底透色線中央減弱。完整來源帶有248–252的原alpha，沒有一律增到255。原三承載層先清同點，再以新patch正常合成，使罩內真的等父、罩外真的等原。

原Astra實看三底、原生兩圖、512及同鄰格有序靜格，保留為局部候選。兩端殘線變得較孤立，但未見新橫縫／方斑／袖緣缺口；原生514595、540582、546581逐值同原。尖角567618也同原；不是整格修好。

不足：保守mask避開末端有袖座／甲／混邊貢獻之處，不能靠擴罩偷偷消線。512全身差很小，一倍速閃色與完整S八格仍未知。主R051的S方向保持原版，沒有把本F02直接插進全動畫。下一輪先逐點查殘線的中層與輪廓責任，再獨立固定來源/遮擋或native分片方案；尖角另案，不和末端合併修。

可分享新教訓：原低解析分片互補不等於最終alpha-over互補；數學定位後可在可辨內帶重用完整父來源，但局部改善、剩餘端點、完整動作與作者接受必須分開。作者尚未驗收。
''')
    catpath=APP/'viewer/catalog.json';cat=read(catpath);assert not any(v['id'].startswith('R053-') for v in cat['versions']);master=next(v for v in cat['versions'] if v['id']=='R051-INTEGRATED');before=copy.deepcopy(master);new=[]
    for group in ['CONTROL','CANDIDATE']:
        for mode in ['SINGLE','3PHASE']:
            v=copy.deepcopy(master);v.update(id='R053-'+group+('-3PHASE' if mode=='3PHASE' else ''),label='R053 · '+('65點袖內帶候選' if group=='CANDIDATE' else '原S/F02控制')+('／前三格一次診斷' if mode=='3PHASE' else '／單格'),artifact_kind='LOCAL_SLEEVE_BAND_DIAGNOSTIC',status='EXPERIMENTAL_REVIEW',note='中央斜線局部減弱；兩端殘線與尖角保留，作者尚未驗收。三格僅前三相位，未替換主八向。',record='../evidence/experiments/R053/WORKFLOW.md',models={'orchestrator':'root deterministic existing-source band composition; existing Astra review','tool':'historical image_gen__imagegen art; zero new calls','image_model':None,'note':'來源工具回傳未提供底層影像模型；本輪沒有產圖呼叫。'})
            v.pop('contact_sheet',None);v.pop('preview_gif',None);frames=[]
            for i in ([0,1,2] if mode=='3PHASE' else [1]):
                f=copy.deepcopy(master['directions']['S']['frames'][i])
                if i==1:
                    r=read(BASE/'composites'/(group+'.json'));f.update(image='../evidence/experiments/R053/composites/'+group+'.png',composition_record='../evidence/experiments/R053/composites/'+group+'.json',layers=[{'id':x['id'],'label':x['id'],'image':'../'+x['source'],'sha256':x['sha256']} for x in r['layers']],note='原圖控制' if group=='CONTROL' else '65點完整袖面候選；殘線／尖角保留，作者尚未驗收。')
                f['sources']=[{'label':'三底65點對照／'+n,'path':'../evidence/experiments/R053/previews/sleeve-band4x-'+n+'.png'} for n in ['light','navy','teal']]+[{'label':'512全身對照','path':'../evidence/experiments/R053/previews/wholebody512.png'},{'label':'相同鄰格有序對照','path':'../evidence/experiments/R053/previews/three-phases512.png'},{'label':'預鎖65點mask','path':'../evidence/experiments/R053/masks/sleeve-interior-band1254.png'},{'label':'三格一次APNG／非完整攻擊','path':'../evidence/experiments/R053/previews/'+group+'-3phase-once.apng'},{'label':'三格循環APNG／僅診斷跳接','path':'../evidence/experiments/R053/previews/'+group+'-3phase-diagnostic-loop.apng'}];frames.append(f)
            v['directions']={'S':{'frames':frames,'status':'EXPERIMENTAL_REVIEW','note':v['note'],'playback_allowed':mode=='3PHASE','playback_mode':'once','sequence_label':'前三格90/90/140ms一次診斷／非完整攻擊' if mode=='3PHASE' else '單格候選／禁止連播','contact_sheet':'../evidence/experiments/R053/previews/three-phases512.png' if mode=='3PHASE' else '../evidence/experiments/R053/previews/wholebody512.png'}};new.append(v)
    pos=next(i for i,v in enumerate(cat['versions']) if v['id']=='R051-INTEGRATED');cat['versions'][pos:pos]=new;assert cat['versions'][-1]['id']=='R051-INTEGRATED' and next(v for v in cat['versions'] if v['id']=='R051-INTEGRATED')==before;catpath.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());save(BASE/'checks/viewer-registration.json',{'versions':[v['id'] for v in new],'default_main':'R051-INTEGRATED','master_entry_unchanged':True,'short_sequence_not_fullattack':True})
    p=APP/'METHOD.md';text=p.read_text('utf8').replace('版本：0.38','版本：0.39',1);text+='''\n## 0.39 可辨袖內帶的完整父件RGBA回用（R053）

確認重採樣分片缺口後，先鎖定無BODY／袖座／甲供色的連續袖面內帶，保護原暗輪廓、混端及其他問題。R053只取完整RIGHT同座標65點，先清原三承載層同點，再另層正常貼入，新透明成品罩內等父、外等原，原來源alpha248–252不強填255。中間層和完整父件／mask／配方保留，不能再以patchalpha重乘一次或在輸出後補值。

三底支持中央線減弱，兩端殘線較孤立、尖角仍在，512差小；一候選不重調mask，也不直接替換完整方向。各格源分組與層數依責任決定，本格7層只是結果，不作普遍配置。局部改善、有序靜格／軟體播放、全方向及作者接受分欄。[流程](evidence/experiments/R053/WORKFLOW.md) · [結果與限制](evidence/experiments/R053/ASSESSMENT.md)。
''';p.write_bytes(text.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.39.md')
    p=APP/'EXPERIMENT_PLAN.md';text=p.read_text('utf8').replace('版本：0.39','版本：0.40',1).replace('目前方法來源：[METHOD.md](METHOD.md) 0.38','目前方法來源：[METHOD.md](METHOD.md) 0.39',1);text+='\n## R053局部保留／下一輪殘線責任\n\n65點內等父／外0差，三底中央線減弱，殘線端點與尖角原樣，未換主八向。下一輪先查514595/540582/546581及鄰域的BODY/socket/cap／原暗輪廓責任，再另定mask或native分片對照；不擴本65點mask。完整S八相位與live1x仍待後續。\n';p.write_bytes(text.encode())
    p=APP/'00_START_HERE.md';text=p.read_text('utf8').replace('版本0.44','版本0.45',1);text+='\nR053局部袖內帶候選：65點中央斜線減弱，兩端與尖角仍在，作者尚未驗收。[單格對照](http://127.0.0.1:8765/viewer/#version=R053-CANDIDATE&direction=S&frame=0&inspection=final) · [流程](evidence/experiments/R053/WORKFLOW.md)。主動畫仍R051。\n';p.write_bytes(text.encode())
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for id,name in [('R053','WORKFLOW.md'),('R053-statistics','STATISTICS.md'),('R053-assessment','ASSESSMENT.md')]:v['sources'].append({'method':id,'source_md':(BASE/name).relative_to(APP).as_posix()})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R053_LOCKED65POINT_CONTINUOUS_PARENT_SLEEVE_LOCAL_CANDIDATE_RETAINED','method_after':'0.39','new_image_calls':0,'art_candidates':1,'record':(BASE/'outcome.json').relative_to(APP).as_posix(),'owner_review':'NOT_REVIEWED'},ensure_ascii=False)+'\n')
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R053/'
    for id,stage,operation,outputs in [('R053-S05-FRAME-REVIEW','frame_review','三底中央線減弱，殘線兩端與尖角保留，只留局部候選',[prefix+'reviews/astra-art.json',prefix+'outcome.json']),('R053-S06-SHORT-SEQUENCE','sequence_review','同F01/F03之間只換F02；三格320ms是診斷，未驗完整攻擊',[prefix+'sequences/CONTROL.json',prefix+'sequences/CANDIDATE.json',prefix+'checks/animation-export.json'])]:
        record_event(APP,{'event_id':id,'round_id':'R053','actor':'root+existingAstra','action':'atk01','direction':'S','frame':'F02','stage':stage,'execution':'DONE','verdict':'REVIEW','operation':operation,'reason':'有序靜格／解碼與局部去留分開，live1x未知，作者尚未驗收','inputs':[prefix+'contracts/trial-v1.json'],'outputs':outputs,'checks':[],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    from build_workflow_report import build;build(APP)
    print('R053_DOCUMENTED_AND_FOUR_VIEWS_REGISTERED_METHOD_0.39')
if __name__=='__main__':main()
