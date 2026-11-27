"""Retain every denied v1 bound byte and the external test before correction."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    proof=BASE/'contracts/preflight-candidate-v1.json';value=read(proof);hist=BASE/'history/preflight-v1';hist.mkdir(parents=True)
    rows=[]
    for item in value['bound_files']:
        p=APP/item['path'];assert sha(p)==item['sha256'];dst=hist/p.relative_to(BASE);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
        rows.append({'original_path':item['path'],'sha256':item['sha256'],'preserved_path':dst.relative_to(APP).as_posix()})
    test=value['external_test_source'];src=ROOT/test['path'];assert sha(src)==test['sha256'];dst=hist/'external'/test['path'];dst.parent.mkdir(parents=True);shutil.copyfile(src,dst)
    with (hist/'source-crosswalk.json').open('x',encoding='utf-8') as stream:json.dump({'status':'DENIED_V1_ALL_BOUND_BYTES_RETAINED','preflight_path':proof.relative_to(APP).as_posix(),'preflight_sha256':sha(proof),
        'files':rows,'external_test':{'original_path':test['path'],'sha256':test['sha256'],'preserved_path':dst.relative_to(APP).as_posix()}},stream,ensure_ascii=False,indent=2);stream.write('\n')
    with (BASE/'reviews/astra-preflight-v1.json').open('x',encoding='utf-8') as stream:json.dump({'source':'Actual existing /root/astra_art_review response;root transcription','status':'NOT_APPROVED_CORRECTIONS_REQUIRED',
        'candidate_sha256':sha(proof),'bound_files_verified':48,'references_actually_viewed':4,'issues':[
        'Copied parent final_sha256 and raster_reads_in_local_export would falselydescribe candidate; record realcandidatehash/currentlog, parentfields historical',
        'GlobalminAlpha!=0 earlyreturn conflates min1 with opacity and skipsrawoutsidecomparison; explicitglobalalpha policy needed beforecall'],
        'prompt_refs_mask_budget_change_required':False,'actual_image_calls':0},stream,ensure_ascii=False,indent=2);stream.write('\n')
    print('R039_DENIED_V1_48_BOUND_FILES_AND_EXTERNAL_TEST_RETAINED')


if __name__=='__main__':main()
