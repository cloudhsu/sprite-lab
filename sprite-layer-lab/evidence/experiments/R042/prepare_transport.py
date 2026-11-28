"""Reuse literal wrapper, exact-call capture and write-once hold guards."""
from pathlib import Path
import hashlib,importlib.util,json
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];OLD=BASE.parent/'R039';JOBID='R042-SE-F02-VISIBLE-BLADE-A01'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    source=BASE.parent/'R036/prepare_transport.py';spec=importlib.util.spec_from_file_location('r036_literal_wrapper',source);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);job=BASE/'attempts'/JOBID
    code=m.TEMPLATE.replace('__PACKET__',str(job/'tool-packet.json')).replace('__INPUTS__',str(job/'inputs.json')).replace('__PACKET_HASH__',sha(job/'tool-packet.json')).replace('__INPUTS_HASH__',sha(job/'inputs.json')).replace('__KEY__','R042_exact_blade_result')
    with (job/'function-call.js').open('x',encoding='utf-8') as f:f.write(code)
    prompt=('R042 existing Luna only; explicit cwd D:\\Cloud\\sprite-lab\\sprite-layer-lab. Job evidence/experiments/R042/attempts/'+JOBID+'. '
      'Read R042/contracts/preflight-v1.json and job inputs; verify boundhashes/hold/raw absent. View ONLY4 packetrefs. Execute function-call.js VERBATIM via functions.exec. '
      'ONE built-in image_gen transparenttrue, ZERO retries. No other sessions/services/config/Git. Byte-copy only exact output_hint PNG to raw.png, native RGBA unchanged, never latestsearch. '
      'Save gui-result.json: actual_tool_packet, actual_submitted_prompt, ordered_reference_paths, raw_source fullpath, raw_sha256, source_sha256, dimensions, alpha, exposed model info(null unknown). '
      'Mapping/tool failure stop, no second call. Return paths.')
    assert len(prompt.encode())<=1000
    with (job/'dispatch-message.json').open('x',encoding='utf-8') as f:json.dump({'threadId':'01a1ec7e-b958-7c41-a61c-63f19eba1669','prompt':prompt},f,indent=2);f.write('\n')
    for name in ['capture_call.py','verify_exact_artifact.py','dispatch.py','activate_trial.py','close_hold.py']:
        s=(OLD/name).read_text('utf-8').replace('R039-SE-F02-BLADE-MATERIAL-A01',JOBID).replace('R039','R042')
        s=s.replace('preflight-candidate-v2.json','preflight-candidate-v1.json').replace('preflight-unit-v2-result.json','preflight-unit-v1-result.json')
        if name=='close_hold.py':s=s.replace('marker=b\'"R036-SE-F03-CONTACT-B-A01"\'','marker=b\'"R039-SE-F02-BLADE-MATERIAL-A01"\'')
        with (BASE/name).open('x',encoding='utf-8') as f:f.write(s)
    with (BASE/'checks/transport-lineage.json').open('x',encoding='utf-8') as f:json.dump({'source':'R039 singlejob guards/capture/fullartifact; R036literalwrapper','wrapper_sha256':sha(source),'changes':'Round/job/path identifiers; candidatev1 proof; closeanchor lastcompletedR039. No generation codealgorithm change.','image_calls':0},f,indent=2);f.write('\n')
    print('R042_EXACT_ONE_CALL_TRANSPORT_READY_NO_DISPATCH')
if __name__=='__main__':main()
