"""Actual image results, source geometry limits and per-step assessment."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
import numpy as np
root=Path(__file__).resolve().parent;project=root.parents[2];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x',encoding='utf-8') as f:
  if isinstance(v,str):f.write(v)
  else:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
now=datetime.now(timezone.utc).isoformat();qc=json.loads((root/'checks/technical-A01/report.json').read_text(encoding='utf-8'))
style=json.loads((root/'reviews/ASTRA-style-A02.json').read_text(encoding='utf-8'))
for path,meta in style['reviewed_files'].items():assert sha(root/path)==meta['sha256']
assert len(qc['calls'])==2 and all(c['raw_returned'] and c['exact_call_source_hash_matches'] for c in qc['calls'])
fidelity=[]
for call in qc['calls']:
 folder=root/'attempts'/call['attempt'];authored=(folder/'prompt.txt').read_text(encoding='utf-8');reported=json.loads((folder/'response.txt').read_text(encoding='utf-8'))['actual_submitted_prompt']
 equivalent=authored.rstrip('\r\n')==reported.rstrip('\r\n');assert equivalent,call['attempt']
 fidelity.append({'attempt':call['attempt'],'bytewise_equal':authored==reported,'equal_except_terminal_newline':equivalent,
                  'difference':'NONE' if authored==reported else 'TERMINAL_NEWLINE_OMITTED_IN_EXECUTOR_REPORT',
                  'authored_chars':len(authored),'executor_reported_chars':len(reported)})
put(root/'checks/prompt-fidelity.json',fidelity)
cal=json.loads((root/'contracts/global-framing-calibration-v1.json').read_text(encoding='utf-8'));s=cal['uniform_scale'];translation=np.array(cal['translation'])
obs=json.loads((root/'observations/raw/R008-NW-F05-BODY-A01-ASTRA.json').read_text(encoding='utf-8'))['cases'][0]
rig=json.loads((root/'guide-variants/V02/model/F05-left-hand-rig.json').read_text(encoding='utf-8'))
import sys
sys.path.insert(0,str(root.parent/'R004'));sys.path.insert(0,str(project/'tools'))
from pose3d_renderer import camera_project
from projection_length import conditional_length
camera=json.loads((root.parent/'R004/variants/V05/projection/camera.json').read_text(encoding='utf-8'));pxscale=camera['scale_px_per_unit']*1254/512;origin=np.array(camera['origin'])*1254/512
mapping={'Lshoulder_proxy':'S','Lelbow_proxy':'E','Lwrist_cuff_center':'W_carpal','Lhand_center':'C_hand_center'}
checks=[]
for n,worldkey in mapping.items():
 p=obs['points'][n];expected=camera_project(np.array([rig[worldkey]]),135)[0,:2]*pxscale+origin;registered=s*np.array(p['xy'])+translation
 checks.append({'name':n,'original_observation_xy':p['xy'],'registered_xy':registered.tolist(),'expected_graphic_proxy_xy':expected.tolist(),
                'distance_after_registration_px':float(np.linalg.norm(registered-expected)),'used_for_registration_fit':False,
                'type':'IndependentAstra image graphic estimate afterknownposeconcept;not biologicaljointtruth.'})
pitch=np.radians(30);yaw=np.radians(135);normal=[-np.sin(yaw)*np.cos(pitch),np.cos(yaw)*np.cos(pitch),np.sin(pitch)]
est=conditional_length(rig['E'],rig['W_carpal'],s*np.array(obs['points']['Lelbow_proxy']['xy'])+translation,s*np.array(obs['points']['Lwrist_cuff_center']['xy'])+translation,
                       normal,pxscale,s*obs['points']['Lelbow_proxy']['approx_error_px'],s*obs['points']['Lwrist_cuff_center']['approx_error_px'])
put(root/'checks/registered-left-proxy-checks.json',{'graphic_points':checks,'conditional_forearm_estimate':est,
 'limits':'Not an independent2D->3Danatomyproof. Conditionalestimateassumesexpected3Ddirection;sourceclothingproxyerrorandposthocregistrationreported.'})
put(root/'STATISTICS.md',f'''# R008實際產圖與檢查統計

文件ID：DOC-R008-STATISTICS｜版本：1｜日期：2026-11-18｜狀態：實際完成2次回圖／仍為單格試產

| 項目 | 實際結果 | 界線 |
| --- | --- | --- |
| 產圖呼叫 | 2次、2次回圖、0次未回圖；生成耗時合計{sum(c['execution']['elapsed_seconds'] for c in qc['calls']):.1f}秒 | BODY1次＋局部手部風格1次，不是2張最終格成功 |
| 來源映射 | 2份精確工具output來源hash一致；prompt1份逐字相同、另1份僅回報少末尾換行 | 僅比較executor回報；兩份正文一致，原稿與回報皆保留。底層影像模型未公開 |
| BODY原圖A01 | LEFT_SUPPORTED高信心；布局FAIL、手部簡模畫風FAIL | 右手不在BODY來源；不能算完整人物通過 |
| 局部A02 | LEFT_SUPPORTED高信心；機械線減少，未見新翻掌／折腕 | 小指最大輪廓位移約3.6個原生裁圖像素；非完全不變輪廓 |
| 最終格分母 | 1個NW/F05，保留V001/V002共2版 | 不能當2個獨立成功格或8格動畫 |
| Astra最終複查 | 左手有像素證據、持劍手支持右手、腕口未見補丁邊 | 遠側肩肘被遮保持未知；保留RIGHT劍軸REVIEW；候選0 |
| 使用者人工 | 本輪未審查 | 問題數未評估，不填0缺陷；不混入R005/R006人工統計 |
| 自動QC | {len(qc['images'])}個唯一PNG，至少一旗標{qc['flagged_unique_images']}張 | STYLE局部raw的護臂按上下文裁圖延伸到右邊，是預期tile邊界；最終兩圖無裁切旗標。兩個合成圖有edge-fringe啟發式待複核，非全通過 |
| 導引程式 | 2次Pillow原生崩潰後修正；V01肩軸轉檢查被否決，V02正向模型准許單次試產 | 建置錯誤、導引否決、API回圖失敗與美術缺陷分開 |
| 機械重組 | V001兩層、V002三層均逐像素可重組；V002手區外與原RIGHT不變 | 這是可追溯性，不替代人體/畫風驗收 |

自動QC各模式旗標／分母：{', '.join(q['mode']+' '+str(len(q['flagged_image_sha256']))+'/'+str(q['unique_images_checked']) for q in qc['QC'])}。[原始log、退出碼與去重](checks/technical-A01/report.json)。

BODY模型未保留原比例，因此用了後見的全BODY等比校準：s={s:.6f}，translation={[round(x,2) for x in translation]}。只有整層scale/translation，沒有鏡射、旋轉、逐骨拉長。三個擬合錨點為root的head/雙sole圖像估點。Astra另觀測的左肩/肘/腕口/掌心未參與擬合，校準後到導引差依序為{[round(c['distance_after_registration_px'],1) for c in checks]}px。衣物估點不冒充骨關節；[完整投影與條件長度資料](checks/registered-left-proxy-checks.json)。

本輪同時更換完整腕掌模型、左臂姿勢、參考分工與prompt，不能歸因單一句prompt有效，也不混入R006匹配A/B。沒有完整人物生產成功率主張。
''')
put(root/'ASSESSMENT.md','''# R008步驟改善與不足

| 步驟 | 實際改善 | 仍不足 |
| --- | --- | --- |
| 定義掌指 | 補上掌面、橈尺側、拇指根、指序及甲面；可提出右手讀法與五甲面矛盾 | 簡化人體仍非完整肌腱／關節組織模型 |
| 檢查全臂 | 沿舊點位的V01肩軸轉過大而拒絕；V02從中立正向建立，避免只轉腕口 | 只驗單一F05；其他七格/方向未驗 |
| 正式BODY生成 | 真實新raw中左手有強像素支持，未見腕翻面 | 未遵守全角色比例；手套用簡模方掌/環線 |
| 全BODY校準 | 全層等比與平移恢復場景大小；原始FAIL不覆寫 | 後見補救、非prompt輸出直接成功；不證明3D骨長已還原 |
| 局部風格編輯 | 原生已辨LEFT作唯一手形目標；環帶改短皺褶、保留五甲面與指序 | 輪廓有小幅位移，指向仍需實圖複核；不能只因以正確手作底就放行 |
| 來源與合成 | 三個實際層、兩次raw、局部mask、全部變換可重建；區外及RIGHT像素不變 | 保留RIGHT軸REVIEW與最終edge-fringe旗標，正式候選0 |
| 團隊複核 | root與沿用Astra先檢雙手、腕臂與接縫，未把基本解剖排錯作為使用者工作 | 非嚴格盲測；被遮遠肩肘不補造結論 |

目前可支持的是這張試產左手的本體手別與皮膚畫風改善；不能推論整個八向揮劍已成功。原始提示詞、參考、多視角、raw、失敗與後見補救都保留。
''')
outcome={'recorded_at_utc':now,'status':'ACTUAL_F05_MODEL_TRIAL_WITH_REMAINING_DEFECTS','image_calls':2,'image_returns':2,'image_no_return':0,
 'distinct_final_frames':1,'versions':['R008-V001','R008-V002'],'ready_candidates':0,
 'new_left_hand':'LEFT_SUPPORTED_HIGH','local_style':'IMPROVED','new_visible_wrist_flip':False,
 'source_BODY_layout':'FAIL_RETAINED','post_hoc_uniform_BODY_calibration':True,'retained_RIGHT_weapon_axis':'REVIEW',
 'final_QC_edge_fringe':'FLAGGED_PENDING_ADJUDICATION','actual_user_review':'NOT_REVIEWED','underlying_image_model':None,
 'step_attribution':'Combinednewanatomicalguide/pose/reference/promptstrategy;notprompt-onlycausality.',
 'full_8_frames_or_8_views_complete':False,'skill_files_modified':False}
put(root/'outcome.json',outcome)
# Update current viewer disposition only; retain original recipes and prior index snapshots.
catpath=project/'viewer/catalog.json';before=catpath.read_bytes();put(root/'history/catalog'/('before-final-review-'+hashlib.sha256(before).hexdigest()+'.json'),json.loads(before));cat=json.loads(before)
for v in cat['versions']:
 if v['id']=='R008-V002':
  f=v['directions']['NW']['frames'][0];f['verdict']='真實新圖／左手與畫風複查支持，仍為試產'
  f['note']='五甲面支持LEFT，腕口未見新翻轉或補丁邊；手區外及RIGHT不變。保留BODY原始布局FAIL、RIGHT軸REVIEW及edge-fringe旗標。'
  f['sources'] += [{'label':'A02與V002實際像素審查','path':'../evidence/experiments/R008/reviews/ASTRA-style-A02.json'},
                   {'label':'本輪統計MD','path':'../evidence/experiments/R008/STATISTICS.md'},{'label':'每步改善與不足','path':'../evidence/experiments/R008/ASSESSMENT.md'}]
catpath.write_text(json.dumps(cat,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for p in [root/'00_README.md',root/'WORKFLOW.md']:
 old=p.read_bytes();snap=root/'history/docs'/(p.stem+'-'+hashlib.sha256(old).hexdigest()+'.md');snap.parent.mkdir(parents=True,exist_ok=True);snap.write_bytes(old)
 text=old.decode('utf-8');lines=text.splitlines();lines[1:1]=['','**目前已完成2次真實回圖與V001/V002合成。最新版是R008-V002；左手有像素支持，仍保留未解缺陷，不列正式候選。**','', '[統計](STATISTICS.md) · [逐步評估](ASSESSMENT.md) · [實際新圖](http://127.0.0.1:8765/viewer/#version=R008-V002&direction=NW&frame=0&inspection=final)']
 p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
holdpath=project/'runtime/generation-hold.json';old=holdpath.read_bytes();put(root/'history'/('generation-hold-after-trials-'+hashlib.sha256(old).hexdigest()+'.json'),json.loads(old));hold=json.loads(old)
hold['completed_trial_jobs']=list(hold.get('allowed_trial_jobs',{}));hold['allowed_trial_jobs']={};hold['active']=True;hold['note']='Two authorizedR008trialsfinished.Allotherunreviewedjobsstillheld.Futuretrialsneedtheirnewreviewedpreflight.'
holdpath.write_text(json.dumps(hold,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
with (project/'evolution.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'event_id':'EV-026','recorded_at_utc':now,'type':'ACTUAL_ARTICULATED_LEFT_HAND_TRIAL_AND_LOCAL_STYLE_REPAIR','round':'R008','image_calls':2,'ready_candidates':0,'latest_image':'R008-V002/NW/F05','raw_layout_FAIL_preserved':True},ensure_ascii=False)+'\n')
print(json.dumps({'image_calls':2,'new_image':'R008-V002','left_hand':'SUPPORTED','remaining_defects':True,'ready':0}))
