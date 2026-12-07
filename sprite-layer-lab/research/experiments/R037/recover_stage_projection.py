"""Append a truthful recovery record; do not rerun composition or prior writes."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    proof=json.loads((BASE/'checks/input-coordinate-proof.json').read_text('utf-8'))
    pre=BASE/'reviews/astra-preflight.json';before=sha(pre);value=json.loads(pre.read_text('utf-8'))
    value['max_shared_point_difference_px']=max(v['max_abs_rounding_error'] for v in proof['guide_point_crosscheck'])
    pre.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode())
    entry=APP/'00_START_HERE.md';shutil.copyfile(entry,BASE/'history/before-stage-recovery/00_START_HERE.md')
    text=entry.read_text('utf-8');text=text.replace('狀態R032量點校準／舊臂手UNKNOWN保留／正式接受0','狀態R036局部生成／R037全身診斷／舊比例UNKNOWN／正式接受0',1);entry.write_bytes(text.encode())
    with (BASE/'checks/stage-projection-recovery.json').open('x',encoding='utf-8') as stream:
        json.dump({'status':'RECOVERED_WITHOUT_RERUNNING_PRIOR_MUTATIONS','original_process_exit_code':1,
            'error':'ValueError Unknown stage: plan; stage registry uses design',
            'already_completed':'Result documents, raw actualAstra transcription, catalogverdict, ENTRY/PLAN updates preserved',
            'not_completed_at_error':'Firststage event and subsequent UI projections; no stage event yet appended',
            'recovery':'Use registered design stage; resume only stage/report/evolution tail; explicit build_stage_board',
            'preflight_numeric_transcription_correction':{'before_sha256':before,'after_sha256':sha(pre),'exact_value_from_coordinate_proof':value['max_shared_point_difference_px'],'original_retained':'history/before-stage-recovery/astra-preflight.json'},
            'entry_header':'Correct stale R032 label; no acceptance change','new_image_calls':0},stream,ensure_ascii=False,indent=2);stream.write('\n')
    from document_results import record_tail
    record_tail()


if __name__=='__main__':main()
