"""Preregister matched-pose A/B pilot: separate layers versus whole3D edit."""
from pathlib import Path
import json,hashlib,math
from datetime import datetime,timezone
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2];r5=root.parent/'R005';g3d=root.parent/'R004/variants/V05'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat()
put(root/'feedback.md','''# R006 使用者要求

來源：本次持續工作階段｜日期：2026-11-18

> 也另外做個實驗比較,裡面手用圖層組合,跟直接用3d圖層當底圖直接產圖,哪個效益比較好, 產圖成功次數失敗次數,程式檢驗出問題次數,人工檢視找出問題都需要有個統計

> 另外身體的肢體角度,面向某個角度,導致手看起來比較短,這個應該有辦法用線性代數大致上還原貼近值

解讀：另開匹配姿勢A/B試驗，將工具返回、圖片品質、程式問題、Astra視覺、使用者人工審查分開。已知相機/骨段方向時，加入投影縮短修正的條件估計；單張2D不能唯一反解3D，近平行視線時標不可靠。
''')
snap=root/'contracts/source-snapshots';snap.mkdir(parents=True,exist_ok=False)
(snap/'METHOD-before-R006.md').write_bytes((project/'METHOD.md').read_bytes())
method=project/'METHOD.md';text=method.read_text(encoding='utf-8').replace('版本：0.11','版本：0.12',1)
text+='''

## 0.12 匹配姿勢A/B與投影縮短條件估計

R006以同一NW F03/F05、相同相機/1254畫布、裁切風格參考和右手參考，比較A分BODY+完整ARM後合成，B整張3D底圖直接編輯成人物。每方法兩個最終格，先固定初輪A四呼叫/B兩呼叫；每方法每格總上限三次，包含修正。A可只重作問題部件，B重作整張，實際投入與最終格分母一起報，不用來源圖張數充當最終成功格數。R005探索結果不混入此匹配比較。

統計分工具返回、原始/最終圖驗收、程式自動QC、依視覺標點推導的幾何檢查、Astra視覺、使用者人工。未審查/未知不是零缺陷；同圖同設定重測不增加主要問題圖片數。A有更多來源、能看到被遮部分，額外來源問題另列，主要比較仍用相同兩個最終格。標點者與3D概念並非完全盲測，不報嚴格盲測或一般成功率。

正交相機中，骨段單位方向u、視線單位n、尺度s時，投影比例q=sqrt(1-(u·n)^2)，條件長度估計L=ell2D/(s*q)。每骨段各算，不以整個身體朝向代替。q<0.25時標為不穩定，不給可靠骨長判斷。這是在假設AI保留該3D骨段方向下的等效長度；2D標點誤差可除以s*q傳播，但不涵蓋AI改方向的未知誤差。代理衣服點/手塊不當成生物學骨長真值，隱藏關節不補造。

R006先把可見鞋底/肩甲/彎肢等代理特徵明確命名，與不可見真關節分開。武器剛性使用柄尾→護手→刀尖，不把手掌中心到護手方向當作精確柄軸。事後補充量測不回寫R005凍結判準；新A/B共用事前定義。
'''
method.write_text(text,encoding='utf-8')
for name in ['METHOD.md','action-timeline.json','ART_BRIEF.md','actors.json','GOVERNANCE.md']:(snap/name).write_bytes((project/name).read_bytes())
# Common appearance swatches include the forearm armor missed in the earlier edit.
body=r5/'attempts/R005-NW-F03-BODY-A01/raw.png';image=Image.open(body).convert('RGBA');atlas=Image.new('RGBA',(960,640),'#edf1ed');font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',18);draw=ImageDraw.Draw(atlas)
crops=[('WHITE HAIR',(540,410,738,587)),('NAVY COAT',(556,610,700,752)),('GRAY SHOULDER',(505,585,650,685)),('GRAY FOREARM',(450,696,558,776)),('DARK BOOTS',(439,1005,564,1174)),('BROWN BELT',(557,744,689,791))]
for i,(label,box) in enumerate(crops):
    piece=image.crop(box);piece.thumbnail((290,265),Image.Resampling.LANCZOS);x=(i%3)*320+(320-piece.width)//2;y=(i//3)*320+38;atlas.alpha_composite(piece,(x,y));draw.text(((i%3)*320+14,(i//3)*320+8),label,font=font,fill='#26473f')
atlas_path=root/'inputs/style-atlas-v3.png';atlas_path.parent.mkdir(exist_ok=True);atlas.save(atlas_path)
put(root/'contracts/style-atlas-provenance.json',{'source':str(body),'source_sha256':sha(body),'crops':crops,'purpose':'CommonA/B appearance reference; no full-character pose/layout.'})
hand=project/'evidence/experiments/R002/previews/RIGHT-A04-hand-detail.png'
guide_map=json.loads((r5/'contracts/guide-map.json').read_text(encoding='utf-8'))
common='''EDIT the first3D guide image in place into refined2D white-haired swordsman artwork. That first image is the geometry/canvas authority: preserve its1254x1254 layout,projected segment lengths,foot placements and unused transparent margins. Do not scale,crop,recenter or fill the canvas. Treat the3D perspective foreshortening as intentional,not short anatomy to lengthen.

Use the same silver-white layered hair,navy fitted short coat,gray shoulder plates,GRAY FOREARM BRACERS on every rendered forearm,brown belt,dark pants/boots as the common atlas. The proxy's blue/orange codes are diagnostics,not costume colors. Do not omit the empty left forearm's gray bracer. Draw crisp outlines,flat complete fills,two-step cel shade,plausible smooth anatomy/clothing,not block geometry. Camera remains orthographic30deg above horizontal,NW back/oblique,matching the guide.

Anatomical RIGHT hand holds the sword;LEFT hand empty. Preserve recognizable right thumb/thenar/web and four fingers when visible. Rotate the anatomy reference to the guide's hand/hilt pose,never mirror. Treat pommel,hilt,guard and blade as ONE RIGID STRAIGHT SWORD: their central axes stay collinear. Do not splice a vertical handle beneath a tilted blade. The hand wraps the fixed guide hilt,not the hilt bending to a copied fist. Complete source lengths may be hidden later;never shorten for occlusion. No effects,glow,text,labels,guide dots,floor,cast shadow,background or extra anatomy. One transparentRGBA raw output only.'''
put(root/'prompts/common-v1.txt',common)
jobs={}
for frame in ['F03','F05']:
    phase='overhead windup,raised right arm/hand above head' if frame=='F03' else 'forward NW main slash,left lead foot planted,bent front knee,rear right leg supporting,torso turning/leaning'
    for arm,part,target_name in [('A','BODY','complete-body'),('A','RIGHT-ARM','complete-right-arm-sword'),('B','FULL','color-shading')]:
        folder=root/'attempts'/f'R006-{arm}-NW-{frame}-{part}-A01';folder.mkdir(parents=True,exist_ok=False)
        target=r5/f'guides/{frame}/{target_name}.png'
        scope={'BODY':'Output onlyhead,neck,torso,clothes,both shoulders,bothlegs/boots,andCOMPLETEnearLEFT arm/emptyhandWITHGRAYBRACER. FarRIGHT shoulderplate retained,butRIGHTarmbelowplate/hand/sword absent.','RIGHT-ARM':'Output onlyCOMPLETEanatomicalRIGHT upper sleeve,elbow,GRAYforearmbracer,rightgrippinghand,hilt/guard/pommel/FULLblade. No body/head/legs/leftarm/rightshoulderplate.','FULL':'Output theCOMPLETEwhite-hairedswordsman,includingRIGHTweaponarm/hand/sword,emptyLEFTarmWITHGRAYforearmbracer,bothlegs/boots,hair/torso/clothing. Preserve the guide depth: parts hidden by body stay hidden;do not expose them by changing pose.'}[part]
        refs=[{'role':'EDIT TARGET geometry/canvas/depth','path':str(target),'sha256':sha(target)},{'role':'samecommonappearanceatlas only','path':str(atlas_path),'sha256':sha(atlas_path)},{'role':'sameRIGHT-handanatomyonly,notcameraorbladeaxis','path':str(hand),'sha256':sha(hand)}]
        prompt=common+'\n\nFRAME:'+frame+' / '+phase+'\nMETHOD:'+arm+' / OUTPUT SCOPE:'+scope+'\n\n'+'\n'.join(f'REFERENCE{i+1} [{r["role"]}]: {r["path"]}' for i,r in enumerate(refs))+'\n\nDo not read or reuse any other experimental outputs. Use these explicitly supplied images only.'
        put(folder/'prompt.txt',prompt);put(folder/'inputs.json',{'method':arm,'frame':frame,'part':part,'attempt':1,'ordered_references':refs,'common_prompt_sha256':sha(root/'prompts/common-v1.txt'),'target_canvas':[1254,1254],'treatment':'separatelayers+composition' if arm=='A' else 'whole3Dedit','no_hard_pose_conditioning_exposed':True});jobs[(arm,frame,part)]=folder.name
# Counterbalance treatment order across the two phases; one persistent Luna session.
order=[jobs[('B','F03','FULL')],jobs[('A','F03','BODY')],jobs[('A','F03','RIGHT-ARM')],jobs[('A','F05','BODY')],jobs[('A','F05','RIGHT-ARM')],jobs[('B','F05','FULL')]]
contract={'id':'R006-AB-v1','created_at_utc':now,'method_version':'0.12','method_sha256':sha(method),'sample':'NW F03,F05;two finalframes per arm','arms':{'A':'BODY+completeRIGHTARM sources,whole-layertranslation/masks/composition','B':'Directwhole-charactereditofsame3Dphase'},'shared':['3Dpose/camera/canvas','character/styleatlas/anatomyref','commonprompt','Lunapersistentsession/requestedmodel/tool','reviewrules/thresholds','postprocessingalpha<8noisehandling','max3imagecalls per method per frame includingrepair'],'initial_calls':{'A':4,'B':2},'maximum_calls':{'A':6,'B':6},'initial_job_order':order,'repair_policy':'Afterinitialreview,repaironly failedtarget;A chooses one highestseverityfailedpart ifbudgetremaining,B reviseswholeimage. Preserve everyattempt.Stopwhenno knownrequireddefectorcallcap. Noretriesfor merelyhiddenexpectedparts.','primary_unit':'Finalframe,denominator2 per method; sourceimage metrics reported separately.','registration':'Fixed1254finalcanvas;atmost whole-image/bodyroottranslation plusA armattachmenttranslation. Rawbefore/after separately,nomirror,scale,per-jointfit.','program_thresholds':{'position_px':36,'angle_deg':18,'min_confidence':.6,'weapon_axis_tolerance_deg':10,'notes':'Exploratory,preregistered;weaponuncertaintyinterval crossingthreshold=REVIEW,unknownnotFAIL. NomodificationtoR005previousreports.'},'projective_length_estimate':{'formula':'q=sqrt(1-(u dot n)^2),L_est=observed_2D_length/(pixel_scale*q)','min_reliable_q':.25,'assumption':'AI retains expected3Dsegmentdirection;2Duncertaintyonlydoesnotcover changed3Ddirection','anatomy_caveat':'Proxyhand/clothingpointsarecontrol-chainestimates,notbiologicalbonegroundtruth'},'quality_criteria':['matchingNWphase/leadingfoot/bodyturn','right-handownershipwhenobservable','correctgrip/rigidswordaxiswhenobservable','requiredvisiblewardrobeincludinggrayleftbracer','nocrop/extra/missingvisiblelimbs','sourcevisibleposefollowsprojectedguide'],'visibility_policy':'Correctlyoccludedpartsnotforcedvisible. Bhiddenanatomy/lengthremainsunobservable,reportedcoverage;Afullsourcereviewaddsevidencebutadditional-sourceproblemsnotinflatedintofinalframecount.','statistics':['toolcallsreturned/failed','rawimagequalitypass/fail/review','finalframequalitypass/fail/review','automaticQCflaggedimagesandissues','annotation-derivedgeometryflaggedimagesandissues','Astrareviewedimages/visualissues/manual-onlyfindings','userhumanreviewedimages/issues;NOT_REVIEWEDisnotzeroissues','generationelapsed/retries/acceptedframespercall;costunknownunlessexposed'],'dedup':'PrimarydefectcountskeyedbyimageSHA+checkconfigSHA+issuecode;retestingidenticalimage/settingsnotnewfailedimage. SourcevsfinalandAstra-vsuserseparate.','limits':['n=2perarm,nogeneralsuccessrateclaim','samepersistentsessionmaycarrycontext;notindependentmodelreplicates','exactbackingimagemodelnotexposed','Astrahasseen3Dconcepts,nonstrictblind;userhumanacceptancepending'],'owner_acceptance':'PENDING'}
put(root/'contracts/ab-v1.json',contract);put(root/'contracts/job-queue.json',{'jobs':order});put(root/'contracts/guide-map.json',guide_map)
put(root/'WORKFLOW.md','''# R006 分層與整圖：匹配姿勢A/B流程

文件ID：DOC-R006-WORKFLOW｜版本：1｜狀態：PREREGISTERED／IN_PROGRESS｜2026-11-18

## 第一步：凍結比較

同一NW F03/F05、1254畫布、相機/3D相位、風格atlas與右手參考。A拆BODY/ARM，B整張直接編輯3D底圖。初輪A四次、B兩次；每方法每格總上限三次，修正亦計。R005探索不混入。

## 第二步：依交錯順序產圖

F03先B後A；F05先A後B。沿用Luna，每次只送固定prompt與有序參考，保存raw/呼叫/來源映射。圖有返回不等於驗收成功。

## 第三步：原圖觀測與品質檢查

實際像素標點與3D投影對比，區分真關節、服裝/鞋底代理與不可觀測。上臂/前臂各用自己的投影比例估等效長度，q<0.25標不可靠。手別、虎口、服裝、柄刃同軸另行視覺檢查。完整A來源的額外發現與最終格缺陷分開。

## 第四步：組圖與整格比較

A只作登錄的整層平移與遮擋，B直接整格；兩組最終1254畫布一致，不逐關節fit、鏡射或伸縮。對齊前與後都保留。正確遮擋不判缺肢，B不可見的源長度保留未知。

## 第五步：有限修正

先記初輪結果，再於每格三次呼叫上限內按最嚴重缺陷修正。A可只重畫部件；B重畫整張。所有失敗與重試均計入，不以只挑最好圖隱藏投入。

## 第六步：分開統計與評估

以每方法兩個最終格作主要分母，另列source/API統計。自動QC、以標點算幾何、Astra視覺、使用者人工四路分開；去重相同圖+設定+缺陷。未知/未審不算成功或零問題。報呼叫數、修正、generation耗時與合格格/呼叫；費用未暴露則留未知。

## 第七步：MD、HTML與後續決策

本文件及後續STATISTICS.md、ASSESSMENT.md為人類閱讀來源，HTML由MD產生。逐步標改善/不足與證據；小樣本只支持本輪，不宣稱普遍哪方法最佳。

初始記錄：[凍結契約](contracts/ab-v1.json) · [共同提示詞](prompts/common-v1.txt) · [使用者要求](feedback.md)。
''')
with (root/'workflow-events.jsonl').open('x',encoding='utf-8') as f:f.write(json.dumps({'timestamp_utc':now,'step':'S01','status':'CONTRACT_FROZEN','initial_call_count':6,'max_call_count':12},ensure_ascii=False)+'\n')
put(root/'00_README.md','# R006 A/B比較入口\n\n狀態：IN_PROGRESS｜日期：2026-11-18\n\n[完整逐步流程](WORKFLOW.md)；初輪6呼叫，最多12呼叫，主要分母每方法2個最終格。工具回圖、幾何/QC、Astra視覺、使用者人工分開。MD為閱讀資料，統一HTML方法頁呈現。')
with (project/'evolution.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-022','type':'PREREGISTERED_LAYERED_VS_DIRECT3D_AB_PILOT','recorded_at_utc':now,'round':'R006','method':'0.12 PROPOSED','contract':'evidence/experiments/R006/contracts/ab-v1.json','sample':'NW F03/F05 perarm','initialcalls':6,'maximumcalls':12,'result':'PENDING','origin_kind':'PROJECT_SOURCE','origin_basis':'DOCUMENTED'},ensure_ascii=False)+'\n')
print(json.dumps({'jobs':order,'initial_calls':6,'max_calls':12,'final_frames_per_arm':2}))
