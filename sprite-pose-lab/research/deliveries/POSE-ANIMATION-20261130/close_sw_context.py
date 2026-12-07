"""Record the head-context sequence; no generation or raw-image edits."""
from pathlib import Path
import json
from PIL import Image

APP=Path(__file__).resolve().parents[3]
EXP=APP/'evidence/experiments'


def save(path,obj):
    data=obj if isinstance(obj,str)else json.dumps(obj,ensure_ascii=False,indent=2)+'\n'
    assert not path.exists(),'Preserve previous closeout'
    path.write_text(data,encoding='utf-8')


def workflow(round_id,status,steps,limits):
    text=f'# {round_id} 逐步工作紀錄\n\n文件ID：POSE-{round_id}-WORKFLOW｜版本1.0｜2026-11-30｜狀態 {status}。\n\n'
    text+='|步驟|做了什麼|改善／不足與下一步|\n|---|---|---|\n'
    for i,(action,result)in enumerate(steps,1):text+=f'|{i}|{action}|{result}|\n'
    return text+'\n'+limits+'\n'


b=EXP/'R007';q=json.loads((b/'checks/NATIVE-A01/receipt.json').read_text(encoding='utf-8'))
save(b/'WORKFLOW.md',workflow('R007','COMPLETE_DIRECTION_REFERENCE_SUPPORTED',[
 ('作者確認V001 SW臉朝SE，綁原圖hash；逐格範圍未指定','新格接受0，方向層缺陷與逐格驗收分開'),
 ('B頭crop650,530,815,682供身份，SW/F01 3D頭crop放大6x供相機','face-forward由既有world/camera_project投影，中心與SW landmark差<1e-6；箭頭在頭輪廓外'),
 ('凍結1head call/0retry、有序refs/hash；8guard測試和原Astra21檔預審','只開頭參照job；原Luna一次raw1254²RGBA exactcopy，父hold byte-restored'),
 ('原Astra檢鼻中線、遠近眼頰、耳顎頸與B身份','方向與身份可辨才允許準備R008；頭像作者尚未驗收，不是sprite候選格'),
 ('頭raw綁R008第三ref，完整人物另生成','沒有貼頭／鏡像，R008另審一次額度，不能由頭對就推整段對'),
 ('原生4模式與三底檢查保存NATIVE-A01','matte-residue有旗標，其他3模式無旗標；此QC晚於reference admission與R008使用，是流程不足，後續應先QC再允許當ref')
 ],'改善：頭本身可讀SW左前3/4，身份可辨。仍不足：新頭非作者接受、matte旗標須三底覆核；不保證帶動全身相位。下一輪R008使用精確raw/hash和角色分工文字，不把參照當最終部件。'))
save(b/'outcome.json',{'experiment':'R007','output_kind':'HEAD_REFERENCE','image_calls':1,'raw_references':1,'sprite_candidate_cells':0,'automatic_retries':0,'native_size':q['native_size'],'raw_sha256':q['raw_sha256'],'program_flagged_reference':True,'flag_modes':[c['mode']for c in q['checks']if c['exit_code']],'ai_direction':'SUPPORTED_SW_FRONT_LEFT_THREE_QUARTER','ai_identity':'RECOGNIZABLE_B','owner_review':'NOT_REVIEWED','backing_image_model':'UNKNOWN','process_limitation':'Native QC performed after identity/direction admission and R008 use; future admission must include native QC first.'})
b=EXP/'R008';receipt=json.loads((b/'checks/ATLAS-NATIVE-SW-A01/receipt.json').read_text(encoding='utf-8'));rows=[]
for frame in ['F01','F07','F08']:
    a=Image.open(b/f'exports/SW/raw-cells/{frame}.png').getchannel('A').point(lambda v:255 if v>=128 else 0)
    rows.append({'frame':frame,'alpha_ge128_bbox':a.getbbox()})
save(b/'checks/recovery-bounds.json',rows)
save(b/'WORKFLOW.md',workflow('R008','COMPLETE_SW_FACING_IMPROVED_WITH_POSE_DEVIATIONS',[
 ('R007方向／身份門檻獲原Astra支持後，才備本輪','原2-ref底稿完整留history/BASE-PACKET-A01；另加新頭精確raw/GUI/review/ownerfeedback'),
 ('三refs分工：B服裝比例、SW完整pose/camera、新頭管方向','prompt禁止只眼向左、大頭僵貼或鏡像手腳；成品整張人物重新生成'),
 ('3-ref guard與8標準測試；原Astra45檔精確預審','1atlas call/0retry；原Luna exact raw1254²RGBA，無手動合成，父hold byte-restored'),
 ('具名job＋GUI rawSHA、9固定窗／8selected來源驗證、APNG解碼','V002只換SW，其他7向沿V001及原缺陷；F08copyF01/745ms once，原8保留'),
 ('原Astra同格比較V001/V002與全8原格','新鼻線朝左前、F05頭／劍／踩步同向，身份與頭大小可辨；F06較近正面但未回SE'),
 ('逐項查仍不足','F04 guide刀左上，新舊皆右上；F06臂較直／握點外伸；人物比guide大；掌指側別與承重UNKNOWN'),
 ('8raw格32模式和三底；source/cell/animation分開','8格仍有edge-fringe旗標；alpha≥128最近界F03 top9px/F05 left10px，未見跨格；raw8和F01主要上下界接近但像素不同')
 ],'本次與R006SW相同1254²、418格、整張生成；契約comparison_limits[0]沿用早期單格→圖集的解析度差異，結案不套本輪。以changed_context（新頭ref＋分工文字）為準，並保留隨機與模型未知變異；n=1不推一般因果。新SW、頭像與動畫作者尚未驗收。'))
save(b/'outcome.json',{'experiment':'R008','state':'SW_FACING_IMPROVED_CANDIDATE_WITH_REMAINING_POSE_DEVIATION','image_calls':1,'raw_atlases':1,'raw_candidate_cells':8,'selected_exposures':8,'selected_source_cells':7,'diagnostic_animations':1,'automatic_retries':0,'program_checked_raw_cells':8,'program_flagged_raw_cells':receipt['flagged_cells'],'ai_reviewed_raw_cells':8,'ai_facing_support_in_this_single_sheet':8,'ai_remaining_deviation_cells':['F04 sword angle','F06 arm/grip extent'],'head_ref_source':'R007','head_ref_calls_separately_counted':1,'manual_head_composite':False,'per_frame_registration_corrections':[],'owner_accepted_new_cells':0,'backing_image_model':'UNKNOWN','comparison_limits':'Same grid/resolution/granularity as R006SW; extra head reference plus role-text package, random/model variation uncontrolled.'})
print('Head reference and SW atlas closeout recorded separately')
