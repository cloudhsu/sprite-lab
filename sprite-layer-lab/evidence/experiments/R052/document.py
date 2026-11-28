"""Document actual source causes, preserve diagnostic-only scope, then freeze."""
from datetime import datetime,timezone
import sys,json,copy
import numpy as np
from PIL import Image
from prepare import BASE,APP,ROOT,read,save,sha
def write(p,text):
    with p.open('x',encoding='utf8') as f:f.write(text)
def main():
    assert read(BASE/'reviews/astra-art.json')['status']=='SOURCE_ATTRIBUTION_CONFIRMED_NO_REPAIR_ACCEPTANCE';report=read(BASE/'checks/source-attribution.json');index=read(BASE/'inputs/source-index.json');extra=read(BASE/'contracts/AD001-historical-baseline-lineage.json')
    for row in index['files']+extra['files']:assert sha(APP/row['path'])==row['sha256']
    original=read(APP/index['recipe']);old=read(APP/original['parent_recipe']);hist=read(APP/extra['files'][1]['path']);body=next(v for v in hist['layers'] if v['id']=='BODY');a=np.asarray(Image.open(APP/body['source']).convert('RGBA'));checks=[]
    for row in report['fixed_samples']:
        if row['kind']=='line':
            x,y=row['xy'];assert a[y,x].tolist()==[0,0,0,0] and row['omit_RGBA']['BODY-old-pauldron-cleared']==row['final'];checks.append({'xy':[x,y],'historical_BODY_RGBA':a[y,x].tolist(),'current_omitBODY_equals_final':True})
    save(BASE/'checks/intervening-BODY.json',{'status':'PASS_FIVE_LINE_POINTS_BODY_ZERO','BODY_source':body,'points':checks,'scope':'Onlyfivefixedsamples; notall595deficitpixels'})
    outcome={'status':'COMPLETE_SOURCE_ATTRIBUTION_DIAGNOSTIC_ONLY','method_used':'0.37','method_after':'0.38','counts':{'image_calls':0,'raws':0,'art_frame_candidates':0,'input_files_original':42,'supplementary_files':2,'diagnostic_PNGs':18,'diagnostic_single_layers':6,'diagnostic_prefixes':6,'diagnostic_omit_one':6,'fixed_native_samples':14,'tip_samples':3,'line_samples':5,'protect_samples':5,'gap_samples':1,'diagnostic_set_AI_reviews':1,'recorder_enum_failures':1,'whole_RIGHT_positive_alpha_deficit_pixels':595,'whole_RIGHT_alpha_excess_pixels':429,'owner_reviews':0,'accepted_art_frames':0},'observations':{'tip':'SOCKETonlyat3points; wholeomitopensdifferentneargap','line':'Separate512partitionexportsLANCZOS1254 reproduce line; originalBODY0at5. First2inheritedbakedoutside,next3scoped. LastSOCKETalpha1changesG1 notalpha.','line_alpha_complete':[250,252,252,252,252],'line_alpha_split':[191,194,193,191,200],'whole_split_vs_complete':report['whole_RIGHT_split_vs_complete']},'limits':['3tip/5line samples notallpixelanatomicalcertification','0source edits; all18views diagnostics, none repair','595deficit not595visibledefects orsafe targets','Historicalclasses correctness stillunknown','No subjective1x orowneracceptance'],'roles':{'root':'Source/alpha/order/history calculations and explicit failed-recorder recovery','Astra':'Existingrole sourcepreflight and actualthreebackground review','Luna':'Existingrole notinvoked','backing_image_model':'UNKNOWN_HISTORICAL_TOOL_NOT_EXPOSED'},'next':'R053 separateonecandidate sleeveinteriorband, noBODY/SOCKET/cap contribution. Keep tip/neckgap/protectpoints. No fullSOCKETdelete.','journal':'Holdforactualboundedrepair result, combine causaldiagnosisandrepair ifnewshareablefinding','owner_review':{'status':'NOT_REVIEWED'}};save(BASE/'outcome.json',outcome)
    write(BASE/'WORKFLOW.md','''# R052：同一肩袖附近，兩種不同來源錯誤

文件ID：LAYER-R052-WF｜2026-11-28｜來源診斷完成；0修圖候選，作者尚未驗收。

| 步驟 | 做了什麼 | 改善／不足與後續依據 |
| --- | --- | --- |
| 1 接前階段 | R051/L054與遠端0852e6c共824檔讀回為進展，原Astra標原生tip3/line5/gap1/protect5。 | 前輪完整八向有明標缺陷，不能用整包完整替代逐項改善。 |
| 2 固定來源 | 42檔含完整父RIGHT、512分類、原分片及scope；AD001再綁外scope繼承的歷史PNG/配方2檔。 | ORIGINAL-outside已烘焙舊合成，歸到此層後仍需沿R015追，未回寫原v1。 |
| 3 預審 | 原Astra核44hash與14點；預先固定6單層/6prefix/6omit，0生成0美術候選。 | BODY夾在前後片之間，必須另查，不能只用兩片相加猜整人。 |
| 4 原位重播 | 18PNG與原位配方全部保存，prefix6逐檔等原S/F02。 | 省略某層是反事實診斷，不作可用人物。 |
| 5 追尖角 | 三點只有袖座供RGBA，alpha255/227/195；RIGHT/甲/BODY全0。 | 去整袖座會在銀甲近頸處露背景，不能整層刪掉。 |
| 6 追斜線歷史 | 前兩點在修補範圍外，繼承舊合成；後三在範圍內。五點歷史BODY全0，現行omitBODY不改。 | 末點SOCKETalpha1只改綠通道1階，斜線主因不能歸袖座。 |
| 7 還原處理鏈 | 原512前後RGBA互補相加等完整臂；分片各LANCZOS到1254與原export逐RGBA相等，完整臂另放大也重現。 | 五點完整alpha250/252，舊片over僅191–200；原位圖及三底可重現斜線，完整袖面連續。 |
| 8 分開分母 | 全RIGHT差1744RGBA點，595正alpha虧最大63、429反向超量最大41。 | 只描述運算差異，不當595美術缺陷／可修範圍；實際斜線判讀限局部。 |
| 9 留失敗與恢復 | 像素診斷完成後recorder拒execution=NOT_APPLICABLE；保留失敗與design事件，resume只補DONE/NOT_APPLICABLE及compose，明確刷新stageboard。 | 沒重跑或覆寫18診斷，1次記錄器錯不算產圖失敗。 |
| 10 原Astra覆核 | 三底實看與原生取樣確認兩因；去袖座新開洞也記下。 | 作者尚未驗收，不認證手別／靴／承重。 |
| 11 下一小對照 | R053另立只修袖內帶的契約，排除有BODY/袖座/甲供色、混端及暗輪廓，保tip/gap/protect。 | 不在R052追調mask；布角另案，未先寫已修好。 |

```mermaid
flowchart TD
A["14原生點／42＋2來源"] --> B["原Astra預審／0生成0候選"]
B --> C["6單層／6prefix／6omit"]
C --> D["尖角由袖座／整刪會開洞"]
C --> E["斜線追舊合成與完整右臂"]
E --> F["512互補／各放大後over缺alpha"]
D --> G["保留兩因與未知／不修R052"]
F --> G
G --> H["R053只試無其他層供色袖內帶"]
```
''')
    write(BASE/'STATISTICS.md','''# R052 統計與分母

42原輸入＋2補充歷史來源＝44綁定檔案，並非44美術樣本。0產圖、0raw、0新部件來源、0美術格候選。18PNG＝6單層＋6有序累加＋6逐一省略；其中完整prefix等既有原圖，不當新成功。

14固定原生點＝3尖角、5斜線、1背景空隙、5保護點。alpha-over權重是數學貢獻，不當解剖身份。5線點完整alpha250/252/252/252/252；舊片over191/194/193/191/200，差59/58/59/61/52。末點袖座alpha1不改alpha，只使綠通道1階差。

全RIGHT的1744RGBA變點、595正alpha虧點／最大63、429反向超量／最大41，是兩種處理的數值差，不是缺陷數或修補預算。3背景看同一組局部，不當3獨立候選。1組AI診斷覆核、作者檢視0、接受0。

像素完整性失敗0；記錄器錯誤1次，18圖保留後只補狀態事件；產圖失敗0的分母是0呼叫，不推成功率。原角色與activehold不改，R043未重試。日誌待和有界修補結果合寫，不為這份定位另湊一篇。
''')
    write(BASE/'ASSESSMENT.md','''# R052 結果與下一步

改善的是來源歸因：同一肩袖附近的尖角與斜線分屬袖座形狀和前後片獨立重採樣的合成缺口。外scope只是繼承舊合成，不代表缺陷沒有可追來源；原512互補相加正確也不保證放大後alpha-over正確。身體中層實際透明才可在本五點做這個結論。

不足：診斷省略整袖座會開新頸肩缺口，不能當候選。全臂595差值不提供自動可修mask，BODY遮擋、混邊、舊3D分類及實際衣甲身份仍需逐局部查。手腳／承重及一倍速品質未新增認證，作者尚未驗收。

下一輪只在Astra預標[516,580,547,596)袖內帶，排除有BODY/袖座/銀甲供色的像素與540,582、兩端混邊及袖下原暗輪廓，用同座標完整RIGHT RGBA做單一局部對照，保tip3/gap1/protect5。必須先鎖實際mask及hash，再產一候選，查三底、512全身與窄帶端點，不先宣稱完全消線。布角不混入同因子。
''')
    p=APP/'METHOD.md';text=p.read_text('utf8').replace('版本：0.37','版本：0.38',1);assert text!=p.read_text('utf8');text+='''\n## 0.38 分片互補、重採樣與最終over分開驗證（R052）

原低解析度前後片逐頻相加還原完整部件，仍須在最終畫布重驗。若先分片再獨立LANCZOS，抗鋸齒重疊經alpha-over不等於原值相加，可能在同一連續袖面留下透明交界；實際中層BODY的遮擋必須另查。R052 S/F02五點完整alpha250/252，舊片over191–200，BODY均0，三底支持斜線因果；這不認證全臂595差值都是缺陷。

烘焙在ORIGINAL-outside的問題仍沿歷史配方追源。附近的尖角可是另一層：本3點為袖座單獨供色，整片省略雖去尖卻開頸肩孔，故不可直接當修正版。來源定位、數值差、反事實省略、實際修補候選及作者接受分開；後續只在預鎖的可辨內帶另立一次對照，沒有供色證據的邊留未知。[流程](evidence/experiments/R052/WORKFLOW.md) · [統計](evidence/experiments/R052/STATISTICS.md)。
''';p.write_bytes(text.encode());shutil=__import__('shutil');shutil.copyfile(p,BASE/'inputs/METHOD-after-0.38.md')
    p=APP/'EXPERIMENT_PLAN.md';text=p.read_text('utf8');text+='''\n## R052完成／R053單因子袖內帶

尖角由SOCKET，斜線由前後片分別放大再over，五點BODY為0；移開整SOCKET會開頸孔，不能採用。R052僅18診斷0美術候選。下一輪預鎖無BODY/SOCKET/甲供色的袖內帶，用同座標完整RIGHT RGBA一次對照，保尖角與保護點；混端540,582及其他來源有貢獻者排除。不改整臂比例、xy或全向疊序。\n''';p.write_bytes(text.encode())
    p=APP/'00_START_HERE.md';text=p.read_text('utf8');text+='\n最新局部來源診斷：[R052](evidence/experiments/R052/WORKFLOW.md)。尖角／斜線兩因已分，沒有新增修圖候選；主八向仍R051，作者尚未驗收。\n';p.write_bytes(text.encode())
    p=APP/'evidence/workflows/report-sources.json';v=read(p)
    for id,name in [('R052','WORKFLOW.md'),('R052-statistics','STATISTICS.md'),('R052-assessment','ASSESSMENT.md')]:v['sources'].append({'method':id,'source_md':(BASE/name).relative_to(APP).as_posix()})
    p.write_bytes((json.dumps(v,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    p=APP/'evolution.jsonl';events=[json.loads(x) for x in p.read_text('utf8').splitlines() if x.strip()];n=max(int(x['event_id'][3:]) for x in events)+1
    with p.open('a',encoding='utf8') as f:f.write(json.dumps({'event_id':f'EV-{n:03}','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R052_DISTINCT_SOCKET_POINT_AND_SPLIT_RESAMPLE_ALPHA_LINE_ATTRIBUTION','method_after':'0.38','new_image_calls':0,'new_art_candidates':0,'record':(BASE/'outcome.json').relative_to(APP).as_posix(),'owner_review':'NOT_REVIEWED'},ensure_ascii=False)+'\n')
    sys.path.insert(0,str(APP/'tools'));from build_workflow_report import build;build(APP)
    print('R052_DOCUMENTED_METHOD_0.38_NOT_FROZEN_YET')
if __name__=='__main__':main()
