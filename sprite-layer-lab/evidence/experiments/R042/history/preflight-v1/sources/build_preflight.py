"""Bind actual references, source operators and one-call guards before dispatch."""
from pathlib import Path
import hashlib,json,subprocess,sys
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    cmd=[sys.executable,'-m','unittest','discover','-s','tests','-v'];run=subprocess.run(cmd,cwd=ROOT,capture_output=True)
    for key,value in [('stdout',run.stdout),('stderr',run.stderr)]:
        with (BASE/'checks'/('preflight-unit-v1.'+key+'.log')).open('xb') as f:f.write(value)
    save(BASE/'checks/preflight-unit-v1-result.json',{'command':cmd,'exit_code':run.returncode,'standard_suite':138,'direct_new_controls':7});assert run.returncode==0 and b'Ran 138 tests' in run.stderr
    files=[{'path':p.relative_to(APP).as_posix(),'sha256':sha(p)} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'history' not in p.relative_to(BASE).parts and not p.name.startswith('preflight-candidate')]
    test=ROOT/'tests/test_r042_blade_replacement.py';proof={'id':'R042-PREFLIGHT-CANDIDATE-v1','status':'AWAITING_EXISTING_ASTRA_EXACT_REVIEW','session_id':'01a1ec7e-b958-7c41-a61c-63f19eba1669','requested_model':'gpt-6-luna','job_ids':{'CANDIDATE':'R042-SE-F02-VISIBLE-BLADE-A01'},'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0},'bound_files':files,'external_test_source':{'path':test.relative_to(ROOT).as_posix(),'sha256':sha(test)},'standard_tests_passed':138,'direct_new_controls':7,'scope':'Complete exposedblade above retainedold3pxguardseam. Rawfullsource preserved; originalBODY restoration, bladefrontofBODY, alloutsideRGBAexact. Candidate art/axis/hiddenroot notaccepted by tests.','source_gates':'NativeA/zeroalpha/square, no significantoffslot outside explicitrootocclusion, AIbladeidentity/base/tip required beforeapply; lowAAfringes separatevisualcheck. Nominalbase8px/tip10px proxies only, not exactphysicalgeometry.','review_requirements':['Actuallyview fourpacketrefs','Clearance/removal/reinsert exactproof andguardunknownband','Literalprompt/functioncode and refs/input/packet hashes','Newblade_core and analyze_apply source gates/exactfreshlayerrecipe','Onejob activehold/writeonce/lastR039close anchor','138standardtests +7directcontrols','No images yet; exactLunahealthrole/backingUNKNOWN']}
    p=BASE/'contracts/preflight-candidate-v1.json';save(p,proof);print(json.dumps({'status':'EXACT_PREFLIGHT_READY','bound_files':len(files),'standard_suite':138,'direct_controls':7,'sha256':sha(p),'image_calls':0}))
if __name__=='__main__':main()
