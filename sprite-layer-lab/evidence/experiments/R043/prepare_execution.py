"""Reuse R042v2 guarded execution/application; bind guide input exclusion."""
from pathlib import Path
import hashlib,importlib.util,json
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];OLD=BASE.parent/'R042';JOBID='R043-SE-F02-VISIBLE-BLADE-A01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    for name in ['capture_call.py','verify_exact_artifact.py','dispatch.py','activate_trial.py','close_hold.py','analyze_apply.py','presentation.py']:
        s=(OLD/name).read_text('utf-8').replace('R042','R043')
        if name=='activate_trial.py':s=s.replace('preflight-candidate-v2.json','preflight-candidate-v1.json').replace('preflight-unit-v2-result.json','preflight-unit-v1-result.json')
        if name=='close_hold.py':s=s.replace('R039-SE-F02-BLADE-MATERIAL-A01','R042-SE-F02-VISIBLE-BLADE-A01')
        if name=='analyze_apply.py':
            anchor="    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked"
            assert s.count(anchor)==1;s=s.replace(anchor,"    recipe['forbidden_guide_raster_sha256']=sorted(set(recipe['forbidden_guide_raster_sha256'])|set(read(BASE/'checks/guide-support.json')['forbidden_final_raster_hashes']))\n"+anchor)
        with (BASE/name).open('x',encoding='utf-8') as f:f.write(s)
    source=BASE.parent/'R036/prepare_transport.py';spec=importlib.util.spec_from_file_location('literal_r036_wrapper',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);job=BASE/'attempts'/JOBID
    code=m.TEMPLATE.replace('__PACKET__',str(job/'tool-packet.json')).replace('__INPUTS__',str(job/'inputs.json')).replace('__PACKET_HASH__',sha(job/'tool-packet.json')).replace('__INPUTS_HASH__',sha(job/'inputs.json')).replace('__KEY__','R043_exact_blade_result')
    with (job/'function-call.js').open('x',encoding='utf-8') as f:f.write(code)
    prompt=('R043 existing Luna only; explicit cwd D:\\Cloud\\sprite-lab\\sprite-layer-lab. Job evidence/experiments/R043/attempts/'+JOBID+'. Read R043/contracts/preflight-v1.json and job inputs; verify allboundhashes/hold/rawabsent. View ONLY4 packetrefs; execute function-call.js VERBATIM via functions.exec. ONE built-in image_gen transparenttrue, ZERO retries. No other sessions/services/config/Git. Byte-copy only exact output_hint PNG to raw.png, nativeRGBA unchanged, never latestsearch. Save gui-result.json: actual_tool_packet, actual_submitted_prompt, ordered_reference_paths, raw_source fullpath, raw_sha256, source_sha256, dimensions, alpha, exposed model info(null unknown). Mapping/tool failure stop, no secondcall. Return paths.')
    assert len(prompt.encode())<=1000
    with (job/'dispatch-message.json').open('x',encoding='utf-8') as f:json.dump({'threadId':'01a1ec7e-b958-7c41-a61c-63f19eba1669','prompt':prompt},f,indent=2);f.write('\n')
    with (BASE/'checks/execution-lineage.json').open('x',encoding='utf-8') as f:json.dump({'source':'FrozenR042v2 guards/nativegate/application/presentation;R036literalwrapper','shared_blade_core_sha256':sha(BASE/'blade_core.py'),'original_R042_blade_core_sha256':sha(OLD/'blade_core.py'),'operator_byte_equal':(BASE/'blade_core.py').read_bytes()==(OLD/'blade_core.py').read_bytes(),'changes':'Round/job IDs, candidatev1 naming, closeanchorR042, guidehashes appended tofinaldeny. Sourcegate thresholds/masks/operator unchanged.','requested_role':'Existinggpt-6-luna','last_actual_tool_evidence':'R042selected-execution; not proofnextcall succeeds','new_image_calls':0},f,indent=2);f.write('\n')
    print('R043_EXACT_EXISTING_ROLE_EXECUTION_READY_NO_DISPATCH')
if __name__=='__main__':main()
