"""Prepare one real image-model trial from reviewed articulated F05 guides."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8') as f:
        if isinstance(v,str):f.write(v)
        else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
guide=root/'guide-variants/V02/guides'
style_source=root.parent/'R005/attempts/R005-NW-F03-BODY-A01/raw.png'
im=Image.open(style_source).convert('RGBA');atlas=Image.new('RGBA',(960,600),'#eef2ef');draw=ImageDraw.Draw(atlas);font=ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf',18)
crops=[('HAIR',(540,410,735,570)),('NAVY COAT',(575,625,680,740)),('GRAY SHOULDER',(520,598,600,650)),('GRAY BRACER',(485,705,520,730)),('DARK BOOT',(480,1030,550,1150)),('BROWN BELT',(590,750,660,774))]
for i,(name,box) in enumerate(crops):
    piece=im.crop(box);piece.thumbnail((270,245),Image.Resampling.LANCZOS);x=(i%3)*320+25;y=(i//3)*300+40;atlas.alpha_composite(piece,(x,y));draw.text(((i%3)*320+12,(i//3)*300+8),name,font=font,fill='#214d42')
atlas_path=root/'inputs/material-only-atlas.png';atlas_path.parent.mkdir(parents=True,exist_ok=True);atlas.save(atlas_path)
put(root/'contracts/style-atlas.json',{'source':str(style_source),'source_sha256':sha(style_source),'crops':crops,'no_complete_hand_pose_in_atlas':True})
job=root/'attempts/R008-NW-F05-BODY-A01';job.mkdir(parents=True,exist_ok=False)
refs=[('Image1 / BODY edit target',guide/'F05-BODY-target.png'),('Image2 / same-camera LEFT hand detail',guide/'LEFT-hand-NW-detail.png'),('Image3 / same LEFT arm pose multi-view',guide/'LEFT-arm-multiview.png'),('Image4 / material-only atlas',atlas_path)]
template=(root.parent/'R007/prompts/F05-BODY-left-hand-v3.txt').read_text(encoding='utf-8')
prompt=template.replace('validated anatomical BODY edit target','reviewed articulated BODY guide for this single image-model trial').replace('an enlarged crop of THAT SAME LEFT arm and hand','a high-resolution detail rendering of THAT SAME LEFT hand only')
prompt+='\n\nEXACT INPUT FILES:\n'+'\n'.join(label+': '+str(path) for label,path in refs)
prompt+='\n\nIn the NW target the LEFT hand extends gently toward screen-left and its dorsal nails and upper thumb side are visible. Preserve that exact target orientation and finger ordering;do not copy the earlier hand-at-rear-hip fist. The arm is bent at the elbow with neutral wrist,not a wrist rotated to show its palm. All supplementary images are this sameLEFT arm,not a second hand. The target contains five digits;render human organic shapes instead of mechanical cylinders while retaining their handedness and joint directions. The old model node called Lwrist is a hand-centre control;the new cuff/carpal surface in the target is the actual wrist reference.\n\nInspect only these four supplied files. Output exactly one raw image with genuine transparency.'
put(job/'prompt.txt',prompt);put(job/'inputs.json',{'frame':'F05','direction':'NW','part':'BODY','prompt_version':'v3.1 articulated-left-arm trial',
 'base_prompt_sha256':sha(root.parent/'R007/prompts/F05-BODY-left-hand-v3.txt'),
 'ordered_references':[{'role':label,'path':str(path),'sha256':sha(path)} for label,path in refs],
 'hand_model':'V02 forward from anatomical rest','root_cause_change':'New detailed hand and reachable small-rotation construction plus prompt;not a prompt-only controlled attribution.',
 'scope':'MODEL_TRIAL_ONLY; no automatic final candidate acceptance','expected_size':[1254,1254],
 'retained_prior_right_arm_source':'R006-A-NW-F05-RIGHT-ARM-A01','prior_right_arm_weapon_axis':'REVIEW;not solved by this BODY trial'})
put(root/'contracts/trial-v1.json',{'created_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'OneNW/F05 BODY image trial;compose with retainedRIGHTarm only after source review.',
 'trial_job':job.name,'initial_image_calls':1,'no_batch_directions':True,
 'guide_versions':{'V01':'Inherited old elbow plane had excessive shoulder twist;rejected before model call','V02':'Forward shoulder extension20/abduction20/elbow110;extra shoulder twist0,forearmroll0,wristflex/deviation0'},
 'model_review_needed_before_call':True,'final_anatomy_acceptance_separate':True,'underlying_image_model':None})
put(root/'00_README.md','# R008：實際NW F05腕掌導引試產\n\n狀態：導引已建立／模型試產前審查｜日期：2026-11-18\n\n使用者問「所以新版的圖在哪?」。本輪必須保存真實回圖與合成，不把prompt草稿當產圖成果。只試一個F05；原始參考、提示詞、左右手審查與失敗均保留。\n\n[流程](WORKFLOW.md) · [實際提示詞](attempts/R008-NW-F05-BODY-A01/prompt.txt) · [V02導引](guide-variants/V02/guides/F05-BODY-target.png) · [掌指多視角](guide-variants/V02/guides/LEFT-hand-multiview.png)\n')
put(root/'WORKFLOW.md','''# R008：從新版prompt做到一張真實F05試產

文件ID：DOC-R008-WORKFLOW｜版本：1｜日期：2026-11-18｜狀態：執行中

```mermaid
flowchart LR
  s1["1｜補掌指與旋轉模型"]
  s2["2｜拒絕舊肩軸轉底稿"]
  s3["3｜正向關節與多視角"]
  s4["4｜Astra審一次試產"]
  s5["5｜Luna實際回圖"]
  s6["6｜雙手與整鏈複查"]
  s7["7｜保留圖層並合成"]
  s8["8｜同網頁呈現與記錄"]
  s1 --> s2
  s2 --> s3
  s3 --> s4
  s4 --> s5
  s5 --> s6
  s6 --> s7
  s7 --> s8
```

| 步驟 | 實際操作與證據 | 改善／不足 |
| --- | --- | --- |
| 1 | 左手建立掌面法向、拇指根、四指掌指根／指節、指甲；腕掌與前臂共用方向 | 補舊方塊缺失；仍是簡化人體，不是醫學模型 |
| 2 | 沿原肩肘手中心建V01，測出肩相對shortest-swing軸轉-153.9度；拒絕 | 揭露只驗腕位置不夠；該底稿未送模型 |
| 3 | V02由中立姿勢正向建立：肩extension20/abduction20、肘110、額外旋前與腕屈偏0；保存同模型多視角 | 肩相對shortest-swing軸轉-3.56度；只改空左臂，其他主斬/腿/右臂保留 |
| 4 | root與沿用Astra看實際導引與關節資料；只決定MODEL_TRIAL資格 | 不等於最終候選或人體全面認證 |
| 5 | v3.1與四個明確輸入；沿用Luna一次raw工具呼叫 | 以實際execution/response為準；未回圖不寫成功 |
| 6 | 原始圖實際掌背／拇指／指序、腕臂連續與相位；不讀層名就當左手 | UNKNOWN維持阻擋；模型可偏離導引 |
| 7 | BODY與保留RIGHT臂整層對位、遮擋、mask、recipe、最終PNG | 先前RIGHT來源的劍軸REVIEW另列，不會因左手試產清除 |
| 8 | 統一viewer新增版本，保留新raw、色塊/多視角、左手放大與審查 | 不填滿其他方向或假造完整8格動畫 |

導引建置遇Pillow MaxFilter(1)原生崩潰兩次，已記錄及修正，非產圖模型失敗。[建置失敗](checks/build-failure-record.md)。座標框架的三項標準unittest通過，仍需看實際圖與整鏈。

[實際prompt](attempts/R008-NW-F05-BODY-A01/prompt.txt) · [輸入及hash](attempts/R008-NW-F05-BODY-A01/inputs.json) · [試產契約](contracts/trial-v1.json) · [關節資料](guide-variants/V02/model/F05-left-hand-rig.json)
''')
print(job)
