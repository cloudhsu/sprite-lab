"""Bind the planned viewer implementation separately from immutable art inputs."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    assert read(BASE/'checks/node-tests-result.json')['exit_code']==0
    assert 'pass 4' in (BASE/'checks/node-tests.stdout.log').read_text('utf-8')
    source=BASE.parent/'R037/layers/mapped-contact-window1254.png';dst=BASE/'inputs/mapped-window1254.png';shutil.copyfile(source,dst)
    files=[APP/'viewer/app.js',APP/'viewer/index.html',ROOT/'tests/test_viewer_playback.mjs',BASE/'build_clips.py']
    save(BASE/'contracts/execution-addendum-v1.json',{'id':'R038-EXECUTION-v1','base_contract_sha256':sha(BASE/'contracts/trial-v1.json'),
        'clarification_before_clip_execution':'Art/source snapshots remain fixed. viewer/app.js snapshot denotes BEFORE planned explicitonce change; currentimplementation is separately bound here, not expected byteequal to beforecode. No art/timing/grading criterion changes.',
        'viewer_before_sha256':sha(BASE/'inputs/viewer-app-before.snapshot.js'),'viewer_after_sha256':sha(APP/'viewer/app.js'),
        'implementation_files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in files],
        'supplemental_fixed_analysis_mask':{'source':source.relative_to(APP).as_posix(),'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst),
            'purpose':'Same pre-existingR037 spatialwindow support; no fit or selection from new temporal metrics'},
        'descriptive_metric':'PremultipliedRGBA absolute change per transition; verify outsidewindow temporaldifference same. No acceptance threshold or opticalflow/bone claim.',
        'standard_node_tests':'4PASS from retained node--test result; stdoutprintingwrapper failed later duecp950, tests themselves alreadycompleted0',
        'image_calls':0})
    save(BASE/'reviews/astra-preflight.json',{'source':'Actual existing /root/astra_art_review preflight response;root transcription',
        'status':'DIAGNOSTIC_ALLOWED','source_copies_verified':20,'base_contract_sha256':sha(BASE/'contracts/trial-v1.json'),
        'timing_caution':'F04starts230ms; only stoppedstate timestamp proves end295ms. Laststill alone is insufficient.',
        'review_modality':'Orderedstills=>sequentialobservation only; subjective1xmotion UNKNOWN unless actually observed',
        'permission_scope':'Zero-call diagnostic only; R036source geometry and formaladoption unchanged',
        'implementation_addendum':'Separately records planned viewer code and descriptive measurement mask; artconditions unchanged'})
    save(BASE/'checks/node-output-encoding-recovery.json',{'status':'TESTS_PASSED_WRAPPER_PRINT_FAILED','actual_node_exit_code':0,'actual_standard_tests_passed':4,
        'wrapper_error':'UnicodeEncodeError cp950 cannot print nodecheckmark after rawstdout/stderr and exit already saved',
        'action':'Preserve actualUTF8logs; do not reruntests fordisplayfailure; futurewrapper printsJSONsummary only','new_image_calls':0})
    print(json.dumps({'status':'R038_EXECUTION_BOUND','implementation_files':len(files),'image_calls':0}))


if __name__=='__main__':main()
