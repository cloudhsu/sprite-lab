"""Record the negative result and adopt a source-order gate, not an art repair."""
from datetime import datetime,timezone
import shutil,sys,json
import numpy as np
from PIL import Image
from prepare import BASE,APP,ROOT,DIRS,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    index=read(BASE/'inputs/source-index.json');rep=read(BASE/'checks/representative.json')
    case=next(v for v in index['topology_frames'] if v['direction']=='NW' and v['id']=='F07');r=read(APP/case['recipe']);points=[]
    for x,y in [(631,540),(631,542),(632,544)]:
        vals={}
        for layer in r['layers']:
            im=np.asarray(Image.open(APP/layer['source']).convert('RGBA'));px,py=layer['paste_xy'];vals[layer['id']]=im[y-py,x-px].tolist()
        assert vals['RIGHT-back'][3]==0 and vals['SHOULDER-SOCKET-below-sleeve'][3]==0
        assert vals['RIGHT-front'][3]>=250 and vals['BODY-old-pauldron-cleared'][3]>=245
        points.append({'xy':[x,y],'sources_RGBA':vals})
    assert points[0]['sources_RGBA']['BODY-old-pauldron-cleared']==[108,101,110,253]
    assert points[0]['sources_RGBA']['RIGHT-front']==[70,72,101,252]
    save(BASE/'checks/native-front-intrusion.json',{'status':'PASS_SOURCE_ATTRIBUTION_NOT_ANATOMY','selection':'Existing Astra visually identified sourcepoints; root reads actualnativeRGBA independently','points':points,'inference':'Opaque blue contribution at these silver BODYcap positions is RIGHT-front, not back or socket. Correct3Ddepth remains UNKNOWN.','view':'diagnostics/NW-F07-failed-prefix-teal.png'})
    classification={'N':{'F03':'KEEP_NEW_CAP','F05':'RETAINED_OLD_CAP_REQUIRES_OWN_PHASE_TRIAL'},'NE':{'F03':'RETAINED_OLD_CAP_PREVIOUS_R047_POLICY','F05':'RETAINED_OLD_CAP_PREVIOUS_R047_POLICY'},'E':{'F03':'KEEP_NEW_CAP','F05':'KEEP_NEW_CAP'},'SE':{'F03':'KEEP_NEW_CAP','F05':'KEEP_NEW_CAP'},'S':{'F03':'KEEP_NEW_CAP','F05':'KEEP_NEW_CAP'},'SW':{'F03':'NOT_APPLICABLE','F05':'NOT_APPLICABLE'},'W':{'F03':'NOT_APPLICABLE','F05':'NOT_APPLICABLE'},'NW':{'F03':'RETAINED_OLD_CAP_VISIBLE_IN_REPRESENTATIVE','F05':'RETAINED_OLD_CAP_VISIBLE_IN_REPRESENTATIVE'}}
    save(BASE/'reviews/astra-final.json',{'source':'Existing /root/astra_art_review actual final response; root transcription','status':'STOP_NW_DIRECTION_EXPANSION_AND_RETAIN_DIAGNOSTICS','representative_cases':classification,'NW_unique_phase_views':7,'NW_phase_observations':{'F01_F08':'Narrow oldcap connects collar/sleeve; F08 reusesF01','F02':'Raisedelbow oldcap identifiable byhair/collar','F03':'Overhead oldcap loweredge identifiable','F04':'Forwardstep cap retained underhair/collar','F05_F06':'Oldcap connects upperback','F07':'BODY andBODY+SOCKET intact;RIGHT-front adds sharpblue triangle across metal; originaltop coversit. No continuous sleeveedge supporting thisparticular cut observed.'},'NW_F05_alpha13':'Bright top contour retracts to narrower oldcap outeroutline; no newly seen hair/collar or sleeve-root hole. Distinct fromF07 blue overlap.','zero_flag_counterexamples':['E/F05','SE/F05'],'scope':'Recognizable visible source and compositingorder, not physical3Ddepth or all64 anatomy','live1x_subjective_motion':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED'},'next':'Fresh contract for NW/F07 oldcap/front occlusion and actual split-mask ownership; exactsource-order control before any direction expansion.'})
    save(BASE/'reviews/astra-nw-preflight.json',{'status':'REJECTED_NW_EIGHT_PHASE_SOURCE_POLICY','trial_sha256':sha(BASE/'contracts/trial-v1.json'),'existing_role':'/root/astra_art_review','all_unique_BODY_cap_sources_identifiable':7,'remaining_full_stack_usable_all_phases':False,'blocking_phase':'F07','reason':'RIGHT-front sharp triangle cuts oldBODYcap after socket. Originalnewtop hid the overlap.','full_NW_candidate_export':'NOT_RUN','source':'reviews/astra-final.json','owner_review':{'status':'NOT_REVIEWED'}})
    counts={'image_calls':0,'new_raw_source_images':0,'new_raster_source_layers':0,'topology_records':64,'original64_layer_placements':327,'representative_controls':16,'representative_ablation_diagnostics':12,'not_applicable_cases':4,'additional_failed_preflight_cases':1,'additional_control_PNGs':1,'additional_ablation_PNGs':1,'total_control_PNG_exports':17,'total_ablation_PNG_exports':13,'total_composition_PNG_exports':30,'full_direction_policy_candidates':0,'new_NW_APNGs':0,'source_RGBA_edits':0,'source_placement_edits':0,'program_unit_tests_passed':5,'program_support_or_replay_violations':0,'representative_high192_to_low16_flagged_cases':sum(v.get('high192_to_low16_flags',0)>0 for v in rep['rows']),'AI_representative_cases_reviewed':16,'AI_NW_unique_phases_preflight_reviewed':7,'AI_blocking_phase_found':1,'AI_zero_alpha_flag_but_lost_armor_cases':2,'owner_cases_reviewed':0,'owner_accepted_directions':0}
    assert counts['representative_high192_to_low16_flagged_cases']==6
    save(BASE/'outcome.json',{'status':'DEPENDENCE_GATE_IMPROVED_NW_EXPANSION_STOPPED','method_used':'0.33','method_after':'0.34','counts':counts,'observed':['N/F03 requires topcap butN/F05 retains visibleBODYcap; directionalone insufficient','E/F05 andSE/F05 lose recognizable metal withzero alpha-retreatflags; opaquenessnotidentity','W/SW representativefourcases have no namedcap; protect theirlast RIGHT-front','NW all7uniqueBODYs havecap, butF07 surviving order cuts silverface; preflight rejectsone-direction omission'], 'improvement':'Gate now requires actual retained component plus the complete surviving order at every phase. Named-source selection prevents positional arm deletion.','not_an_art_improvement':'No new NW fullclip or accepted frame. Failed preflight retained; export_nw.py written but NOT_RUN and requires unavailableapproval.','roles':{'root':'Preregister683sourcefiles,64topology,16representative pairs/NA,5unittest, failedprefix andnativeattribution,viewer/docs/devlog','Astra':'Existingreadonlysource/phase reviewer foundF07 blocker, independently classifies16cells','Luna':'Existingrole notinvoked thisround','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'remaining':['NW/F07 armfront/capdepth and split-mask responsibility need freshsinglefactortrial','N/F05 separate oldcap/sleevejoin policy nottested','Otherphases ofN/E/SE/S have topology only, notartvalidation','Hands/feet/gripaxis/occludedproportion unknowns remain','Live1x subjectivequality UNKNOWN; authorhasnotreviewed'], 'next':'R049 freezeNW/F07 originalprefix vs oldcap-front placement/mask ownership beforerepair, thenfullNW whenallphasegate satisfied. Laterintegrate8direction64frame diagnostic withperphase policy; do not blanketdeletecaps.','owner_review':{'status':'NOT_REVIEWED'},'generation_hold':'Activebyteunchanged; R043moderationstop respected,0retry0alternateimagecalls','journal':'L052 one story: sourceexists is not same as usable afterfullocclusion; negativecrossphase result andzeroalpha counterexamples.'})
    text(BASE/'WORKFLOW.md','''# R048：有肩甲來源，還要通過完整疊序

文件ID：LAYER-R048-WF｜2026-11-28｜方法改善0.33→0.34；NW整向候選停止，作者尚未驗收。

| 步驟 | 實際操作與證據 | 改善／不足 |
| --- | --- | --- |
| 1 讀現況 | 治理、registry、METHOD0.33、R047與舊回饋；上輪NE八格候選與L051為實際進展。 | 不把NE五層套其他方向；原掌足問題繼續保留。 |
| 2 先固定範圍 | 契約固定8向F03/F05共16格，12個有指定頂甲才撤，W/SW四格NA；683輸入hash、64格拓撲。 | 64是來源盤點，不是64美術通過。實際327貼放，W/SW與NW不同相位層數也變。 |
| 3 保護部件身份 | 只按NEW-PAULDRON-above-sleeve身份選層，缺席不動、重複拒絕；5個標準unittest。 | 不能用layers[-1]刪層，W/SW末層可能是RIGHT-front持劍臂。 |
| 4 實際指定撤層 | 16控制、12撤甲診斷；保留RGBA、xy及存留層相對順序。差分與alpha警示均留檔。 | 所有控制重播RGBA差0、差分不出被撤來源支撐；這不是美術正確。 |
| 5 逐格看剩下什麼 | 原Astra實看16格。N/F03失銀甲，F05仍有舊甲；E/SE/S六格依賴新甲；NE兩格符合R047。 | 同方向也不同。E/F05與SE/F05警示0仍失甲；布面不透底不能代替部件身份。 |
| 6 條件擴NW前預審 | 每相位看BODY與新甲，七個不同姿勢皆可辨舊甲。 | 進一步按完整存留疊序重播，F07的RIGHT-front銳角切入舊甲銀面；原新甲原來遮住此片。 |
| 7 按契約停止 | 不執行已寫好的export_nw.py，不輸出NW8候選或APNG。另在輸出前追加AD001，允許F07兩張診斷。 | 這是預審失敗，不偽裝成一個成功動畫；也沒有邊看邊改mask、層序或像素。 |
| 8 保存反例來源 | F07控制/撤甲、BODY→SOCKET→RIGHT-front→新甲四累加；三底同窗。三原生點獨立讀RGBA。 | 指向RIGHT-front，袖座與RIGHT-back該三點alpha0。實際三維布深度仍未知，不直接判全袖應在後。 |
| 9 分清警示 | NW/F05的13個高alpha退縮點是較亮頂甲外輪廓縮回；AI沒見內端斷接。 | 不等同F07的內側布片切甲；閾值只能導向看圖，不能單獨去留。 |
| 10 同一入口 | 控制/撤層代表格及NW/F07失敗前綴進既有viewer，非連續F03/F05禁止動畫。 | 原NE完整八格仍可播；原64PNG及catalog原版本不替換。 |
| 11 記錄與日誌 | 方法補完整存留疊序門檻、保留失敗。擬整理為L052，以真實反例寫一個新主題，六圖文同層。 | 藝術候選0、模型呼叫0；作者尚未驗收，一倍速品質未知。 |

```mermaid
flowchart TD
A["64格拓撲／16格代表對照"] --> B["12指定撤甲／4無甲NA保留臂"]
B --> C["辨剩下的金屬／布面與相位差異"]
C --> D["NW七姿勢BODY都有舊甲"]
D --> E["完整存留疊序：F07右臂前景片切銀面"]
E --> F["停止NW8候選／追加失敗診斷"]
F --> G["原生來源歸層／方法0.34／擬整理為L052"]
G --> H["新契約才試接合修正／作者尚未驗收"]
```
''')
    text(BASE/'STATISTICS.md','''# R048 統計與分母

683個hash輸入是來源證據；64格只盤點配方，327次貼放不是327獨立樣本。各方向8格層數：N/NE/E/SE/S皆6；SW為3/3/3/3/3/3/2/3；W為2/3/3/3/3/2/2/2；NW為5/6/6/6/5/5/6/5。層數依相位，不能由F03/F05外推。

代表範圍16格控制、12指定撤甲診斷、4無指定甲NA。控制16PNG、撤甲12PNG，共28；額外NW/F07預審失敗另存1控制與1撤甲，最終17控制＋13撤甲＝30PNG，17不同格位。不是30產圖或13修補候選。

零產圖呼叫、零新raw、零新部件、零來源RGBA／位置編輯；NW整向政策候選0，NW動畫包裝0。export_nw.py只編寫，因預審拒絕未執行，不能記成八格新成果。原64PNG不改。

5個標準unittest通過，只驗指定來源選層、W/SW保臂、NW保完整臂、順序與深拷貝。控制RGBA重播／差分支撐外違反0。12代表撤層中6格有alpha192降至16的點；另外6格沒有。E/F05與SE/F05這2格屬後者，AI卻判定甲面消失；不是人體真值資料集或可外推的偵測敏感度。

AI實看16代表格；NW七獨特姿勢預審另發現F07阻擋1格。F05退縮13點與F07布片切甲分開。F07三原生點只作來源歸因，不是三個解剖學樣本。使用者人工檢視0、接受方向0；一倍速主觀品質UNKNOWN，作者狀態NOT_REVIEWED。

不從零生成呼叫推算金錢、工時或普遍成功率。程式通過、AI看出阻擋、流程改善與美術接受分欄。
''')
    text(BASE/'ASSESSMENT.md','''# R048 改善與下一步

本輪改善了擴向門檻，沒有交付新的NW完整動作。三個證據互相補足：N/F03與F05需要不同來源決策；E/F05及SE/F05即使沒透底警示仍可能失去肩甲；NW/F07雖有完整BODY舊甲，在最後存留右臂前景分片之下卻會被切入。

NW/F07三點BODY銀色、RIGHT-front藍色近不透明，RIGHT-back與SOCKET全透明；原新甲最後覆上後切角消失。這支持「單純整向撤甲」有新遮擋缺陷，尚不足以決定整支袖布的真實三維前後。F05的13個退縮點僅在頂與外弧回縮，不能和F07混作相同錯誤。

下一個有界對照聚焦NW/F07：先固定完整臂父圖與front/back分片mask，確認三角片在投影／遮擋契約中的身份；再比較保留原序與只把已確認舊甲置於front之後。沿R046先原位分層精確重播、再只改一因素，不改像素掩蓋問題。這是下一輪提案，本輪未執行，也不能直接批次套到所有NW格。

只有每相位完整存留疊序均可用，才恢復NW八格政策候選；再整合八方向64格的條件配方、固定錨點、原時長與原首尾回用。NE已有R047候選，其餘方向原版保留。掌足／握持／隱蔽骨長等問題依原狀記錄，作者尚未驗收。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.33' in s;s=s.replace('版本：0.33','版本：0.34',1);s+='''\n## 0.34 來源可見與完整存留疊序分開把關（R048）

可辨的原部件只是第一關。每格還要依原序重播所有存留層，檢查臂前後分片、袖座、頭髮／領口會如何覆蓋它；只看BODY或舊甲單層不能批准整方向。R048 NW七姿勢BODY都有舊甲，但F07的RIGHT-front藍色銳角切銀面，原頂甲遮住此片，所以撤頂政策在候選輸出前停止，保留失敗診斷。

指定來源以身份選取，缺席記NA不改圖，重複身份拒絕；禁止以最後一層或固定層數判斷。R048 W/SW代表格末層是持劍臂，完整64配方的層數也隨相位改變。N/F03需新甲但F05仍有舊甲，同方向不能自動同政策。

alpha退縮警示只作看圖索引。E/F05、SE/F05警示0卻失去可辨甲面，因暗布仍不透底；NW/F05少量外緣退縮也不等同內端斷接。部件身份、可見接合、完整存留疊序與alpha支撐分欄。失敗後另立契約才修遮罩或改序，不在凍結對照內反覆調到通過。[流程](evidence/experiments/R048/WORKFLOW.md) · [統計](evidence/experiments/R048/STATISTICS.md)。\n''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.34.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.39','版本0.40',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R048完成16代表格來源對照（12撤甲／4NA）及64格拓撲。NW/F07完整疊序露出手臂切甲，按契約停止NW8候選，方法0.34增加存留層遮擋門檻；作者尚未驗收。[失敗證據](evidence/experiments/R048/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.34','版本：0.35',1).replace('[METHOD.md](METHOD.md) 0.33','[METHOD.md](METHOD.md) 0.34');s+='\n## R048 擴向前查完整存留疊序／下一輪NW F07\n\n16代表格12撤甲、4NA；NW/F07的RIGHT-front切入原BODY舊甲，因此本輪NW整向候選0。下一輪先立新契約確認完整臂分片及舊甲疊序，原位重播後才單因素改序，通過全部相位才擴NW8，後續條件整合八方向64格。N/F05另需單格核來源，E/SE/S代表格保留新甲；64盤點不當人體通過。\n';p.write_bytes(s.encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R048/'
    def event(key,direction,frame,stage,verdict,outputs,operation):
        e={'event_id':'R048-'+key,'round_id':'R048','actor':'root+existingAstra','action':'atk01','direction':direction,'frame':frame,'stage':stage,'execution':'DONE','verdict':verdict,'operation':operation,'reason':'按真實部件與完整存留遮擋判斷，不把程式通過或BODY有甲當整向接受','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+n for n in outputs],'checks':[{'name':'source_replay','verdict':'PASS','source':prefix+'checks/representative.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    event('S01-DESIGN','NW','CLIP','design','PASS',['contracts/trial-v1.json','inputs/source-index.json'],'64格來源盤點，先凍結16代表格／12撤甲與4NA；NW擴向需獨立預審')
    for row in rep['rows']:
        d=row['direction'];f=row['frame'];name=d+'-'+f
        outputs=['composites/REPRESENTATIVE/'+name+'-CONTROL.json','diagnostics/'+d+'-F03-F05-source-dependence.png']
        if row['applicable']:outputs.append('composites/REPRESENTATIVE/'+name+'-OMIT.json')
        event('S02-'+name,d,f,'compose','PASS' if row['applicable'] else 'NOT_APPLICABLE',outputs,'指定新甲撤層診斷' if row['applicable'] else '無指定新甲，全部原層保留；不刪最後持劍臂')
        event('S03-'+name,d,f,'frame_review','REVIEW',['reviews/astra-final.json','checks/representative.json'],'逐格分辨保留的甲面與暗布，AI只核來源可用性，作者尚未驗收')
    event('S04-STOP-NW-F07','NW','F07','frame_review','FAIL',['contracts/AD001-failed-preflight-evidence.json','checks/failed-preflight.json','checks/native-front-intrusion.json','reviews/astra-nw-preflight.json'],'NW擴向預審失敗：RIGHT-front銳角切甲；停止8格候選，另存兩張失敗診斷')
    event('S05-ARCHIVE','NW','CLIP','archive','REVIEW',['outcome.json','WORKFLOW.md','STATISTICS.md','ASSESSMENT.md'],'封存16代表對照與F07阻擋；方法改善但NW整向候選0，作者尚未驗收')
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R048'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R048_SOURCE_DEPENDENCE_AND_FULL_STACK_GATE_NW_PREFLIGHT_STOP','method_after':'0.34','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R048_DOCUMENTED_METHOD0.34_NW_CANDIDATE0')

if __name__=='__main__':main()
