"""Freeze the source-ownership answer; no art repair is smuggled into ablation."""
from datetime import datetime,timezone
from pathlib import Path
import sys,json,shutil
import numpy as np
from PIL import Image
from register import BASE,APP,read,save,sha

def text(p,s):
    with p.open('x',encoding='utf8') as f:f.write(s.strip()+'\n')

def main():
    contract=read(BASE/'contracts/trial-v1.json');recipe=read(APP/contract['fixed_case']['recipe'])
    layers=[np.asarray(Image.open(APP/v['source']).convert('RGBA')) for v in recipe['layers']];control=np.asarray(Image.open(BASE/'composites/CONTROL.png').convert('RGBA'))
    points=[]
    for label,x,y in [('outer-brightarc',674,633),('inner-brightarc',674,622)]:points.append({'feature':label,'xy':[x,y],'sources':{v['id']:im[y,x].tolist() for v,im in zip(recipe['layers'],layers)},'composite':control[y,x].tolist()})
    assert points[0]['sources'][recipe['layers'][-1]['id']][3]==0
    assert points[0]['sources'][recipe['layers'][2]['id']]==points[0]['composite']
    assert points[1]['sources'][recipe['layers'][-1]['id']]==points[1]['composite']
    save(BASE/'checks/native-arc-attribution.json',{'status':'PASS_TWO_INDEPENDENT_NATIVE_SOURCE_LOCATIONS','points':points,'selection':'Existing Astra fixed semantic points after visualsource review; root independently reads pinned RGBA. Not estimated anatomy landmarks.'})
    save(BASE/'reviews/astra-ablation.json',{'source':'Actual existing /root/astra_art_review response; root transcription','status':'H1_SUPPORTED','outer_arc':'Retained larger oldBODYcap','inner_arc':'Smaller newtopcap','prefix_observation':'BODY alreadyhasouterarc; socket/rightfront stillonearc; lasttopcap addssecondarc','H2_limit':'Newcap hasintrinsicrim but doesnot alone explain both finalarcs','omitted_top_view':'Viewednativecrop has sleeve→oldcapupperedge→upperback continuous, no newly visible background gap observed','not_art_acceptance':True,'next':'New round: extract only verified oldcap RGBA into separate layer, clear same BODY pixels; originalposition replay exact first, then move only layer order over RIGHT-front. Unknown mixededge retainedBODY; no reconstructed hiddenbody.'})
    save(BASE/'outcome.json',{'status':'H1_SUPPORTED_DUPLICATE_SOURCE_SURFACES','method_used':'0.31','method_after':'0.31','survey_cells':16,'selected_hypothesis_cases':1,'unique_cells':16,'image_calls':0,'new_art_candidates':0,'control_replays':17,'ablation_diagnostics':1,'changed_pixels_due_to_omitted_top':2266,'point_checks':2,'source_layers_unchanged':6,'all_other_frames_unchanged':True,'owner_acceptance':'NOT_REVIEWED','interpretation':'OldBODYcap andnewcap both contribute distinct silverarcs. ExistingR016 calledtwoedges STYLE REVIEW; thisround establishes sourceownership rather than claims first-ever defect discovery.','no_delete_from_production':'Ablation remainsdiagnostic; R016-V002 all64 unchanged','next_round':'R046 oldcap extraction/sourcepartition and order contrast; preregisterbefore any newcandidate','journal':'DEFER_ONE_COMBINED_TOPIC_UNTIL_R046_OUTCOME_AVOID_REPEAT_ATTRIBUTION_POST'})
    text(BASE/'WORKFLOW.md','''# R045：NE舉劍格雙銀弧的來源對照

文件ID：LAYER-R045-WF｜2026-11-28｜來源假設已有證據；零產圖，零新美術候選。

1. 重新讀治理、METHOD0.31、R044及使用者歷史回饋。上輪為實際進展，並非等待或停滯；本輪優先回到八方向肩袖合成，保留掌足、完整臂與一倍速感知未知。
2. 對現行R016-V002八向各取F03／F05，16格按實際recipe重播RGBA差0。固定相同原生視窗做兩張方向總覽；這是選案調查，不是新增16個缺陷或完整64格驗收。
3. 沿原Astra會話看16格，選NE/F03雙亮弧。W／SW正確被髮軀幹遮住的袖根不強迫顯示。提出H1舊BODY甲＋新頂層甲、H2新甲自身滾邊，先寫contract與hash，零生成、零修補預算。
4. 保留六層原RGBA／座標／順序，重播完整合成作control；只關掉頂層作ablation。另逐看六層與累加前綴，全部用相同[625,558,725,646)原生窗6倍顯示。
5. control與原成圖RGBA差0；關頂層精確等於原五層累加，新甲alpha支撐外RGBA差0。2266點只描述關閉影響範圍，不是2266人眼缺陷，也不是修色前後alpha保護的承諾。
6. Astra看實際分層／累加圖，H1得到支持。外弧(674,633)只有BODY提供該銀色，新甲alpha0；內弧(674,622)由新甲alpha255完全覆蓋原BODY，root獨立查原生RGBA確認。新甲自己的滾邊仍存在，無法單獨解釋兩道成圖亮弧。
7. 原R016早已把雙銀邊記STYLE REVIEW，本輪改善是證明具體來源。名稱BODY-old-pauldron-cleared不保證本相位已清除舊甲；不能僅讀名稱推斷像素身份。
8. 關甲後在所看視窗肩袖和上背仍連續，無新背景縫；它暫作下一輪視覺基準，沒有改R016或列正式採用。R046另凍結假設再抽出可確認舊甲RGBA，原BODY同點清空，先原層位重播，再只改甲與袖根的層序。
9. 沿既有viewer展示來源與關層診斷，逐步事件及本流程可讀。凍結全部來源契約、圖、查核與評語；本輪不新增相似歸層日誌，等R046結果形成一篇完整主題。

```mermaid
flowchart TD
A["八方向兩相位／16格重播"] --> B["選NE/F03雙銀弧／先固定H1與H2"]
B --> C["只關新頂層／六原層與累加"]
C --> D["外弧BODY／內弧新甲：兩原生點核對"]
D --> E["H1支持／原64格不改"]
E --> F["R046另立抽甲與疊序試驗／日誌合併評估"]
```
''')
    text(BASE/'STATISTICS.md','''# R045 分母

選案調查16格，來自8方向×2相位；唯一案例NE/F03已包含其中，重播17次但不是17個不同格。全部固定來源未改。

主要對照1組：完整六層control／關頂層ablation，輸出2張透明PNG；後者是來源診斷，不是新人物候選。6個單層與6個累加畫面也不算產圖樣本。產圖0、候選0、正式格0、完整新方向動畫0。

新甲關閉影響2266像素；支撐外0差，control與父成圖0差。原生來源語意點2，H1支持案例1；未執行人體正確率或生成成功率評估。此輪無新演算法，沿既有exporter並用實際全RGBA重播檢查，未新增或宣稱完整單元測試套件。

AI來源覆核1案例，使用者人工檢視0，缺陷／接受UNKNOWN／0。R044一倍速是否閃色仍未知，512最近鄰差分14點只是另一輪補充觀測，非本對照的品質評分。
''')
    text(BASE/'ASSESSMENT.md','''# R045 改善與限制

雙銀弧確實由兩份來源表面疊出：較大BODY舊甲在下，較小新甲在上。這排除了「只有新甲原畫的滾邊」足以解釋成圖的假設；不代表新甲本身沒有滾邊，也不直接證明某一片應被刪除。

前一輪紫邊來自袖座，本輪銀弧來自兩張甲；共同原則是實際歸層，不能把所有外觀問題都歸到同一層。已命名cleared的層也要查像素。肩袖接合看似可保留，因此下一步用原舊甲抽層避免另猜被遮住的軀幹。

本輪16格只供選案，沒有擴散刪頂層。無新生成、無美術修補或新正式八方向。下一輪需先證明BODY與抽出甲同層位能精確還原，再查甲放前方的真正差異；若層序完全不改外觀，應據實記為重構改善，單甲視覺改善來自撤冗餘來源。
''')
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R045/'
    for key,stage,frame,verdict,names in [('S01-DESIGN','design','CLIP','PASS',['contracts/trial-v1.json','prestudy/source-index.json']),('S02-ABLATE','compose','F03','PASS',['composites/CONTROL.json','composites/OMIT-TOP-DIAGNOSTIC.json','checks/ablation.json']),('S03-ATTRIBUTION','frame_review','F03','REVIEW',['reviews/astra-ablation.json','checks/native-arc-attribution.json','outcome.json']),('S04-ARCHIVE','archive','CLIP','REVIEW',['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json'])]:
        e={'event_id':'R045-'+key,'round_id':'R045','actor':'root+existingAstra','action':'atk01','direction':'NE','frame':frame,'stage':stage,'execution':'DONE','verdict':verdict,'operation':'雙亮弧來源消融：BODY舊甲與新頂層分別貢獻','reason':'先找來源，不按層名或外觀直接刪甲；沒有美術候選','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+n for n in names],'checks':[{'name':'exact_control_and_support','verdict':'PASS','source':prefix+'checks/ablation.json'}]}
        if stage=='archive':e['archive_scope']='TRIAL'
        record_event(APP,e)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for suffix,n in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md')]:v['sources'].append({'method':'R045'+suffix,'source_md':prefix+n})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as wb;wb(APP)
    for v in contract['inputs']:assert sha(APP/v['path'])==v['sha256']
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True)
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R045-C001','status':'FROZEN_SOURCE_H1_SUPPORTED_NO_ART_CANDIDATE','method_used':'0.31','method_after':'0.31','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'files':files,'owner_acceptance':'NOT_REVIEWED'})
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R045_NE_F03_DUPLICATE_SOURCE_CAP_ARCS_ATTRIBUTED','image_calls':0,'art_candidates':0,'method_after':'0.31','record':prefix+'outcome.json'},ensure_ascii=False)+'\n')
    print('R045_FROZEN',len(files),sha(cp/'inventory.json'))

if __name__=='__main__':main()
