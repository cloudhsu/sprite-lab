"""Archive source-history evidence and expose both existing originals."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,shutil,sys
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def text(p,v):
    with p.open('x',encoding='utf-8') as f:f.write(v.strip()+'\n')
def main():
    from measure import compute
    result=read(BASE/'measurements/all-profiles.json');assert compute()==result;review=read(BASE/'reviews/astra-results.json');assert review['interpretation_supported']
    save(BASE/'checks/replay.json',{'status':'PASS','component_profiles':1458,'final_profiles':1458,'mesh_sections':3,'B_settings_equal_R040':729,'all_retained_results_exactly_recomputed':True,'new_image_calls':0})
    c_unknown=sum(v['component']['width'] is None for v in result['cases']);f_unknown=sum(v['visible_comparison']['width'] is None for v in result['cases'])
    counts={'image_calls':0,'raw_images':0,'new_generated_candidates':0,'historical_component_sources':2,'existing_composite_frames':2,'component_profiles':1458,'component_unknown':c_unknown,'final_profiles':1458,'final_unknown':f_unknown,'nominal_profiles_per_lane_included':18,'mesh_sections':3,'prior_B_profile_regression_equal':729,'direct_standard_unittests_run':8,'new_formal_frames':0,'new_eightframe_direction_animations':0,'owner_accepted':0}
    save(BASE/'outcome.json',{'id':'R041-OUTCOME','status':'HISTORICAL_SOURCE_WIDTH_DIFFERENCE_CONFIRMED_NO_ART_EDIT','method_used':'0.29','method_after':'0.29',**counts,'middle_alpha128':{'old_A':25.660291350340742,'current_B':14.183162344668212,'fixed_guide':13.600113674732944},'interpretation':review['finding'],'causal_limits':'Different historical calls, generation contexts and resampling; same intended guide does not force same generated 3D pose. No causal attribution to splitting or single prompt change.','artistic_disposition':'Neither original promoted or widened/thinned; widths alone do not grade style or hidden geometry','global_hold':'ACTIVE_UNCHANGED_BUDGET0','model':'UNKNOWN_NO_IMAGE_CALL','next':review['next'],'goal_status':'ACTIVE_FULL_SCOPE_UNFINISHED'})
    text(BASE/'WORKFLOW.md','''
# R041：同一預定姿勢，查新舊刀身來源

文件ID：LAYER-R041-WORKFLOW｜2026-11-28｜零生成、原人物未改；METHOD0.29沿用。

1. 查AGENTS、Lab規範、registry、METHOD0.29與R040結果；上輪已實測、封存與推送，屬PROGRESS。尚未完成的是新方法atk01八方向，以及手腳、隱藏握軸等既有未知，不能縮成只完成量測。
2. 固定23份copy／hash：原SE/F03完整ARM_HAND_SWORD、512部件及父圖集、R016實際成圖／六層配方；現行完整WEAPON的1024／1254與實際成圖／配方；同相機mesh、既有點位、R040凍結索引、METHOD、ART_BRIEF、actors、hold。
3. 原512→1254 LANCZOS與現1024→1254 NEAREST均逐點核對既有部件。保存這個映射差異，不重新置中、逐格縮放、換手、縮劍或把兩刀強迫對齊。
4. 沿用既有Astra會話，先獨立看舊部件、舊成圖及根尖局部。舊根[580,403]r4，尖[524,187]r4；現行保留R038根[579,411]r4、尖[525,198]r3。未看本輪寬度結果前，先保存點位與可見語意。
5. 鎖同三截面35/50/65%、alpha64/128/192、±48px／0.125採樣與81組有限端點設定。舊框[480,235,625,360)、現框[480,240,630,365)；Astra實看兩框僅刀身及背景，核准後才量。未知／碰界／多段不挑最大段解套。
6. 複用逐位相同R040核心；本輪重跑直接相關8項標準unittest通過。全套131是R040已執行結果，本輪沒有重報為新131次檢查。事前提案、契約、框圖與實際覆核分別留檔。
7. 執行1458部件＋1458成圖設定（2來源×3截面×3alpha×81），各保留座標、邊、軸心是否在段內、未知、有限範圍。3個同預定姿勢網格截面另計，18名目設定已含於每路1458。
8. 現行B全部729組的點、部件輪廓、成圖輪廓及逐側比較，與R040凍結JSON逐項完全相等。原始R040JSON由其凍結索引hash核驗，沒有為對照重新選點或調整alpha。
9. 中點alpha128，舊A25.660、現B14.183、同相機網格13.600px。查三截面三alpha的有限範圍，分辨是否已有歷史來源輪廓差；不把更接近網格的數字直接叫作美術正確。
10. Astra覆核來源、實際截線、數值與同座標3倍裁窗，root保存採用的診斷結論及下一個介入。這是兩次歷史來源的差異，生成上下文、原生細節與重採樣都混雜，不能當成拆層方式的因果效果或成功率。
11. 全部2916截線與3網格重算得到同JSON；hold及人物來源不變。原檢視器加兩個版本選項，各只顯示原F03與完整圖層、相同裁窗和截線；不新增播放動畫，保留舊三格／八格入口。
12. 評估新的可分享主題：用同姿勢新舊來源補足R040只能描述跨格差的限制，再決定實作目標。若寫L047，使用本輪真實對照與六卡，不重複L046「先量投影」；新稿仍是草稿。

```mermaid
flowchart TD
A["23來源及原映射固定"] --> B["Astra獨立舊根尖；現行點不變"]
B --> C["先核完整搜尋框／8直接控制"]
C --> D["1458＋1458設定，B729對舊封存exact"]
D --> E["同姿勢來源確有輪廓差；混雜因素仍保留"]
E --> F["原人物不改；另凍結下一個美術小試"]
```
''')
    text(BASE/'STATISTICS.md','# R041 分母\n\n|項目|數值|\n|---|---|\n'+'\n'.join('|'+k+'|'+str(v)+'|' for k,v in counts.items())+'\n\n每路1458是參數設定，不是獨立候選或成功率。18名目設定包含在內；8項為本輪實跑直接控制，131全套只屬R040歷史結果。0新增美術接受，沒有依網格建立新的絕對寬度通過門檻。')
    text(BASE/'ASSESSMENT.md','# R041 改善與限制\n\n'+review['finding']+'\n\n'+review['limits']+'\n\n下一步：'+review['next']+'\n\n本輪不另升METHOD版本；沿用0.29量測方法，新增的是來源歷史證據。不得把固定預定相機說成模型輸出的3D姿勢相同，也不得將歷史來源對照作單因素生成效果。')
    hist=BASE/'history/before-entry-update';hist.mkdir(parents=True)
    for n in ['00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/n,hist/n)
    p=APP/'00_START_HERE.md';value=p.read_text('utf-8').replace('版本0.33','版本0.34',1);lines=value.splitlines(keepends=True);lines.insert(4,'2026-11-28 R041零生成同預定SE/F03來源比較：舊中點刀寬25.660px、現行14.183px，固定網格13.600px；不同歷史生成／AA混雜，不判拆層因果或美術接受。METHOD0.29沿用。[新舊來源](http://127.0.0.1:8765/viewer/#version=R041-B&direction=SE&frame=0&inspection=R041-pair) · [流程](evidence/experiments/R041/WORKFLOW.md) · [量測表](evidence/experiments/R041/measurements/REPORT.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';value=p.read_text('utf-8').replace('版本：0.28','版本：0.29',1);value+='\n## R041同姿勢來源診斷完成／下一個實作\n\n舊A中點25.660px，現B14.183px，B729設定精確重現R040；兩路各1458設定不作獨立樣本。METHOD0.29沿用，人物未改。下一輪：'+review['next']+'\n';p.write_bytes(value.encode())
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before);save(BASE/'checks/catalog-before-R041.json',catalog)
    for name,group,parent in [('A','A-old','R016-V002'),('B','B-current','R038-CANDIDATE')]:
        assert not any(v['id']=='R041-'+name for v in catalog['versions']);v=copy.deepcopy(next(v for v in catalog['versions'] if v['id']==parent));v.update(id='R041-'+name,label='R041 · '+('原F03完整持劍來源' if name=='A' else '現F03武器來源')+'／未改圖',artifact_kind='DIAGNOSTIC_HISTORICAL_SOURCE_COMPARISON',status='SOURCE_WIDTH_DIAGNOSTIC_ONLY',review_ready=False,owner_acceptance='NOT_REVIEWED',record='../evidence/experiments/R041/WORKFLOW.md',models={'image_model':None,'note':'本輪零生成；歷史模型資訊見父來源。'})
        f=copy.deepcopy(next(f for f in v['directions']['SE']['frames'] if f['id']=='F03'));f.update(image='../evidence/experiments/R041/inputs/'+group+'-final1254.png',diagnostic_only=True,source_only=False,verdict='HISTORICAL_SOURCE_MEASUREMENT_ONLY_ART_UNKNOWN',primary_label='原合成圖／本輪未改人物',note='同預定姿勢的歷史來源對照；不同生成／AA混雜，非拆層因果勝率。',diagnostics=[{'id':'R041-pair','label':'新舊部件／同座標同3倍裁窗','image':'../evidence/experiments/R041/previews/component-same-window-pair.png'},{'id':'R041-final-pair','label':'新舊原成圖／同裁窗','image':'../evidence/experiments/R041/previews/final-same-window-pair.png'}]+[{'id':'R041-'+lane,'label':label,'image':'../evidence/experiments/R041/previews/'+group+'-'+lane+'-measured1254.png'} for lane,label in [('component','完整部件／截線'),('final','原成圖／逐側可見邊')]],sources=[{'label':n,'path':'../evidence/experiments/R041/'+n} for n in ['WORKFLOW.md','STATISTICS.md','measurements/REPORT.md','contracts/trial-v1.json','outcome.json']])
        v['directions']={'SE':{'status':'原F03來源診斷／非正式採用','playback_allowed':False,'note':'只比較F03，未新增逐格動畫','frames':[f]}};catalog['versions'].append(v)
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R041/'
    for key,stage,frame,outs in [('S01-PLAN','design','CLIP',['contracts/trial-v1.json','reviews/astra-support.json']),('S02-REVIEW','frame_review','F03',['measurements/REPORT.md','checks/replay.json','reviews/astra-results.json']),('S03-ARCHIVE','archive','CLIP',['WORKFLOW.md','outcome.json'])]:
        e={'event_id':'R041-'+key,'round_id':'R041','actor':'root+existing Astra','action':'atk01','direction':'SE','frame':frame,'stage':stage,'execution':'DONE','verdict':'REVIEW','operation':'同預定F03新舊完整來源比較；人物未改，無新動畫','reason':'先定位歷史輪廓差，再選實作，禁止將混雜來源當拆層因果','inputs':[prefix+'checks/input-provenance.json'],'outputs':[prefix+n for n in outs],'checks':[{'name':'replay','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'art_acceptance','verdict':'UNKNOWN','source':prefix+'reviews/astra-results.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';src=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md'),('-widths','measurements/REPORT.md')]:src['sources'].append({'method':'R041'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(src,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as workflow_build;workflow_build(APP)
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-081' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-081','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R041_SAME_INTENDED_POSE_HISTORICAL_SOURCE_WIDTH_DIAGNOSIS','method_after':'0.29',**counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print(json.dumps(counts))
if __name__=='__main__':main()
