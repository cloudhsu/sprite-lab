"""Record chronology and source-ownership improvement without claiming art acceptance."""
from datetime import datetime,timezone
import shutil,sys,json
from prepare import BASE,APP,read,save,sha

def write(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    comp=read(BASE/'checks/composition.json');seq=read(BASE/'checks/short-sequence.json');assert comp['changed_final_RGB_pixels']==99 and seq['exact_frame_decodes']==21
    counts={'fixed_cases':1,'image_tool_attempts':0,'returned_images':0,'generation_successes':0,'generation_failures':0,'generation_success_rate':'NOT_APPLICABLE_NO_CALLS','new_raw_layers':0,'original_composite_replays':1,'derived_RGB_candidate_layers':1,'derived_candidate_frame_variants':1,'clean_composite_exports':2,'layers_per_composite':5,'shared_layers_unchanged':4,'unique_composition_layer_rasters':6,'changed_source_RGB_pixels':99,'changed_final_RGB_pixels':99,'changed_alpha_pixels':0,'outside_mask_changed_pixels':0,'new_program_integrity_failure_candidates':0,'Astra_local_art_cases_reviewed':1,'Astra_local_improvement_cases':1,'Astra_remaining_defect_cases':1,'Astra_full_frame_passes':0,'human_review_cases':0,'human_defects':'UNKNOWN_NOT_REVIEWED','owner_accepted':0,'targeted_standard_unittest_tests':4,'diagnostic_sequences':2,'APNG_files':7,'exact_frame_decodes':21,'unique_sequence_frames':4,'logical_exposures':6,'new_full_eightframe_animations':0,'new_formal_frames':0}
    save(BASE/'outcome.json',{'status':'LOCAL_RGB_IMPROVEMENT_WITH_REMAINDER','method_used':'0.30','method_after':'0.31','counts':counts,'discovery':'Main visible lowercap purple belongs to SOCKET, including alpha255; initial PAULDRON/lowalpha hypothesis corrected before repair.','trial':{'sha256':sha(BASE/'contracts/trial-v1.json'),'mask_pixels':99,'actual_unique_donors':15,'largest_donor_fanout':35},'Astra_verdict':'LOCAL_IMPROVEMENT_WITH_LIMITS','motion_quality':'UNKNOWN_NO_LIVE_PERCEPTUAL_ACCEPTANCE','remaining':['Short flat graypurple band on lightbackground, some micropurple on navy','Difference at512fullbody verysmall','Shoulder bodyarm brush mismatch unchanged','Oldpalm/boot/hiddenaxisunknowns and newmethod8x8 incomplete'],'roles':{'root':'Sourceproof, contract, deterministic RGB edit/compose, standardtests, APNG/viewer/docs/devlog','Luna':'Existing role retained; not invoked this zero-generation round','Astra':'Existing source-localization/preflight/threebackground visual review; not owner acceptance','backing_image_model':'UNKNOWN_NO_NEW_CALL'},'hold':'Active and exact prior bytes; R043 not retried or altered','method_adoption':'Adopt source-attribution and separate RGB/alpha checks only; no global magenta removal or universal donor filter','owner_acceptance':'NOT_REVIEWED'})
    write(BASE/'WORKFLOW.md','''# R044：先找紫邊在哪一層，再做99像素對照

文件ID：LAYER-R044-WF｜2026-11-28｜實測完成／局部候選保留；使用者未接受。
METHOD使用0.30，事後0.31只採來源歸層與RGB／alpha分開驗證。零產圖，與R043被服務拒絕的請求不同問題；不改寫或重試該請求。

| 步驟 | 實際做法與證據 | 改善與不足 |
| --- | --- | --- |
| 1 問題排序 | 先封存R043未回圖；獨立選既有SE/F03下弧紫邊。R037肩口已可讀，保護肩根。 | 避免因局部色邊重新生成整隻手；其他解剖問題維持未知。 |
| 2 保存父資料 | prepare.py複製14來源；五層、完整父臂劍、配方、METHOD及hold均有hash。 | 不從最終合成猜畫被遮住的部件。 |
| 3 逐層歸因 | 移開最上層PAULDRON，原位合成其餘四層；紫帶仍在。Astra定位袖座三點及兩個保護點，root核RGBA。 | 修正最初把它稱作肩甲紫邊的推測；不能由顏色判斷一定是去背殘留。 |
| 4 固定對照 | preregister.py在候選前寫trial-v1、99點mask與取色表；alpha40–255，99供色池實際用15點。 | 不只選低alpha；規則僅本格。右端35點共用一供色有平色風險。 |
| 5 程式保護 | 標準unittest四項測alpha／原來源不變、錯誤座標等拒絕、讀原圖而非連鎖改圖。 | 只測本輪新增運算，未宣稱全套回歸或美術通過。 |
| 6 執行前覆核 | 原Astra讀凍結契約及實際圖，核99座標、布面供色和保護點後准一候選。 | 明列平色風險；不先宣稱修色成功。 |
| 7 唯一候選 | compose.py只複製原袖座RGB至指定點；保留alpha。固定五層在新透明1254畫布合成。 | 層與成圖各99RGB變動，alpha及mask外0差，其他四層相同，對照精確還原R037。 |
| 8 三底檢查 | native淺／深藍／青底及512全身，另存8倍固定窗。Astra獨立覆核。 | 兩段紫紅減弱；淺底右端短平灰紫帶及深藍微紫仍在。512差異很小，未見新缺墨或肩臂斷開。 |
| 9 追加短序列 | 單格覆核後另登記short-sequence-addendum；同一候選放回R038既有F02／F04，相同90／140／65ms。 | 2條診斷、7個APNG、21格RGBA及時長解碼相符；不是7條攻擊，也不把重播回跳當動作。 |
| 10 沿用網頁 | 既有viewer加R044-CONTROL／RGB-B，保留同座標、逐格、一次播放、五層、差分與來源。 | 不新增版本網頁；瀏覽器與視覺動作評估分開。 |
| 11 方法與日誌 | METHOD0.31補逐層來源歸因、可見顏色與alpha分開；本輪是獨立可分享主題，續L049。 | 不推廣99點規則，不宣稱整格或八方向已合格。 |
| 12 封存與交付 | 保存所有原圖層、候選、取色表、兩配方、檢查、評語、短序列及C001；root覆核提交推送讀回。 | 凍結後更正追加；使用者接受維持0。 |

```mermaid
flowchart TD
A["共通紫邊：先保護已可讀的肩口"] --> B["移開最上層／逐層RGBA歸因"]
B --> C["來源其實是袖座，且含高alpha"]
C --> D["先鎖99點mask與同布面取色表"]
D --> E["四測試與Astra預審／零生成一候選"]
E --> F["乾淨五層合成／alpha與mask外0差"]
F --> G["三底看改善及新增平色／保留限制"]
G --> H["同鄰格90／140／65ms短序列"]
H --> I["同一檢視器／L049草稿／封存"]
```
''')
    write(BASE/'STATISTICS.md','''# R044 統計與分母

單一固定案例：atk01 SE/F03，五層原合成對照一份、RGB局部候選一份。完整機器值見outcome.json與checks/composition.json。

- 產圖呼叫0，回圖0，成功／失敗率不適用；不是模型生成成功一張。沒有實際新prompt，模型欄UNKNOWN／本輪未呼叫。
- 一個衍生袖座圖層、一個候選格變體；兩張透明輸出包含原版精確重播。每份配方五層、共四層相同，讀取六個不同圖層PNG。完整父手臂與劍另保存。
- 來源RGB改99像素，最終RGB改99像素；兩者是同一次修改，不能加成198。alpha、mask外均0差。
- 四項標準unittest通過；實際完整來源與合成檢查一候選，未見新增程式完整性失敗。像素數不是人眼缺陷個數。
- Astra本地美術覆核一案例：局部改善1，仍有缺陷1，整格通過0。這些可重疊，不是兩張獨立圖；使用者人工檢視未執行，缺陷數UNKNOWN，接受0。
- 短序列2組，每組三個邏輯曝光（F02→F03→F04），共4個不同RGBA格。7個APNG是原生、512和三底包裝，21格解碼精確；不是7個方向。新八格完整動畫0。
- 時長90／140／65ms，共295ms，播一次停F04。程式播放／檔案檢查不等於實看動作無閃色；本輪未取得live感知接受。

本輪不計人工工時或貨幣成本，沒有可靠計時來源。零生成只說明本輪未新增呼叫，不據此比較整套生產成本或普遍成功率。
''')
    write(BASE/'ASSESSMENT.md','''# R044 改善、限制與後續

改善首先在判因。紫邊位於肩甲下方，不代表由肩甲PNG產生；拿掉頂層後仍看得到，實際是袖座下弧。部分可疑點alpha253或255，僅檢低透明度也不足。由此在動手前改了修補對象。

局部RGB取色一候選在三底8倍圖減弱兩段紫紅。alpha／輪廓／坐標／其他四層不變，證明改善來自選定袖座色值，並非縮短部件、移動肩根或偷偷切除邊緣。其顏色成因仍未知，不能命名成已確定的chroma-key去背失敗。

不足是右端短平灰紫帶、零星微紫和原筆觸落差仍在；512全身差異很小。15個不同取色點對99目標，單點供35點可能平化陰影；本輪凍結不再追改mask。這不是全方向自動清紫，也不證明局部修色比重新生成普遍便宜。

相同F02／F04已配兩條非等速三格診斷。此處只驗pixel／時長／一次播放，live動作是否有新增閃色仍待獨立觀看。下一步先看這段，再決定是否值得修剩餘邊色；不要直接擴散到其他格。肩臂幾何、掌向、鞋左右、完整部件與新方法八方向八格仍未接受。
''')
    p=APP/'METHOD.md';s=p.read_text('utf8');assert '版本：0.30' in s;s=s.replace('版本：0.30','版本：0.31',1)
    s+='''\n## 透明邊緣與可見色邊先作來源歸層（R044）

合成圖某部件附近有色邊時，先按現有來源／座標逐層取RGBA，並以移開疑似頂層的原位診斷確認實際貢獻者。視覺位置不是圖層身份；不要直接修看似相鄰的肩甲，也不由洋紅顏色推定去背方式。R044 SE/F03主要紫帶來自SOCKET，部分alpha近不透明；只檢低alpha會漏掉。

局部修色前固定原圖hash、真正寫入mask、保護點、同材質供色表、單一候選預算與去留條件。色值變更與alpha／輪廓變更分開量測；以相同canvas/pivot/order在新透明畫布重組，證明其他層與mask外RGBA不變。三底與實際縮覽檢查改善之外，也查新色階／平色及輪廓缺口。配方角色FORMAL_AI_ART只指原AI來源，衍生RGB操作須另記，不能暗示正式採用。

R044僅證明一格99點同布面取色減弱局部紫紅；仍有灰紫與平色，512差異小，使用者未接受。99點mask、閾值與最近鄰取色不作跨格通用規則。短序列沿既有90／140／65ms只替換中格；pixel與時長通過不等於live動作接受。[流程](evidence/experiments/R044/WORKFLOW.md)與[統計](evidence/experiments/R044/STATISTICS.md)保留本格限制。\n'''
    p.write_bytes(s.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.31.md')
    p=APP/'00_START_HERE.md';s=p.read_text('utf8').replace('版本0.36','版本0.37',1);lines=s.splitlines(keepends=True);lines.insert(4,'2026-11-28 R044零生成：下弧紫邊實為袖座；99點RGB局部改善、alpha與mask外0差，仍有短灰紫帶。兩條三格一次播放只驗時長／內容。[候選對照](http://127.0.0.1:8765/viewer/#version=R044-RGB-B&direction=SE&frame=1&inspection=final) · [流程](evidence/experiments/R044/WORKFLOW.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';s=p.read_text('utf8').replace('版本：0.31','版本：0.32',1).replace('[METHOD.md](METHOD.md) 0.30','[METHOD.md](METHOD.md) 0.31');s+='\n## R044局部色邊來源歸層\n\n零生成一候選，SOCKET而非PAULDRON造成主要紫帶；99點RGB改善、alpha與mask外0差，仍有灰紫／平色。兩條F02→F03→F04診斷保持90/140/65ms，下一步先獨立看live閃色，尚未整格／八方向採用。R043服務未回圖，參照效果無觀測；不重試或改prompt繞過。METHOD0.31只採來源歸層與RGB/alpha分驗，不推廣本格取色規則。\n';p.write_bytes(s.encode())
    prefix='evidence/experiments/R044/';sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    steps=[('S01-DESIGN','design','CLIP','PASS',['contracts/trial-v1.json','diagnostics/source-attribution.json']),('S02-GENERATE-NA','generate','F03','NOT_APPLICABLE',['contracts/trial-v1.json']),('S03-REGISTER','register','F03','PASS',['contracts/target-mask1254.png','contracts/donor-map.json']),('S04-COMPOSE','compose','F03','PASS',['composites/CONTROL.json','composites/RGB-B.json','checks/composition.json']),('S05-REVIEW','frame_review','F03','REVIEW',['reviews/astra-art.json','outcome.json']),('S06-SHORT-SEQUENCE','sequence_review','F03','UNKNOWN',['sequences/CONTROL.json','sequences/RGB-B.json','checks/short-sequence.json'])]
    for key,stage,frame,verdict,outs in steps:
        record_event(APP,{'event_id':'R044-'+key,'round_id':'R044','actor':'root+existingAstra','action':'atk01','direction':'SE','frame':frame,'stage':stage,'execution':'DONE','verdict':verdict,'operation':'來源歸層後零生成袖座99點RGB對照；兩條三格診斷','reason':'局部色邊不改肩根／alpha；機械、AI局部改善與owner接受分開','inputs':[prefix+'inputs/source-manifest.json'],'outputs':[prefix+n for n in outs],'checks':[{'name':'local_art','verdict':'REVIEW','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R044'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as wb;wb(APP)
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];nextid=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{nextid:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R044_SOURCE_ATTRIBUTION_SOCKET_RGB_LOCAL_IMPROVEMENT','method_used':'0.30','method_after':'0.31','counts':counts,'record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R044_DOCUMENTED_METHOD0.31_LOCAL_LIMITS_RETAINED')

if __name__=='__main__':main()
