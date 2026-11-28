"""Document the supported local order change; full NW remains a separate trial."""
from datetime import datetime,timezone
import json,sys,shutil
from prestudy import BASE,APP,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    c=read(BASE/'checks/composition.json');assert c['diffs']['B_C']['RGBA_changes']==0 and c['diffs']['C_D']['RGBA_changes']==13 and c['diffs']['D_E']['RGBA_changes']==19
    save(BASE/'reviews/astra-art.json',{'source':'Actual existing /root/astra_art_review final response, root transcription','status':'RETAIN_E_AS_LOCAL_NW_F07_BASELINE','actual_views':'B/D/E native; all3background4xshoulderboards and512wholebody','observed':'B/C/D show sharpbluecloth tip into silverface; E eliminates identifiabletriangulargap and silverlower-rightrejoinsoriginal darkedge. Sleeve continuesalongoutside.','not_observed_new':'No newhardmetalledge,clothcut orfloatingcap inreviewedthreebackgroundstills','remaining':'Originalshortpurpleedgeatshouldertop; B/E differencevery smallat512','attribution':'C→D socket13points doesnotremove tip;D→E front19points restores3locatedsilverpoints. Bothfinalalpha0difference;A→Balpha684changed.','next':'NewNW8contract withoriginalBODYcaps,onlyF07E,otherremainingordersunchanged. Recheckeveryphase, F05outerretraction andF06→F07→F08.','actual_3D_depth':'UNKNOWN','live1x':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED'}})
    counts={'image_calls':0,'new_raws':0,'fixed_cells':1,'control_compositions':4,'art_candidates':1,'PNG_exports':5,'PNG_unique_contents':4,'source_pixels_reassigned':856,'source_RGBA_value_edits':0,'whole_component_xy_edits':0,'new_derived_source_layers':2,'BODY_partition_uint16_reconstruction':True,'B_C_RGBA_changes':0,'C_D_socket_RGBA_changes':13,'D_E_front_RGBA_changes':19,'C_D_alpha_changes':0,'D_E_alpha_changes':0,'direct_depth_source_points':3,'nearest_extension_used_at_these_points':0,'unit_tests_passed':3,'AI_local_cases_reviewed':1,'AI_local_candidate_supported':1,'owner_cases_reviewed':0,'owner_accepted_directions':0,'full_direction_candidates':0}
    save(BASE/'outcome.json',{'status':'LOCAL_E_SUPPORTED_FULL_NW_PENDING_NEW_TRIAL','method_used':'0.34','method_after':'0.35','counts':counts,'interpretation':'Actualpartition path isdirect3Dsurfacefront, not32pxnearestfailure. Artocclusionmismatch addressed byverifiedoldcapcore order, not claimingproxy physicallywrong.','changes':'B→C ownershiponly exact; C→Dsocket andD→Efront effects separated;onlyE localcandidate','remaining':['856coreexcludes darkrim/mixedboundary; no completecap extractionclaim','Commonpurpleedge, originalhand/boot/gripunknowns','Live1xsubjectiveflow andphysicalclothdepthUNKNOWN','OtherNWphases not covered by thislocalapproval','AuthorNOT_REVIEWED'],'roles':{'root':'Trace/replaypriorclassification,preregistermask/fivegroups,exactexport/check,sourceattribution,docs/viewer','Astra':'Existingreadonlymaskpreflight and3backgroundlocalvisualreview','Luna':'Existingrole notinvoked;0imagecalls','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'journal':'DEFER_COMBINE_WITH_NW_DIRECTION_RESULT: L050alreadycoverspartition mechanics; share distinctdirectclassification/fullphase outcome afterR050ifuseful','next':'R050 independentlyfreezeall8NWsourcepolicy:topoff eachphase,F07Eonly,othersoriginalsurvivororder;preflightactualsourceandfullorder beforeexport.','owner_review':{'status':'NOT_REVIEWED'}})
    text(BASE/'WORKFLOW.md','''# R049：NW回收格，只調整原甲核心的疊序

文件ID：LAYER-R049-WF｜2026-11-28｜局部E候選有AI靜格支持；作者尚未驗收。使用METHOD0.34，方法後0.35。

| 步驟 | 操作與結果 | 改善／不足 |
| --- | --- | --- |
| 1 接上輪阻擋 | 讀治理、R048及實際main f7fed92；上輪16對照、L052與門檻改善為進展。 | 本輪只NW/F07，沒有將所有肩甲批次換序。 |
| 2 追完整臂 | 反推整層平移[-24,-13]，三原生點回到(655,553)/(655,555)/(656,557)。完整右臂與front色值相同，front+back原值還原完整臂。 | 藍色在完整來源是連續袖布；尖角形狀出於分片邊界與甲相疊。 |
| 3 查直接3D身份 | 三點原guide均front255，id11右上臂位於id5右肩甲之前。 | 32px近鄰與同距取後側都沒有參與這三點；不能把初始可疑近鄰假說當成實測原因。簡模深度不證明生成衣料真實深度。 |
| 4 原Astra核甲面 | 現行R016 BODY搜尋窗[595,518,640,560)、種子(621,538)，固定alpha>=200、均色>=85、色差<=40，連通856點。 | 遮住或未觀測部位不推估；只取可辨銀面，暗框、混邊、髮領留BODY。 |
| 5 先凍結5組 | A原新甲、B撤新甲、C核心原位放回、D只跨袖座、E再跨右臂前景片；26來源hash，1候選預算。 | core/socket15點、core/front19點、兩者交集0；不能一次移過兩者再全歸因front。 |
| 6 精確分層重播 | 引用凍結R046 partition運算，不另複製；3標準unittest通過。BODY剩餘+核心逐頻uint16還原；C與B逐byte相同。 | 原值搬層不是補畫，也不表示衍生圖層沒有改。 |
| 7 分段跨序 | C→D實改13點，尖角仍在；D→E實改19點，三定位點回銀灰；兩次最終alpha差0。 | 支撐外差0，實際數不等同可能支撐點數。沒有輸出後修alpha。 |
| 8 三底與512 | 原Astra看原生B/D/E、三底4倍與512全身：E尖角消失，未見新硬甲邊、切袖或浮甲。 | 原短紫邊仍在；512差異小。只支持局部疊法，真3D與live觀感未知。 |
| 9 同一viewer與封存 | A..E單格狀態、實際圖層與原生追查連回舊入口，不能連播成完整NW。 | 原64格不換；程式、AI、作者接受分欄，凍結後更正追加。 |
| 10 繼續整方向 | R050另立八相位契約：每格舊甲來源，只有F07使用E，其他存留層原序。 | 需全相位再次核髮領、袖根、甲紋、F05退縮與F06→F07→F08；本輪未放行。日誌等整向結果，避免重複L050抽層主題。 |

```mermaid
flowchart TD
A["R048 F07切甲／追完整臂與位移"] --> B["三點直接3D前景／非近鄰延伸"]
B --> C["現行BODY銀面856點／26來源凍結"]
C --> D["C原位重播B逐byte相同"]
D --> E["跨袖座13點／尖角仍在"]
E --> F["再跨右臂前景19點／尖角消失"]
F --> G["局部候選保留／作者尚未驗收"]
G --> H["R050另立NW八格來源與遮擋契約"]
```
''')
    text(BASE/'STATISTICS.md','''# R049 分母與界線

一個固定NW/F07案例，4控制A/B/C/D、1局部E候選，5張1254透明PNG、4份不同檔案內容（B=C）。0模型呼叫、0raw、0完整方向候選；不是5次生成。原完整臂、手與劍保留且整層位移0改。

現行BODY金屬核心856點，alpha242–255，bbox[597,520,637,558)。兩張衍生來源為BODY剩餘及核心，原值沒有編輯；逐頻uint16相加還原原BODY。引用R046相同partition運算，標準3測試通過，只驗運算不認證解剖。

A→B撤新甲1829點RGBA改變，其中alpha684；B→C原位分層0；C→D移過袖座實改13點（可能交疊15）；D→E移過front改19點（可能交疊19）。core/socket與core/front交集0；兩次改序的最終alpha變動均0。數值不當人眼缺陷個數。

三原生點直接有右上臂id11和肩甲id5的深度分類，近鄰延伸使用0點；這不是三個獨立姿勢或真實衣物深度證明。原Astra看一個局部候選三底，支持E去可辨尖角、未見新增切袖，原紫邊保留且512差異小。一倍速品質UNKNOWN、作者NOT_REVIEWED、接受0。完整NW另立R050，不把單格靜圖覆核等同整向放行。
''')
    text(BASE/'ASSESSMENT.md','''# R049 改善與未解決

R048單純撤頂造成的NW/F07藍三角，在保留全部完整右臂來源的前提下，能以原BODY可辨銀面核心越過front消除。原位分層精確重播，袖座與front的改序分開，所以尖角改善可歸到後者19點，並非全部32點或撤新甲本身。原Astra在三底看圖支持E作局部基準，未見新增硬甲邊／切袖。

三切點是簡模當地直接前景，不能怪32px延伸。簡模右上臂與肩甲的當地深度雖能重播，AI衣甲的實際三維關係仍未知；本輪只裁決保留來源下較可讀的局部疊法，不宣稱修正了真實3D。

核心不是完整外甲，原深邊與混邊留BODY；短紫邊仍在，512改變很小。既有掌足、握持與隱蔽骨長不變。若只把E插進原新甲F06/F08仍可能產生設計落差，因此不在本輪替換動畫。R050另凍結每相位沿舊甲的方向政策，逐相位驗存留層，F07才用E。全方向未驗、作者尚未驗收。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.34' in s;s=s.replace('版本：0.34','版本：0.35',1);s+='''\n## 0.35 先追分類路徑，再分開跨過的遮擋層（R049）

切片異常先反推既有整層定位，讀實際深度種子、零件身份與直接／延伸類別，再指認可能原因。R049三點都在簡模直接front，右上臂id11位於肩甲id5前，沒有使用32px近鄰。簡模重播不能證明AI衣甲真實深度；診斷不能把尚未驗證的近鄰假說寫成結論。

以已確認現行BODY甲面原值抽層時，核心跨過多層須逐層分開比較。R049原位C重播B逐byte相同；移過socket改13點但尖角仍在，再移過RIGHT-front改19點才消除。核心與二者支撐15／19點、交集0，支撐數與真正像素差異分開。遮罩固定，不依候選調到過關；混邊／暗框留原BODY。

本格E三底靜格有局部支持，短紫邊及其他未知保留；只是一格可用基準。完整方向另立全相位來源／遮擋契約，不能把單格AI通過當整向接受。[流程](evidence/experiments/R049/WORKFLOW.md) · [統計](evidence/experiments/R049/STATISTICS.md)。\n''';p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.35.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.40','版本0.41',1).replace('狀態R048來源門檻改善／NW擴向停止／正式接受0','狀態R049 NW/F07局部疊序候選／正式接受0',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R049：NW/F07原甲856點核心原位抽層重播一致；跨袖座13點仍有尖角，再跨右臂前景片19點才消除。局部E三底有AI支持，作者尚未驗收；R050另立NW8來源政策。[流程](evidence/experiments/R049/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.35','版本：0.36',1).replace('[METHOD.md](METHOD.md) 0.34','[METHOD.md](METHOD.md) 0.35');s+='\n## R049局部E有支持／R050全NW政策待驗\n\n三點非近鄰分類問題；原位分層精確重播後，分開跨socket和front，E去尖角有三底靜格支持。下一輪每相位沿原BODY甲，只F07使用E，需另核完整NW袖根／髮領／甲形與原745ms／首尾，不能只把E插進原新甲動畫。\n';p.write_bytes(s.encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R049/'
    for key,stage,verdict,outputs,operation in [('S01-SOURCE','design','PASS',['prestudy/source-trace.json','checks/direct-depth-part-ids.json','contracts/trial-v1.json','reviews/astra-preflight.json'],'追三點直接深度與26來源，固定856點核心及四控制一候選'),('S02-COMPOSE','compose','PASS',['checks/composition.json','checks/unit-tests.json','composites/E.json'],'原位抽層重播後，分開跨袖座13點與front19點'),('S03-REVIEW','frame_review','REVIEW',['reviews/astra-art.json','outcome.json'],'三底靜格支持E局部去尖角；紫邊保留、作者尚未驗收'),('S04-ARCHIVE','archive','REVIEW',['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json'],'封存一格候選，R050完整NW另立契約；日誌待整向結果避免重複')]:
        e={'event_id':'R049-'+key,'round_id':'R049','actor':'root+existingAstra','action':'atk01','direction':'NW','frame':'CLIP' if stage=='archive' else 'F07','stage':stage,'execution':'DONE','verdict':verdict,'operation':operation,'reason':'區分來源、原位分層、袖座與front改序；局部AI支持不當整向或作者接受','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+n for n in outputs],'checks':[{'name':'source_partition_and_order','verdict':'PASS','source':prefix+'checks/composition.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R049'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R049_NW_F07_ORIGINAL_CORE_FRONT_ORDER_LOCAL_SUPPORTED','method_after':'0.35','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R049_DOCUMENTED_ONE_LOCAL_E_METHOD0.35')

if __name__=='__main__':main()
