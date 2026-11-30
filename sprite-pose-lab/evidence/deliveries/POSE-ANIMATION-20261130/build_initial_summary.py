"""Summarize INITIAL eight atlas trials R004-R006; later SW fixes are separate."""
from pathlib import Path
import hashlib
import importlib.util
import json
from PIL import Image

BASE=Path(__file__).resolve().parent
# BASE is evidence/deliveries/episode: its third parent is the Lab.
APP=BASE.parents[2]
CASES={'N':'R005','NE':'R006','E':'R006','SE':'R004','S':'R006','SW':'R006','W':'R006','NW':'R006'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,obj):
    data=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
    if path.exists():assert path.read_bytes()==data,'Preserve previous summary'
    else:path.write_bytes(data)


def main():
    assert (APP/'viewer').exists(),APP
    spec=importlib.util.spec_from_file_location('atlas',APP/'tools/export_pose_atlas.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    directions=[];all_flags={};valid_invocations=0;flagged_invocations=0;raw_hashes=set();selected_hashes=set();call_count=0
    for d,rid in CASES.items():
        round_path=APP/'evidence/experiments'/rid;raw=m.raw_for_direction(round_path,d);job=raw.parent
        meta=json.loads((job/'gui-result.json').read_text(encoding='utf-8'));packet=json.loads((job/'tool-packet.json').read_text(encoding='utf-8'));assert meta['actual_tool_packet']==packet
        identity=meta['tool_call_identity'];calls=identity.get('actual_image_call_count',identity.get('per_job_call_count'));assert calls==1;call_count+=calls
        exported=round_path/'exports'/d;recipe=json.loads((exported/'extraction.json').read_text(encoding='utf-8'))
        if rid=='R004':profiles=[round_path/'checks/NATIVE-A01/receipt.json',round_path/'checks/NATIVE-RAW08-A02/receipt.json']
        else:
            run='A02'if d=='NE'else'A01'
            profiles=[round_path/'checks'/f'ATLAS-NATIVE-{d}-{run}'/'receipt.json']
        by_sha={};profile_rows=[]
        for p in profiles:
            q=json.loads(p.read_text(encoding='utf-8'));profile_rows.extend(q['rows'])
        for row in profile_rows:
            valid_invocations+=len(row['checks']);flagged_invocations+=sum(c['exit_code']!=0 for c in row['checks']);by_sha[row['sha256']]=row['checks']
        with Image.open(raw)as im:
            assert im.size==(1254,1254)and im.mode=='RGBA'
            for row in recipe['rows']:
                p=exported/row['raw_cell'];assert sha(p)==row['sha256']
                with Image.open(p)as cell:assert cell.tobytes()==im.crop(tuple(row['rect'])).tobytes()
        unique_flags={}
        for row in recipe['rows'][:8]:
            assert row['sha256']in by_sha,'Unverified raw candidate '+d+'/'+row['frame']
            flags=[c['mode']for c in by_sha[row['sha256']]if c['exit_code']!=0];unique_flags[row['frame']]=flags
            for flag in flags:all_flags[flag]=all_flags.get(flag,0)+1
            raw_hashes.add(row['sha256'])
        for f in recipe['frames']:
            assert sha(exported/f['selected'])==f['sha256'];selected_hashes.add(f['sha256'])
        assert (exported/'frames/F08.png').read_bytes()==(exported/'frames/F01.png').read_bytes()
        with Image.open(exported/'raw-cells/EMPTY09.png')as im:empty_max=im.getchannel('A').getextrema()[1]
        directions.append({'direction':d,'round':rid,'job_id':job.name,'model_calls':calls,'raw_atlas_sha256':sha(raw),'native_canvas':[1254,1254],'raw_candidate_cells':8,'selected_exposures':8,'selected_source_cells':7,'duration_ms':745,'requested_role_model':meta.get('requested_role_model',meta.get('model',{}).get('requested_model','UNKNOWN')),'provider_returned_model':'UNKNOWN','exact_backing_image_model':'UNKNOWN','raw_cells_with_program_flags':sum(bool(v)for v in unique_flags.values()),'flags':unique_flags,'empty9_alpha_max':empty_max,'extraction_sha256':sha(exported/'extraction.json')})
    browser=json.loads((BASE/'checks/ATLAS-A04/receipt.json').read_text(encoding='utf-8'));runs=browser['results'][0]['directionRuns'];assert len(runs)==8 and all(r['finalFrame']=='F08'and not r['playing']for r in runs)
    summary={'id':'POSE-INITIAL-EIGHT-ATLAS-SUMMARY','scope':'R004-R006 initial ATLAS-V001 only; excludes R001-R003 single frames and later R007/R008 SW head correction',
      'counts':{'model_image_calls':call_count,'raw_atlases':8,'returned_native_pngs':8,'image_service_errors':0,'automatic_retries':0,'candidate_raw_cells':64,'distinct_raw_cell_hashes':len(raw_hashes),'selected_exposures':64,'selected_unique_source_hashes':len(selected_hashes),'diagnostic_animations':8,'valid_shared_checker_invocations':valid_invocations,'flagged_checker_invocations':flagged_invocations,'unique_raw_cells_checked':64,'unique_raw_cells_with_flags':sum(r['raw_cells_with_program_flags']for r in directions),'invalid_source_check_invocations_preserved_excluded':32,'corrected_postprocess_source_mismatch_runs':1,'ai_reviewed_atlases':8,'ai_reviewed_raw_cells':64,'owner_accepted_new_cells':0,'owner_confirmed_defect_artifacts':1,'owner_reviewed_cells':'UNSPECIFIED_SCOPE_NOT_COUNTED_AS_64'},
      'criteria':{'returned_native_pngs':'Exact per-job artifact hash, packet, named destination and native1254 RGBA verified; not anatomy/art success','program_flags':'Nonzero shared mode result per raw cell; fringe flag is not automatic art rejection. Duplicate selectedF08 check counted in invocations, raw candidate denominator deduplicated.','ai':'Ordered static review; known issues/UNKNOWN retained, not owner acceptance','owner':'SW direction-level face-SE defect confirmed; no per-cell coverage or acceptance inferred'},
      'program_unique_cell_flags_by_mode':all_flags,'directions':directions,
      'known_findings':{'hard_grid_ownership':['W/F04 contains F05 tip','W/F05 blade cut at fixed cell boundary'],'view_or_occlusion':['N/F06 exposed blade unlike guide occlusion','E/F02-F04 front-oblique drift','SW head facesSE while actionSW'],'arm_ownership':['W/F01,F07,rawF08 vs F05 attribution inconsistency'],'raw_recovery_drift':['SE rawF08 about16px up','NW rawF08 about26px up; selectedF07->F08 about28px jump'],'pose_adherence':['NE F06 arm straighter, stride wider than guide'],'unknown':['palm/thumb laterality where insufficient pixels','actual weight-bearing']},
      'browser':{'receipt':'checks/ATLAS-A04/receipt.json','observed_directions':len(runs),'all_eight_phases_observed_each':True,'all_once_end_F08':True,'scope':'Software timing/control behavior only, no art acceptance'},
      'owner_animation_review':'NOT_REVIEWED','F08_policy':'All raw cell8 preserved; playback8 byte-copies cell1. Reuse does not prove natural recovery.','backing_image_model':'UNKNOWN'}
    save(BASE/'initial-eight-summary.json',summary)
    lines=['# 初版八方向動作診斷統計','','文件ID：POSE-INITIAL-ATLAS-STATS｜版本1.0｜2026-11-30｜狀態 DIAGNOSTIC_ONLY／存在已知缺陷。','','範圍為R004～R006、ATLAS-V001，不含先前單格與後續SW頭參照／修正版。','', '|項目|計數與判準|','|---|---|']
    for label,value in [('影像模型呼叫','8次／8張1254² RGBA圖集；服務回圖8，服務錯誤0，0重試；不等於8向美術通過'),('原生候選格','64個（含W格界失敗），同張圖內各格非獨立試驗'),('播放','8方向×8曝光；56種選用來源格，745ms一次停F08；原生第8格另存'),('程式檢查',f'{valid_invocations}模式執行／{flagged_invocations}次旗標；64原生候選格皆有旗標。NE錯來源的32次檢查另保留、不算有效品質分母'),('AI覆核','8原圖集／64原格有序靜格；W跨格、SW面向、N遮擋等缺陷分列，掌指／承重仍未知'),('作者','SW臉朝SE的方向層缺陷確認1件；未指定逐格覆蓋，新格接受0，不推成64格都已審'),('模型','requested role gpt-6-luna；provider-returned與實際image model均UNKNOWN')]:lines.append(f'|{label}|{value}|')
    lines+=['','逐格來源與模式旗標見initial-eight-summary.json；已知缺陷見viewer/qa-findings.json及各輪reviews。瀏覽器8向實播只驗軟體時間／控制，不代替動作或美術驗收。','']
    p=BASE/'INITIAL_STATISTICS.md';data='\n'.join(lines).encode();assert not p.exists()or p.read_bytes()==data;p.write_bytes(data)
    print(json.dumps(summary['counts']))


if __name__=='__main__':main()
