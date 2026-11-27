"""Reuse proven literal function wrapper and selected exact-call validators."""
from pathlib import Path
import hashlib,importlib.util,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/'R036'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    spec=importlib.util.spec_from_file_location('r036_transport_template',PARENT/'prepare_transport.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    job=BASE/'attempts/R039-SE-F02-BLADE-MATERIAL-A01'
    code=module.TEMPLATE.replace('__PACKET__',str(job/'tool-packet.json')).replace('__INPUTS__',str(job/'inputs.json')).replace('__PACKET_HASH__',sha(job/'tool-packet.json')).replace('__INPUTS_HASH__',sha(job/'inputs.json')).replace('__KEY__','R039_exact_material_result')
    with (job/'function-call.js').open('x',encoding='utf-8') as stream:stream.write(code)
    prompt=('R039 existing Luna only; cwd D:\\Cloud\\sprite-lab\\sprite-layer-lab. Job evidence/experiments/R039/attempts/R039-SE-F02-BLADE-MATERIAL-A01. '
        'Read R039/contracts/preflight-v1.json and inputs, verify hashes/hold and raw absent. View only4 packetrefs. Execute job/function-call.js VERBATIM via functions.exec. '
        'ONE built-in image_gen, transparenttrue, ZERO retries; no other agents/services/config/Git. Byte-copy only exact output_hint PNG to raw.png, native RGBA unchanged, no latestsearch. '
        'Save gui-result.json with actual_tool_packet, actual_submitted_prompt, ordered_reference_paths, raw_source fullpath, raw_sha256, source_sha256, dimensions, alpha, exposed model info(null unknown). '
        'Any source/mapping/tool failure: stop, no second call. Return paths.')
    assert len(prompt.encode())<=1000
    with (job/'dispatch-message.json').open('x',encoding='utf-8') as stream:json.dump({'threadId':'01a1ec7e-b958-7c41-a61c-63f19eba1669','prompt':prompt},stream,indent=2);stream.write('\n')
    src=(PARENT/'capture_call.py').read_text('utf-8').replace('R036','R039').replace('choices=["A", "B"]','choices=["CANDIDATE"]')
    src=src.replace('f"R039-SE-F03-CONTACT-{args.group}-A01"','"R039-SE-F02-BLADE-MATERIAL-A01"')
    start=src.index('    if args.group == "A":');end=src.index('    print(json.dumps',start);src=src[:start]+src[end:]
    src=src.replace('root_artwork_inspected_before_B','root_artwork_inspected_before_exact_mapping')
    with (BASE/'capture_call.py').open('x',encoding='utf-8') as stream:stream.write(src)
    src=(PARENT/'verify_exact_artifact.py').read_text('utf-8').replace('R036','R039').replace('choices=["A","B"]','choices=["CANDIDATE"]').replace('choices=["A", "B"]','choices=["CANDIDATE"]')
    src=src.replace('f"R039-SE-F03-CONTACT-{args.group}-A01"','"R039-SE-F02-BLADE-MATERIAL-A01"').replace('f"R039-SE-F03-CONTACT-{group}-A01"','"R039-SE-F02-BLADE-MATERIAL-A01"')
    with (BASE/'verify_exact_artifact.py').open('x',encoding='utf-8') as stream:stream.write(src)
    with (BASE/'checks/transport-lineage.json').open('x',encoding='utf-8') as stream:json.dump({'source':'R036 actualwrapper/exact-callvalidators','template_sha256':sha(PARENT/'prepare_transport.py'),
        'changes':'OnejobCANDIDATE, round/jobIDs; removeunusedBcontinuation branch; exactoutput_hint validator unchanged inalgorithm','image_calls':0},stream,indent=2);stream.write('\n')
    print('R039_EXACT_SINGLE_JOB_TRANSPORT_PREPARED_NO_DISPATCH')


if __name__=='__main__':main()
