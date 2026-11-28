"""Structured summaries of the existing Astra's two actual 28-pose reviews.

Codes retain local visible support and uncertainty; they do not certify anatomy.
Notes are root's concise transcription, not verbatim quotations.
"""
from collections import Counter
from prepare import BASE,APP,DIRS,read,save,sha

FIELDS=['shoulder_cap_sleeve','weapon_arm_shoulder_elbow_wrist','visible_grip_guard_blade','freehand_palm_view','boots_screen_placement','motion_phase_readability']
CODES={'S':'VISIBLE_SUPPORT','D':'VISIBLE_DEFECT','O':'UNKNOWN_OCCLUDED','U':'UNKNOWN_INSUFFICIENT_DETAIL'}
DATA='''N/F01|S:小甲覆深袖、肩連上背|S:臂沿身側垂髖|SU:護手在拳旁、刃沿腿下垂；指序不足|U:只見垂手指端|S:兩靴分立、畫面右靴較低|S:低持待機
N/F02|S:抬肘後甲袖仍接|S:上臂展、腕折回頭側|S:拳在橫護手下、刃直上|U:空手至腰側、掌面窄|S:兩靴分立、腳尖高低有別|S:抬肘與待機可區分
N/F03|S:上背小甲深袖連續|S:高肘可追、腕過頭|S:拳與護手在頭頂、刃尖可見|U:曲指可見、掌背不清|S:腿間空隙、右靴較低|S:過頭蓄劍
N/F04|S:甲仍壓抬臂袖根|S:肘高肩、腕在頭頂偏右|S:護手下有手形、長刃直立|U:護腕外皮膚少|S:左屏靴提高、右腿伸長|S:靠足部讀前踏啟動
N/F05|S:肩峰一片、內端接背|O:腕拳部分被髮擋、上臂肘仍在|O:護手尖端可見、柄拳包覆不全|U:分開指端、掌面轉向不明|S:一靴向深處提高、另一低位|D:前踏可讀但刀仍直立頭頂，主斬近似蓄力
N/F06|S:外展袖根接甲下|O:折肘可見、腕向身前消失|O:甲旁短灰形難連讀手柄刃|U:空手另一側、指形少|S:沿F05高低足位|U:肘收下可見、隨揮方向難辨
N/F07|S:小甲回落貼背|S:肘下沉、腕回髖旁|S:低持直刃重現|U:垂手掌背不清|S:兩靴收回分立近F01|S:回收可讀、F06到低持變化集中此格
NE/F01|SD:單甲覆袖、內側細紫邊|S:垂臂接肩外緣至髖|S:手在低柄、刃尖靠線|U:空手掌背線索少|S:前後靴投影錯開|S:低持待機
NE/F02|SD:甲面完整、內側紫邊|S:屈肘提腕到頭側|S:拳護手直刃可連讀|U:指與拇指側可分，掌背不足|S:近靴較低、另一後上|S:提劍、腕高與F03有別
NE/F03|S:單弧接肩、無另片懸甲|S:肘高、腕過髮前到頭頂|S:護手貼拳上側、刃向左上|U:空手指端分離、掌背難定|S:近腿斜立、後靴稍抬|S:過頭蓄力
NE/F04|SD:甲下出袖、下緣帶紫|S:腕越髮頂、肘彎|S:拳護手右上移、尖端全|U:空手展、掌投影窄|S:提膝、靴與支撐側腿錯開|S:過頭轉前踏
NE/F05|S:窄銀甲接伸臂、背無明洞|S:臂向前、腕拳離頭|S:拳在護手後、刃斜右上|U:空手後伸、拇指側可辨但掌背難定|S:跨距大、深處靴高於近靴|S:伸肘跨步讀主斬
NE/F06|S:窄甲連背、未出第二銀弧|S:肘降、腕向右下|S:短投影刃右下，與F05有別|U:空手沿F05、掌面證據相同|S:沿跨步、兩靴穩定|S:身體保持、劍續下揮
NE/F07|S:單弧回肩、仍有局部色邊備註|S:屈肘回髖、肩腕連續|S:護手低柄下垂刃可分|U:空手靠腰、指根順序不清|S:靴收近、仍有深度差|S:低持回收接待機
E/F01|S:側甲下接深袖|S:肩肘腕身側下垂|S:髖拳接直刃、尖低於線|U:身前空手只側緣|S:前後靴分開、底高度異|S:側面低持
E/F02|S:抬臂仍追到甲下袖根|S:折肘腕至臉前|SD:直刃越額、護手附近細色邊|U:空手略彎、掌背不足|S:膝微曲、前靴較高|S:提劍可別過頭
E/F03|S:甲外弧連續、袖從下出|S:臂上折、腕在頂、部分覆臉|S:護手拳左上刃尖可讀|U:前伸空手指下彎、掌不清|S:近靴近線、前靴抬高|S:舉過頭
E/F04|S:甲隨肩轉、袖口無明斷|S:肘前移、腕仍高頭|S:刃右上、拳扣護手下|U:曲指側影、無全掌背|S:前腿提膝、鞋尖前|S:跨步準備與F03有別
E/F05|S:前傾甲接前伸袖根|S:肩肘腕向前拉開|S:護手在拳前、長刃尖端全|O:另一手在軀幹伸臂後|S:前後跨開、前靴略高|S:側面前踏主斬容易讀
E/F06|S:甲貼上臂、無浮片|S:肘落、腕轉右下|S:刃斜下、尖仍高線|O:軀幹持劍臂擋掌|S:保持F05跨距|S:同跨步中劍續下揮
E/F07|S:甲回低位、袖連續|S:肘收、腕回髖旁|S:劍再垂直、尖低於線|U:空手身前可見指端|S:兩靴距離縮|S:低持收回接F08
SE/F01|S:甲連胸側、袖下出|S:臂垂髖、護腕見|S:拳旁護手、長刃下、尖低線|U:另一側放鬆指端|S:靴分開、鞋尖有斜度|S:低持待機
SE/F02|SU:甲鄰抬護臂、暗縫難分|S:肘向左屏展、腕靠面|S:手在護手下、刃額側上|U:空手下垂、掌指面積少|S:前後足分立未跨|S:抬肘蓄力
SE/F03|SD:甲有輪廓、胸側間深斑|S:腕高、肘腕拳可連|S:拳扣護手下、刃略斜上|U:空手朝下、掌背不清|S:靴分立、底各跨線少許|S:過頭蓄劍
SE/F04|S:轉肩甲覆袖根|S:臂經額、肘仍屈|S:護手貼拳、尖右上|U:身前空手局部、掌根不清|S:前膝抬、兩鞋拉開|S:轉前踏
SE/F05|S:近甲接水平伸袖|S:肩前移肘伸、腕抵護手後|S:短投影刃近平、柄拳可分|O:伸臂身體擋另一掌|S:前靴在線下、後靴左後|S:前踏向右主斬
SE/F06|S:沿肩形、袖根隨臂降仍接|S:腕降腿前|O:刃脛靴投影近、末段深度不明|U:空手重現、掌不足判向|S:保持弓步、前靴輪廓可見|S:下隨揮，投影靠近不判穿模
SE/F07|S:甲回貼胸側、無新浮片|S:肘收側後、腕腰下|S:低柄垂刃重現、尖低線|U:身側掌背不清|S:跨距收、兩足分立|S:回收接F08
S/F01|SD:單甲覆袖、腋布緣小齒|S:肩外肘垂腕可追|S:拳在護手上、直刃向地|U:髖外手只狹長指側|S:靴錯開、右屏較低|S:低持待機
S/F02|D:甲下深布尖角、折肘下另見斜色線|S:肘外抬平、腕回面側|S:拳扣柄、柄尾拳下、刃直上|U:彎肘靠腰、掌斜貼髖|S:足位大致待機|S:抬肘蓄力與F03分明
S/F03|SD:甲覆高袖根、髮頸色邊與尖負空間|S:臂起肘折、腕高頭|S:護手拳直刃皆見|U:叉腰指線、掌背證據不足|S:鞋位近F02|S:過頭蓄劍
S/F04|SD:甲連胸、下側深布小階梯|S:腕額前、肘仍高|O:護手貼髮、部分拳柄難分|U:空手離髖、曲指見|S:右屏靴向下前伸、足高度差增|S:過頭轉前踏
S/F05|S:扁甲仍覆袖根|SU:臂迎鏡、腕胸腹前，肘腕深度不足|SU:橫護手短寬刃，拳柄細界不足|U:另一手離身、指下|S:一步前、前靴低線|S:靠跨步降腕讀主斬、刃投影短
S/F06|S:甲袖連續、仍見細紫邊備註|S:肘降、腕收腰前|S:拳護手下長刃重分|U:空手張曲、掌窄|S:維持F05步位|S:迎鏡轉向下隨揮
S/F07|SD:甲回低、內布緣細齒|S:肘收、腕身側|SD:直刃下垂、下段凸淺線|U:另一手回側|S:步幅收近、鞋近起位|S:低持回收接F08
SW/F01|SO:近側空手甲見、持劍肩根頭身後|O:遠上臂不全、垂腕見|S:拳護手垂刃可分|U:近手四指外形見|S:靴前後列、近靴低線|S:待機
SW/F02|O:遠肩髮後、近甲完整|O:腕拳髮上露、上臂接點不見|S:拳下柄尾、直刃完整|U:空手近腹、掌不清|S:足位近F01|S:抬腕、身未跨
SW/F03|O:近甲明、遠袖根頭後|SO:腕拳過頭、肩肘一段遮|S:護手下包握節、刃右上|U:近手腹前、拇指根不清|S:近靴低、後靴只露部|S:過頭蓄力
SW/F04|O:遠肩髮軀幹後|S:高肘腕拳頭旁折線|S:刃左上、拳在護手後|U:空手腰近、指端見|S:前靴左下伸、另靴後抬|S:前踏啟動
SW/F05|SO:近甲隨前傾、遠肩縫遮|S:袖腕拳向左屏伸|S:斜護手拳短水平刃可分|U:近手前腹、部分指線|S:前靴低、另一後高|S:前傾主斬
SW/F06|O:遠肩內端軀幹後|S:屈肘降、腕身前|S:拳扣斜柄、刃左下|U:空手沿腹前|S:足位同F05|S:步保持、手劍續下
SW/F07|OD:遠肩起點不全、頭旁遠袖厚圓鈍|SU:腕回胸、厚袖內肘形不清|S:拳上柄尾、護手垂刃分明|U:近手髖側、掌背不明|S:後靴收近仍高前靴|S:回收可讀、厚袖弱化肘回落
W/F01|SO:近側空手甲全、遠肩根遮|O:持劍臂藏近臂軀幹後|O:髖前少量手柄、完整刃不可見|U:近手垂下指端分|S:靴朝左、前靴低|S:側待機、武器辨識度低備註
W/F02|O:遠肩髮近肩後|SO:頭後彎肘腕見、接肩遮|S:拳護手上刃可分|U:空手前、掌側向|S:前後靴分開|S:頭後提劍
W/F03|O:遠肩根不可見、近甲清|SO:腕拳過頭、肘髮重合|S:握指柄尾護手尖可辨|U:近掌展、虎口側見但掌背不足|S:前靴低、後稍高|S:過頭明確
W/F04|O:遠臂頭後出|S:高肘腕前移、無游離袖片|S:拳護手後、刃左上|U:空手腰前、掌窄|S:前膝提、後靴留後|S:前踏預劈可讀
W/F05|O:遠肩頭身後|S:腕拳伸頭前、接袖|S:柄尾拳護手左長刃分明|U:空手腰前、指序不足|S:弓步、後靴高|S:側面主斬清楚
W/F06|O:持劍肩根近肩後|SO:遠肘降腕身前、兩手局部疊|O:近手壓握拳護手旁，接觸不明，左下刃見|O:近掌指端與握手投影疊|S:保持F05跨步|S:隨揮清楚、雙手相觸未知
W/F07|SO:近甲全、遠肩點遮|D:遠肘背後突折角、腕又藏回|O:腿間短刃不能沿柄追拳|U:近手回落指下|S:腳收近、後仍高|SD:腿身回收，肘外凸弱化持劍臂回收
NW/F01|SD:髮領外小甲接袖、外弧毛邊|O:遠肘背後、腕拳大部遮|O:柄尾與腿間尖分露、中段不見|U:近手垂下、指縫見|S:靴分開、底近線|S:低持待機
NW/F02|SD:小甲接抬袖、髮根細紫邊|S:肩外抬肘、腕拳到頭側|S:拳護手直刃連讀|U:空手前展、指端分|S:沿初始跨距|S:抬肘蓄力
NW/F03|S:小甲單弧貼領、袖過外側|S:臂肘腕高過頭|S:拳護手見、劍右上|U:近手半握指圈、掌背難定|S:靴分立、前膝略屈|S:過頭清楚
NW/F04|SD:高袖接小甲、外緣細色邊|S:腕越頂、肘仍高|S:護手握拳全、刃左上|U:近手張開分指見|S:前膝提、靴離起位|S:前踏開始
NW/F05|S:單窄甲內接背、未見新透縫|OS:遠肩臂被擋、腕拳頭前伸|S:手護手後、長刃左上|U:空手前展拇指側見、掌背不足|S:前靴高、後靴低、跨距增|S:斜背主斬可讀
NW/F06|S:沿F05甲背輪廓、無浮甲|O:遠臂肘身後、握手近臂旁局露|O:近手腕柄疊、刃左下露|SO:空手展身前，與柄深度遮疑|S:足位同F05|S:身保持、刃上轉下
NW/F07|SD:銀面連續、原三角不再切入，甲緣細紫邊|SO:背外折肘灰腕、腕向髖後遮|O:柄尾腿間尖分露、中段身後|U:近手下回收、末節線但掌背不明|S:前靴收、後近起位|S:06→07→08小甲連續、08接01同圖'''

def main():
    rows=[]
    for line in DATA.splitlines():
        parts=line.split('|');assert len(parts)==7;direction,frame=parts[0].split('/');facets={}
        for name,value in zip(FIELDS,parts[1:]):
            code,note=value.split(':',1);assert set(code)<=set(CODES)
            facets[name]={'statuses':[CODES[c] for c in dict.fromkeys(code)],'note':note}
        grip=facets['visible_grip_guard_blade']['statuses'];free=facets['freehand_palm_view']['statuses']
        rows.append({'direction':direction,'frame':frame,'facets':facets,'weapon_hand_anatomical_side':'UNKNOWN_OCCLUDED' if 'UNKNOWN_OCCLUDED' in grip and 'VISIBLE_SUPPORT' not in grip else 'UNKNOWN_INSUFFICIENT_DETAIL','freehand_anatomical_side':'UNKNOWN_OCCLUDED' if free==['UNKNOWN_OCCLUDED'] else 'UNKNOWN_INSUFFICIENT_DETAIL','boot_anatomical_left_right':'UNKNOWN_INSUFFICIENT_DETAIL','weight_bearing':'UNKNOWN_NOT_MEASURED','actual3D_grip_or_blade_length':'UNKNOWN_NOT_MEASURED','live1x':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED'}})
    assert len(rows)==56 and {(r['direction'],r['frame']) for r in rows}=={(d,f'F{i:02}') for d in DIRS for i in range(1,8)}
    facet_flags=Counter(s for r in rows for v in r['facets'].values() for s in v['statuses']);defects=[{'direction':r['direction'],'frame':r['frame'],'facets':[k for k,v in r['facets'].items() if 'VISIBLE_DEFECT' in v['statuses']]} for r in rows if any('VISIBLE_DEFECT' in v['statuses'] for v in r['facets'].values())]
    files=[]
    for direction in DIRS:
        for suffix in ['F01-F04','F05-F08']:
            p=BASE/'previews'/(direction+'-wholebody512-'+suffix+'.png');files.append({'path':p.relative_to(APP).as_posix(),'sha256':sha(p)})
    source={'reviewer':'Existing /root/astra_art_review actualtwo finalresponses: N/NE/E/SE first28, S/SW/W/NW second28','transcription':'Rootstructuredconcise summaries, NOT verbatimquotes. Originalreviewlocalcodesretained; prosebackreferences do notautomaticallyadd D flags.','view_scope':'Reviewerreported actualnativeintegratedlocalviews, ordered512boards,shoulderbackgroundboards andcrossdirectionF03/F05; secondbatch explicitall3backgrounds. Notlivevideo.','fields':FIELDS,'status_legend':CODES,'facets_can_have_multiple_statuses':True,'local_support_not_whole_limb_or_hand_side_pass':True,'reviewed_unique_poses':56,'F08_reuse_checks':8,'source_files_examples':files,'rows':rows,'counts':{'unique_pose_rows':56,'facet_slots':336,'status_flags':dict(facet_flags),'direction_phase_rows_with_explicit_D':len(defects),'explicit_D_facets':facet_flags['VISIBLE_DEFECT'],'handedness_certified_rows':0,'foot_anatomy_certified_rows':0,'weight_bearing_certified_rows':0,'owner_cases_reviewed':0,'handedness_defect_count':None,'handedness_defect_count_reason':'Insufficient or occluded evidence, notzerodefectpass'},'explicit_defect_rows':defects,'cross_direction_findings':['F03overheadreadablefromguard/headrelation acrossall8','F05E/W mostclearextendedarm/step;NE/NWobliqueblade;SE/SWshortnearhorizontal;Sfrontshortblade;Nstillappearsheldoverhead','F06Nbladealmostunobservable;W/NWfreehandandhiltprojectoverlap;notproofphysicalshortening/intersection'], 'next_priority':{'case':'S/F02','reason':'Actualaxillarydarkclothpoint repeatsinlight/teal;F01/F03comparable; boundedlayerattributioncanseparatesocketvsarmvsBODY','proposed':'Firstnativeprefix/sourcepoint ownership; onlyifverifiedsocket andfixedprotection, newcontract tocomparevisibilitymask. Avoidnewchest/sleevehole.','status':'PROPOSED_NOT_EXECUTED'},'other_priority':'N/F05 motionreadabilitycontrast requirespose/projection/art sourcecomparison; notyetproven3Dgeometrywrong','owner_review':{'status':'NOT_REVIEWED'}}
    save(BASE/'reviews/art-matrix.json',source)
    labels={'S':'支：可見支持（只限描述）','D':'缺：可見缺陷或辨讀問題','O':'遮：遮擋未知','U':'細：細節不足未知'}
    md=['# R051：八向56姿勢分項AI覆核','', '2026-11-28｜原Astra兩批實際看圖；以下為root結構化摘要，非逐字引述。作者尚未驗收。','', '六欄的局部支持不認證手別、整條肢體或實際承重；每欄可同時有可見支持與缺陷／未知。','', '；'.join(labels.values()),'',f'56獨特姿勢／336欄。明標缺陷涉及{len(defects)}個方向格位、{facet_flags["VISIBLE_DEFECT"]}個欄位；不是人眼全部缺陷數或生成失敗率。明標代碼之外仍有色邊備註，全文保留。手別、左右靴與承重接受均0，缺陷數未知，不填零。','']
    for direction in DIRS:
        md += ['## '+direction,'','| 格 | 甲袖 | 持劍肩肘腕 | 握持刃柄可見段 | 空手 | 靴位（非承重） | 相位辨讀 |','| --- | --- | --- | --- | --- | --- | --- |']
        for row in [r for r in rows if r['direction']==direction]:
            values=[]
            for key in FIELDS:
                v=row['facets'][key];codes=''.join(next(c for c,s in CODES.items() if s==status) for status in v['statuses']);values.append(codes+'：'+v['note'])
            md.append('| '+row['frame']+' | '+' | '.join(values)+' |')
        md += ['','F08由程式與Astra另核逐byte回用該向F01，不當第八個獨特姿勢。','']
    md += ['## 跨方向與下一步','', 'F03過頭姿勢在八向可辨；F05主斬辨讀差異大，N仍近頭頂持劍，不能由此斷定真實3D刃長或腕不可達。W/NW隨揮的手柄投影重合保留未知。','', '優先S/F02腋下尖布角：先原位逐層歸因尖端與斜色線，證明供色者再另立遮擋對照；本輪未修。N/F05可另查原姿勢／投影／完整來源。','', '一倍速主觀品質、被遮實際握持與骨長未知；作者尚未驗收。']
    with (BASE/'reviews/ART_MATRIX.md').open('x',encoding='utf8') as f:f.write('\n'.join(md)+'\n')
    print(__import__('json').dumps({'status':'RECORDED_ACTUAL_ASTRA_56_POSES','facets':336,'explicit_defect_rows':len(defects),'explicit_defect_facets':facet_flags['VISIBLE_DEFECT'],'status_flags':dict(facet_flags),'owner_reviews':0}))

if __name__=='__main__':main()
