"""Keep measurements, artistic disposition and production completion separate."""
from pathlib import Path
from datetime import datetime,timezone
import copy,hashlib,json,shutil,sys
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8') as out:json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
def text(path,value):
    with path.open('x',encoding='utf-8') as out:out.write(value.strip()+'\n')
def main():
    result=read(BASE/'measurements/all-profiles.json');review=read(BASE/'reviews/astra-results.json');assert review['measurement_interpretation_supported']
    from measure import compute
    replay=compute();assert replay==result
    save(BASE/'checks/replay.json',{'status':'PASS','recomputed_profiles_equal':True,'component_profiles':2187,'final_profiles':2187,'mesh_sections':9,'new_image_calls':0})
    allcomponent=[r['component']['width'] for r in result['cases']];allfinal=[r['visible_comparison']['width'] for r in result['cases']]
    counts={'image_calls':0,'new_generated_candidates':0,'source_frames':3,'source_component_planes':3,'mesh_sections':9,'component_profiles':len(allcomponent),'component_measurable':sum(x is not None for x in allcomponent),'component_unknown':sum(x is None for x in allcomponent),'final_profiles':len(allfinal),'final_measurable':sum(x is not None for x in allfinal),'final_unknown':sum(x is None for x in allfinal),'standard_unittest':131,'new_formal_frames':0,'new_eightframe_animations':0,'owner_accepted':0}
    save(BASE/'outcome.json',{'id':'R040-OUTCOME','status':'MEASURED_ORDERING_DIFFERS_FROM_FIXED_GUIDE_NO_ART_EDIT','method_used':'0.28','method_after':'0.29',**counts,'artistic_disposition':'No source widened/narrowed; no artistic pass threshold exists','interpretation':'Three measured component profiles order F02>F04>F03 at every tested alpha and matched t. Fixed guide orders F03>F02>F04. Projection alone does not explain these measured sources within stated proxy assumptions.','limits':['Finite endpoint sensitivity is not continuous bound','Alpha contour includes ink/AA unlike mesh','Root semantics and source stylization differ','No unique physical-width/roll/style attribution','Hidden blade and human anatomy not recovered','No direct new animation or owner acceptance'],'global_hold':'ACTIVE_UNCHANGED_BUDGET0','actual_image_model':'UNKNOWN_NO_CALL','next':review['next']})
    text(BASE/'WORKFLOW.md','''
# R040：先量刀身橫截面，再決定修哪一格

文件ID：LAYER-R040-WORKFLOW｜2026-11-28｜狀態：零生成／量測完成；未改人物、未接受美術。

1. 讀現行 METHOD0.28、R038三格及R039材質退回；優先處理「變細是否正常透視」，不沿用材質失敗去推定刀寬錯誤。原F02保留，拒絕的材質不混進本輪。
2. copy25份來源／hash，另按R037既定整張1024→1254最近鄰映射產F03武器平面。F02/F04完整RIGHT來自R015，原512→1254 LANCZOS逐點等於保留檔；完整手／劍、父配方及最終圖都留存，不裁短來源。
3. 沿用R038的Astra根尖估點與3–5px半徑，先定35%、50%、65%截面、α64／128／192、±48px有限窗、0.125px採樣。沒有依結果調點或旋縮人物。
4. Astra先看六張原生來源：F02成圖近白髮，整張人物alpha不能直接當刀寬；部件中段可辨。先核規則，之後看全搜尋框圖，三框均只有刀身與外墨線，所有81端點組合×3截線皆在框內，才執行量測。
5. 建立標準unittest八個已知答案控制：斜矩形非AABB、側視厚度、三角形空隙非凸包填滿、非255alpha、原點段外、有限窗截斷、成圖單側黏髮及未確認區。全套131通過，這只認證實作，不認證人物。
6. 同原相機projector投影BLADE九頂點、全部三角形。根為底四頂點平均、尖為第九點，保留刀厚；截面取三角形聯集。九個實測截面凸包恰相同，但已知空隙控制能檢出凸包錯量，不以包圍盒代替。
7. 部件只選已確認區內的唯一前景連段，兩端均須在有限窗；成圖則要求軸心在部件刀身及成圖連段，兩側各對部件比1px一致性。任何邊未知便不報成圖整寬；相容亦不證明沒有同位置其他層。
8. 真實執行2187部件＋2187成圖截線設定（3格×3截面×3alpha×81根尖組合），保留每一組座標、負／正邊、未知與有限敏感範圍。名目27組包含在內，這些不是獨立產圖樣本或成功次數。3D另外9截面。
9. 中點α128：F02/F03/F04部件23.652／14.183／19.342px，原網格12.537／13.600／11.036px。三個t及三alpha的實圖排序均為F02>F04>F03，網格F03>F02>F04；有限端點變動保留，不把0.125採樣步長當輪廓精度。
10. F02靠髮的t=.35在部分低alpha／端點擾動有單側不相容，成圖整寬留UNKNOWN。部件仍可量，兩個分母不混用。未知不是模型失敗次數；輪廓差也不是骨長或物理寬度證明。
11. Astra覆核真實來源、截線、程式與表格；結論只到既定投影不能單獨解釋本三格的量測排序，不把網格當唯一美術真值，不先把F03補寬。原圖完全保留；下一輪另定可見輪廓的最小介入。
12. 重算全部4374截線結果＋9網格截面，與保存JSON完全相等；檢查hold與來源hash不變。把原三格與部件／網格截線加入原檢視器，同一流程頁可讀步驟、圖與Mermaid。既有三格可連播，但本輪沒有新的動畫驗證。
13. 有新的量測發現才寫L046：說明為何不能只看畫面寬度，也不能量到一個值就判美術正確。實驗圖與六卡同源，日誌仍草稿，所有舊稿及發布狀態保留。

```mermaid
flowchart TD
A["凍結原三格／完整部件／相機及根尖"]
B["Astra先看搜尋框；固定截面與未知規則"]
C["131標準測試；保留3D厚度與三角形聯集"]
D["部件唯一連段／成圖逐側相容分開量"]
E["2187＋2187設定；未知與有限敏感範圍保留"]
F["實圖排序不同於固定網格；不直接判定補寬"]
G["保留原圖，下一輪另定輪廓介入"]
A --> B --> C --> D --> E --> F --> G
```
''')
    text(BASE/'STATISTICS.md','# R040 統計與分母\n\n| 項目 | 數值 |\n| --- | --- |\n'+ '\n'.join('| '+k+' | '+str(v)+' |' for k,v in counts.items())+'\n\n4374是同三格不同數值設定的截線次數，不是候選圖數、獨立樣本或成功率。27名目設定已包含於2187。每組81為有限測試集合；量法通過不代表人物或原圖正式接受。')
    text(BASE/'ASSESSMENT.md','''
# R040 改善、限制與下一輪

改善的是先診斷再修圖。部件與成圖兩路量測能排除把附近髮絲算成刀寬；同相機的3D刀厚和朝向仍參與投影。三個截面與三alpha下，這三格部件的寬度排序和既定網格不同，不能只用本相機投影替跨格落差背書。

尚不足以裁定哪一格物理寬度錯誤。3D幾何無墨線，2D含墨線／抗鋸齒，根的語意與線稿設計不同；輪廓寬也不能分辨刀身繞軸轉角、風格或真正尺寸。有限端點組合是敏感性，不是連續誤差界。表中相容邊不等於遮擋已完全排除，未知部分也不會還原成解剖。

本輪不縮放、不補寬、不新產人物；METHOD0.29只加入量測前的身份確認、兩路輪廓和敏感性紀錄規則。下一輪依Astra實際建議另凍結輪廓介入契約，維持全手／劍父來源、固定座標與未知項。完整八方向及作者美術接受仍未完成。
''')
    # Constant scale and fixed native windows, never bbox fit individual silhouettes.
    crops={'F02':(495,365,645,515),'F03':(480,230,630,380),'F04':(630,335,780,485)};font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
    for lane in ['component','mesh','final']:
        strip=Image.new('RGB',(1350,510),(42,47,58));d=ImageDraw.Draw(strip)
        for i,(frame,rect) in enumerate(crops.items()):
            src=BASE/'previews'/(frame+'-'+lane+'-measured1254.png');im=Image.open(src).crop(rect).resize((450,450),Image.Resampling.NEAREST);strip.paste(im,(i*450,60));d.text((i*450+12,12),frame+' / native 3x',font=font,fill='white')
        strip.save(BASE/'previews'/(lane+'-three-sections.png'))
    hist=BASE/'history/before-authority-update';hist.mkdir(parents=True)
    for name in ['METHOD.md','00_START_HERE.md','EXPERIMENT_PLAN.md']:shutil.copyfile(APP/name,hist/name)
    p=APP/'METHOD.md';value=p.read_text('utf-8');assert '版本：0.28' in value
    value=value.replace('版本：0.28','版本：0.29',1)+'''

## 0.29 先確認部件身份再量跨格投影（R040）

先固定完整父部件、相機、根尖語意、截面位置與估點敏感範圍，再比較部件輪廓與網格。垂直刃軸取截面，不用人物AABB、螢幕水平寬或單一面cos代替。網格保留厚度，投影三角形聯集為準；凸包可能跨空，只能核對。

完整部件的搜尋區先經可見身份確認，唯一前景段兩端均在有限窗才可量；成圖另逐側檢查與部件alpha邊是否相容，遮擋／多段／碰界保留未知。同位置alpha相同仍不能排除別層貢獻。採樣步長不代表輪廓精度，alpha門檻與有限端點擾動都保存分母、未知及範圍，不寫成信賴區間。

R040三個截面與三alpha下，本三格部件寬排序F02>F04>F03，固定網格F03>F02>F04，投影單獨不足解釋這些來源。這不認證網格是美術標準，也不證明F03需補寬；墨線、抗鋸齒、根語意與繞軸轉角仍限制歸因。原人物未改、零生成，只有量測流程改進。[流程](evidence/experiments/R040/WORKFLOW.md) · [全部截面](evidence/experiments/R040/measurements/REPORT.md)。
'''
    p.write_bytes(value.encode());shutil.copyfile(p,BASE/'inputs/METHOD-after-0.29.snapshot.md')
    p=APP/'00_START_HERE.md';value=p.read_text('utf-8').replace('版本0.32','版本0.33',1);lines=value.splitlines(keepends=True);lines.insert(4,'2026-11-28 R040零生成：完整部件與成圖分開量刀身橫截面，本三格排序與固定相機網格不同；原人物未改，不直接判定補寬。METHOD0.29只採身份／截面／未知紀錄規則。[量測檢視](http://127.0.0.1:8765/viewer/#version=R040-WIDTH&direction=SE&frame=1&inspection=R040-component) · [流程](evidence/experiments/R040/WORKFLOW.md) · [量測表](evidence/experiments/R040/measurements/REPORT.md)。\n\n');p.write_bytes(''.join(lines).encode())
    p=APP/'EXPERIMENT_PLAN.md';value=p.read_text('utf-8').replace('版本：0.27','版本：0.28',1).replace('目前方法來源：[METHOD.md](METHOD.md) 0.28','目前方法來源：[METHOD.md](METHOD.md) 0.29');value+='\n## R040量測完成／輪廓介入另立契約\n\n零生成，4374截線設定與9網格截面可重算；不是4374獨立樣本。三格部件與投影寬排序不同；先確認身份再量、完整父來源和成圖可見性分開，無法辨認的邊保留未知。原人物未改；下一輪依Astra建議優先一格輪廓對照，禁止直接縮放整把刀或把F03補寬。完整atk01八方向仍未完成。\n';p.write_bytes(value.encode())
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before);assert not any(v['id']=='R040-WIDTH' for v in catalog['versions']);save(BASE/'checks/catalog-before-R040.json',catalog)
    version=copy.deepcopy(next(v for v in catalog['versions'] if v['id']=='R038-CANDIDATE'));version.update(id='R040-WIDTH',label='R040 · 三格刀身寬度診斷／原圖未改',status='MEASURED_SOURCE_ORDERING_DIFFERS_FROM_GUIDE',review_ready=False,record='../evidence/experiments/R040/WORKFLOW.md',models={'image_model':None,'note':'本輪零產圖；沿用原三格，模型資訊見父來源。'})
    direction=version['directions']['SE'];direction.update(status='量測診斷／非正式採用',sequence_label='沿用原三格與時長；本輪只量測',note='保留原圖與完整圖層，不以網格輪廓判美術通過。')
    for f in direction['frames']:
        f.update(diagnostic_only=True,verdict='MEASUREMENT_ONLY_ART_UNKNOWN',note='完整部件與成圖逐側輪廓分開；採樣／有限敏感性不當真實比例精度。',diagnostics=[{'id':'R040-'+lane,'label':label,'image':'../evidence/experiments/R040/previews/'+f['id']+'-'+lane+'-measured1254.png'} for lane,label in [('component','完整部件／橫截線'),('final','原成圖／可見邊'),('mesh','原相機3D刀身／三角形截面')]],sources=[{'label':n,'path':'../evidence/experiments/R040/'+n} for n in ['WORKFLOW.md','measurements/REPORT.md','measurements/summary.csv','contracts/trial-v1.json','outcome.json']])
    catalog['versions'].append(version);p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    sys.path.insert(0,str(APP/'tools'));from record_workflow_step import record_event
    prefix='evidence/experiments/R040/'
    stages=[('S01-PLAN','design','CLIP',['contracts/trial-v1.json','reviews/astra-search-regions.json']),('S02-MEASURE','frame_review','F02',['measurements/REPORT.md','checks/replay.json']),('S03-MEASURE','frame_review','F03',['measurements/REPORT.md','checks/replay.json']),('S04-MEASURE','frame_review','F04',['measurements/REPORT.md','checks/replay.json']),('S05-ARCHIVE','archive','CLIP',['WORKFLOW.md','STATISTICS.md','outcome.json'])]
    for key,stage,frame,outs in stages:
        event={'event_id':'R040-'+key,'round_id':'R040','actor':'root+existing Astra','action':'atk01','direction':'SE','frame':frame,'stage':stage,'execution':'DONE','verdict':'REVIEW','operation':'固定截線並分開量完整刀身部件與成圖可見邊；原人物未改','reason':'先辨投影與輪廓差，未知不冒充美術或八格接受','inputs':[prefix+'checks/input-provenance.json'],'outputs':[prefix+n for n in outs],'checks':[{'name':'reproducible_profiles','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'art_acceptance','verdict':'UNKNOWN','source':prefix+'reviews/astra-results.json'}]}
        if stage=='archive':event['archive_scope']='TRIAL'
        record_event(APP,event)
    from build_stage_board import build;build(APP)
    p=APP/'evidence/workflows/report-sources.json';sources=read(p)
    for suffix,name in [('', 'WORKFLOW.md'),('-statistics','STATISTICS.md'),('-assessment','ASSESSMENT.md'),('-widths','measurements/REPORT.md')]:sources['sources'].append({'method':'R040'+suffix,'source_md':prefix+name})
    p.write_bytes((json.dumps(sources,ensure_ascii=False,indent=2)+'\n').encode());from build_workflow_report import build as workflow_build;workflow_build(APP)
    event={'event_id':'EV-079','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'type':'R040_PROJECTED_TRANSVERSE_WIDTH_MEASURED','method_used':'0.28','method_after':'0.29',**counts,'record':prefix+'outcome.json'}
    p=APP/'evolution.jsonl';assert not any(json.loads(x)['event_id']=='EV-079' for x in p.read_text('utf-8').splitlines() if x.strip())
    with p.open('a',encoding='utf-8') as out:out.write(json.dumps(event,ensure_ascii=False)+'\n')
    print(json.dumps(counts))
if __name__=='__main__':main()
