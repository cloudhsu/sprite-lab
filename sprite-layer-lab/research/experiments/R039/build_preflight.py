"""Run standard tests and bind exact one-call packet, operator and guards."""
from pathlib import Path
import hashlib,json,subprocess,sys
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    command=[sys.executable,'-m','unittest','discover','-s','tests','-v'];run=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    for name,value in [('stdout',run.stdout),('stderr',run.stderr)]:
        with (BASE/'checks'/('preflight-unit-v2.'+name+'.log')).open('x',encoding='utf-8') as stream:stream.write(value)
    save(BASE/'checks/preflight-unit-v2-result.json',{'command':command,'exit_code':run.returncode})
    assert run.returncode==0 and 'Ran 123 tests' in run.stderr,run.stderr[-1200:]
    files=[]
    for p in sorted(BASE.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and 'history' not in p.relative_to(BASE).parts and not p.name.startswith('preflight-candidate'):
            files.append({'path':p.relative_to(APP).as_posix(),'sha256':sha(p)})
    test=ROOT/'tests/test_r039_material_protection.py'
    proof={'id':'R039-PREFLIGHT-CANDIDATE-v2','status':'AWAITING_EXISTING_ASTRA_EXACT_REVIEW','session_id':'01a1ec7e-b958-7c41-a61c-63f19eba1669','requested_model':'gpt-6-luna',
        'job_ids':{'CANDIDATE':'R039-SE-F02-BLADE-MATERIAL-A01'},'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0},
        'bound_files':files,'external_test_source':{'path':test.relative_to(ROOT).as_posix(),'sha256':sha(test)},'standard_tests_passed':123,
        'scope':'Only fixed1988pixel visibleblade interiorRGB; sourcealpha/fullgeometry protected; no fullraw preservation or formalasset claim',
        'baseline_replay':'0changedpixels; otherfive layeralpha0inmask','source_alpha_range':[241,254],'candidate_alpha_min':180,
        'review_requirements':['Actual4referenceimages and literalprompt','Native mask/crop observations and actualproof','Exactfunctioncode and allhashes','Onejobwriteonceguard/holdinstall/close','PureRGBoperator/recomposition and allstops','ExistingLunaidentity/backingUNKNOWN']}
    path=BASE/'contracts/preflight-candidate-v2.json';save(path,proof)
    print(json.dumps({'status':'PREFLIGHT_CANDIDATE_READY','bound_files':len(files),'standard_tests':123,'sha256':sha(path),'image_calls':0}))


if __name__=='__main__':main()
