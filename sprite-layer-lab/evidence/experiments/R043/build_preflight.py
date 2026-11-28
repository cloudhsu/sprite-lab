"""Bind one replacement-reference trial, including input-guide math and guards."""
from pathlib import Path
import hashlib,json,subprocess,sys
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    cmd=[sys.executable,'-m','unittest','discover','-s','tests','-v'];r=subprocess.run(cmd,cwd=ROOT,capture_output=True)
    for label,value in [('stdout',r.stdout),('stderr',r.stderr)]:
        with (BASE/'checks'/('preflight-unit-v1.'+label+'.log')).open('xb') as f:f.write(value)
    save(BASE/'checks/preflight-unit-v1-result.json',{'command':cmd,'exit_code':r.returncode,'standard_suite':142,'new_guide_controls':3,'inherited_blade_controls':8});assert r.returncode==0 and b'Ran 142 tests' in r.stderr
    files=[{'path':p.relative_to(APP).as_posix(),'sha256':sha(p)} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'history' not in p.relative_to(BASE).parts and not p.name.startswith('preflight-candidate')]
    external=json.loads((BASE/'checks/guide-external-code.json').read_text('utf-8'));files.append({'path':external['source'],'sha256':external['sha256']})
    test=ROOT/'tests/test_r043_guide_alignment.py';proof={'id':'R043-PREFLIGHT-CANDIDATE-v1','status':'AWAITING_EXISTING_ASTRA_EXACT_REVIEW','session_id':'01a1ec7e-b958-7c41-a61c-63f19eba1669','requested_model':'gpt-6-luna','job_ids':{'CANDIDATE':'R043-SE-F02-VISIBLE-BLADE-A01'},'budget':{'total_image_calls':1,'per_job':1,'automatic_retry':0},'bound_files':files,'external_test_source':{'path':test.relative_to(ROOT).as_posix(),'sha256':sha(test)},'standard_tests_passed':142,'direct_controls':{'guide_alignment':3,'unchanged_blade':8},'scope':'Onlyref4inputbundle anditsparagraph changed; sameR042first3/masks/thresholds/native+canonicalgate. Guidecalibratedinputonly, neverartsource. Onehistoricalcontrol, onefreshsource.', 'review_requirements':['Actuallyviewfourrefs, fullbasequad andguardoverlay','Guideoriginalprojection/matrix/det/proxysemantics','Onlyref4promptparagraphdiff andfirst3byteequality','Masks/rootband/sourcecriteria unchanged','142suite,3newguide+8sameblade controls','Literalwrapper/writeonce/currenthold/closeR042anchor','Guidehashesexcludedfromfinalrasterexports','No production or owneracceptance yet']}
    p=BASE/'contracts/preflight-candidate-v1.json';save(p,proof);print(json.dumps({'status':'R043_PREFLIGHT_READY','bound_files':len(files),'standard_suite':142,'sha256':sha(p),'new_image_calls':0}))
if __name__=='__main__':main()
