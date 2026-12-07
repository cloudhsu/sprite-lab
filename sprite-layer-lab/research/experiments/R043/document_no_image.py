"""Keep tool non-return distinct from source quality and paired art evidence."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def text(p,v):
    with p.open('x',encoding='utf-8') as f:f.write(v.strip()+'\n')
def main():
    job=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01';execution=read(job/'selected-no-image-execution.json');assert execution['attempted_image_tool_calls']==1 and execution['returned_images']==0;assert not (job/'raw.png').exists()
    counts={'image_tool_call_attempts':1,'returned_images':0,'no_image_attempts':1,'automatic_retries':0,'new_source_images_checked':0,'program_geometry_alert_images':0,'AI_source_rejected_images':0,'new_candidate_composites':0,'new_eightframe_direction_animations':0,'new_formal_frames':0,'owner_accepted':0,'pre_call_standard_suite':142,'new_guide_controls':3,'inherited_source_controls':8,'post_call_targeted_no_image_controls':2,'new_input_guide_planes':1,'guide_overlay_diagnostics':1,'historical_control_returned_images':1,'historical_control_geometry_rejected_images':1}
    save(BASE/'outcome.json',{'id':'R043-OUTCOME','status':'INPUT_MODERATION_BLOCKED_NO_IMAGE_EFFECT_UNOBSERVED','method_used':'0.30','method_after':'0.30',**counts,'tool_outcome':{'http_status':400,'code':'moderation_blocked','stage':'input','categories':['violence'],'request_id':execution['request_id']},'actual_role_model':'gpt-6-luna','backing_image_model':'UNKNOWN_NO_RESULT','guide_preparation':'Native1254projectedbladeuniformlycalibrated1.025034x,-0.514588deg, fullbaseedge within slot/root; inputonly','source_quality':'UNOBSERVED_NO_RETURN','reference_effect':'UNOBSERVED_NO_PAIRED_NEW_SOURCE','causal_limit':'Tool reports whole-requestcategory only, not whichreference orword caused it. No inference newguide fails or succeeds; no0/2source-qualityrate.','old64frames':'Existingcandidatesunchanged, not owneraccepted or newmethodverified','hold':'ACTIVE_R043_BUDGET0_NO_IMAGE_LIST_UPDATED','journal_decision':'DEFER_NEW_ARTICLE_NO_NEW_MODEL_OBSERVATIONS; retain publicationbrief and combine only with later comparable evidence if it becomes available','next':'Continue safe work on existing layer assets without repeating or altering this blockedrequest. R043modelcomparison remainsunobserved; anyfuturetooluse requires its own authorizedscope andpreflight, no safeguard workaround.','goal_status':'ACTIVE_FULL_SCOPE_UNFINISHED'})
    text(BASE/'WORKFLOW.md','''
# R043：同畫布導引完成，產圖步驟未回圖

文件ID：LAYER-R043-WORKFLOW｜2026-11-28｜一次工具請求／0回圖；來源與參照效果無觀測。METHOD0.30沿用。

1. 讀AGENTS、Lab規範、registry、現METHOD0.30、R042實測及Astra建議。上一輪有真實原圖／清底／錯長度證據與推送，列PROGRESS。既有64格仍是候選，不能算新方法八方向驗證。
2. 固定R042前三參照、3份保護mask、原BODY清底、全RIGHT／原層配方、位置8/10px及native/canonical alpha40。R042raw僅歷史對照，不重抽控制圖。新呼叫預算1、零retry。
3. 保留F02原3D網格與相機，原刃根投影約[555.32,540.50]、尖[571.67,349.43]。只校準輸入guide到原可見入口[559,533]及尖[574,337]，均勻1.025034倍、旋轉-0.514588度和平移；原投影、矩陣、9頂點全留。
4. 這是meshbasecenter到2D可見guardentry的代理校準，兩者語意不保證同一物理截面，沒有還原3D解剖或縮放模型回圖。det>0、兩奇異值相等，無鏡射／分段拉伸。
5. 複用原三角形Zbuffer，做中性單刃與1px外輪廓，完整斜向根部端面可見。根部四點約x552–566、y529–537；66個顯著像素在明列root遮擋區，非允許區0。只送透明native1254單刃，不送護手疊圖或5倍圖。
6. Astra實看兩native及兩5倍圖，確認兩刃緣進入原護手上緣、沒有第二條分離根部或穿出下方；原3px混色未知保留。這只准選ref4，未放行生成或認證成品。
7. 只替換ref4圖片及角色說明段。前三ref PNG、mask與blade_core逐位等於R042，其餘prompt文字逐字相同，diff留存。替代參考同時改閱讀倍率、人物上下文與輪廓表示，是一個政策bundle，不能分派各自因果效果。
8. 142項標準unittest通過，含3新guide及8既有來源控制。Astra精確核95bind及外test，root加review成96bind；guide與疊圖hash在final匯出denylist。既有Luna會話使用，未建立替代角色。
9. globalhold維持active，只加R043單job一次額度。write-once派送後，Luna核96hash及4refs，原樣執行函式。所有工具指定APP cwd，舊失效預設cwd不更改。
10. 實際turn01a21faf-2d89-75a0-beeb-98af887bfcf9、call_a9e6040fd7c442809e6a49a2d5282c8a，角色gpt-6-luna。服務回HTTP400、moderation_blocked、input階段、violence類別，request6326ab38-6c89-48bd-a626-c80c12e38f9e。沒有output_hint／圖片／raw.png／gui-result.json，沒有重試或改提示詞繞過此結果。
11. root獨立讀同一turn的唯一wrapper字面呼叫及錯誤textblock，核當時hash、4refs／prompt及原函式只有一個imagegen呼叫點。只保存選中事件，不抄整會話／base64。provider未回模型名，imagebackend仍UNKNOWN。
12. 成功取圖用的capture_call/close_hold不能假造raw紀錄。追加capture_no_image及close_no_image，保存selected-no-image-execution；不能把tool錯誤寫成一張失敗原圖。
13. 新增2個標準針對測試，驗no_image列表以外位元保留及重複關閉拒絕。這2項是呼叫後執行，與呼叫前142分開，不聲稱全套144重跑通過。
14. 收回R043額度，原hold前狀態只在no_image_trial_jobs追加R043；completed_trial_jobs最後有圖者仍R042。globalhold active、R043剩0，其他byte不變。沒有調整參照、重送或另換服務完成本請求。
15. 新來源品質、刃根／尖、長度、接縫、三格動作均NOT_RUN_NO_RETURN。A歷史回圖1且幾何退回，B未回圖，不相加作兩張幾何失敗，也不能計0/2美術成功率。
16. 重播校準guide與護手疊圖，原BODY、原64候選與完整部件仍保留。原檢視器只加輸入導引與工具未回圖狀態，沒有新模型來源／新合成或新動畫。
17. 本輪暫不新增L049或六張故事卡：已有輸入工程與工具狀態紀錄，沒有可比較的新模型觀測；不把服務拒絕單獨包成方法結論。待後續有真正可比資料再評估合寫，待稿brief放evidence，不登series、不占篇號。既有48篇／288圖維持。
18. 研究繼續，但不為繞過本次服務審核而變更此請求。後續可獨立處理既有圖層的透明邊緣／肩臂接合與回放；本參考替換的效果仍保持未知。工具狀態、來源品質與使用者接受分欄。

```mermaid
flowchart TD
A["同mask／前三ref；guide矩陣可重播"] --> B["Astra准guide與一次精確封包"]
B --> C["142呼叫前測試，96bind"]
C --> D["唯一工具請求：input moderation400"]
D --> E["0回圖；追加no-image證據與關額度"]
E --> F["B品質／參照效果無觀測，暫緩文章"]
```
''')
    text(BASE/'STATISTICS.md','# R043 統計與分母\n\n|項目|數值|\n|---|---|\n'+'\n'.join('|'+k+'|'+str(v)+'|' for k,v in counts.items())+'\n\n1工具嘗試≠1返回圖。B沒有圖，來源幾何／風格未檢查，既不是通過也不是來源失敗。A歷史1張／B0張不能當兩次美術樣本。142為呼叫前全套，2為呼叫後新handler針對測試；不聲稱全套144已執行。Guide與疊圖是輸入診斷，非AI產出。')
    text(BASE/'ASSESSMENT.md','''
# R043 可觀測結果與限制

有證據的是輸入準備：原3D投影可用無鏡射的等比變換校準兩個畫面錨點，完整根部端面在原slot/root例外內，輸入guide可重播。這不證明模型會跟隨guide，也不認證3D物理尺寸。

產圖服務在input審核階段回400/violence，沒有模型圖片。錯誤只對整份請求給分類，不能從單次事件判哪張參照或哪個字造成。R043對照實驗的模型觀測缺失；不能寫「guide改善失敗」、新畫法不合格、或以0/2描述品質。

追加無圖證據及單job關閉，與成功raw流程分開。全域hold仍active，沒有重送、改詞或換路來完成此被擋請求。本輪不新增日誌篇章，避免把無新模型資料單獨湊篇；完整workflow與待稿brief保留。既有48篇及作者稿不動。

新方法八方向驗證與作者接受仍未完成。下一個安全獨立工作先針對既有部件的透明邊緣／肩臂接合做零生成對照；這不會替R043補出不存在的模型結果。
''')
    hist=BASE/'history/before-entry-update';hist.mkdir(parents=True)
    for name in ['00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/name,hist/name)
    p=APP/'00_START_HERE.md';s=p.read_text('utf-8').replace('版本0.35','版本0.36',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R043同畫布單刃guide可重播，僅ref4參照bundle變更；一次工具請求被input審核以violence/400擋下，0回圖，品質與guide效果無觀測。額度已關0，暫緩新文章，原48篇保留。[輸入導引](http://127.0.0.1:8765/viewer/#version=R043-GUIDE&direction=SE&frame=0&inspection=final) · [流程](evidence/experiments/R043/WORKFLOW.md) · [統計](evidence/experiments/R043/STATISTICS.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf-8').replace('版本：0.30','版本：0.31',1);s+='\n## R043無圖：參照效果無觀測\n\n同前三ref／mask，只換ref4同畫布guide及角色段。142全套通過，guide准用，但一次服務input moderation400/violence未返回圖。R043額度關0，METHOD0.30沿用；新來源品質未知，不寫guide成功／失敗。本輪不新增日誌，保留待稿brief。後續先做既有圖層的透明邊緣與肩臂接合零生成工作，不改本請求繞過審核。既有64候選保留，非新方法八方向驗證。\n';p.write_bytes(s.encode())
    save(BASE/'publication-brief-deferred.json',{'status':'DEFERRED_NO_NEW_MODEL_OBSERVATIONS','next_post_id_not_allocated':True,'current_series_max':'L048','candidate_future_story':'Inputguidecalibration andsourcebehavior comparison only ifcomparableoutputs become available','actual_now':['Deterministicguideprepared','Oneinputmoderationblock, noimage','Noimageproof/closehandler2controls'], 'must_not_claim':['Guideeffectiveorineffective','Twoqualitysamples','Newsourcefail ornewframe','Toolproviderpolicybeyondthisrequest'], 'reason':'Avoidstandalone fillerarticle fromtoolnonreturn; fullresearchworkflow retained','external_posting':'NOT_PERFORMED'})
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R043/'
    for key,stage,frame,verdict,outs in [('S04-NOIMAGE','generate','F02','NOT_APPLICABLE',['attempts/R043-SE-F02-VISIBLE-BLADE-A01/selected-no-image-execution.json','contracts/hold-close-receipt.json']),('S05-UNOBSERVED','frame_review','F02','UNKNOWN',['outcome.json','ASSESSMENT.md']),('S06-ARCHIVE','archive','CLIP','UNKNOWN',['WORKFLOW.md','STATISTICS.md','publication-brief-deferred.json'])]:
        e={'event_id':'R043-'+key,'round_id':'R043','actor':'root+existingLuna','action':'atk01','direction':'SE','frame':frame,'stage':stage,'execution':'DONE','verdict':verdict,'operation':'唯一工具請求input moderation400，0回圖，來源品質無觀測，關閉額度','reason':'工具非返回不能算來源幾何失敗；不改請求或用guide冒充結果','inputs':[prefix+'contracts/preflight-v1.json'],'outputs':[prefix+n for n in outs],'checks':[{'name':'tool_non_return','verdict':'NOT_APPLICABLE','source':prefix+'attempts/R043-SE-F02-VISIBLE-BLADE-A01/selected-no-image-execution.json'},{'name':'source_quality','verdict':'UNKNOWN','source':prefix+'outcome.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';src=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:src['sources'].append({'method':'R043'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(src,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as workflow_build;workflow_build(APP)
    p=APP/'evolution.jsonl';assert not any(json.loads(v)['event_id']=='EV-085' for v in p.read_text('utf-8').splitlines() if v.strip())
    with p.open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-085','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R043_GUIDE_PREPARED_INPUT_MODERATION_NO_IMAGE_UNOBSERVED','method_used':'0.30','method_after':'0.30',**counts,'journal':'DEFERRED','record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print(json.dumps({'status':'R043_NOIMAGE_DOCUMENTED','returned_images':0,'source_quality':'UNOBSERVED','new_articles':0}))
if __name__=='__main__':main()
