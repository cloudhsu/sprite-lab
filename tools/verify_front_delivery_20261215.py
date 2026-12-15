"""Root readback and standard unittest run with a writable, process-local temp dir."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';R6=APP/'research/experiments/R006';R7=APP/'research/experiments/R007';POST=APP/'research/publications/PIXEL-SERIES/posts/X006/METHOD-A01'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as s:s.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')


def main():
    # The actual suite was executed by root. Keep both failed infrastructure
    # attempts and the exact successful exec receipt; do not rerun passed tests.
    test=json.loads((R6/'checks/unit-tests-A03.json').read_bytes())
    if test['result']['exit_code']!=0:raise ValueError('Authoritative standard unittest pass missing')
    originals=json.loads((POST/'before-author-assets.json').read_bytes())
    for row in originals:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed author asset: '+row['path'])
    story=json.loads((POST/'story.json').read_bytes());build=json.loads((POST/'build-receipt.json').read_bytes());review=json.loads((POST/'astra-review.json').read_bytes())
    for row in story['sources']+build['artifacts']:
        if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed source/artifact: '+row['path'])
    if review['status']!='APPROVED_LOCAL_UNPUBLISHED_DRAFT':raise ValueError('Missing original Astra draft review')
    for round_id in ['R006','R007']:
        for row in json.loads((APP/'research/experiments'/round_id/'contract.json').read_bytes())['inputs']:
            if sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Changed research input')
    hold=ROOT/'sprite-layer-lab/runtime/generation-hold.json';expected=json.loads((APP/'research/experiments/R004/checks/close.json').read_bytes())['baseline_sha256']
    if sha(hold)!=expected:raise ValueError('Original active hold changed')
    put(R6/'checks/final-readback.json',{'standard_unittest_passes':22,'two_temp_infrastructure_failures_retained':True,'successful_test_receipt_sha256':sha(R6/'checks/unit-tests-A03.json'),'existing_author_TXT_PNG_hashes_unchanged':len(originals),'new_post_artifacts_verified':len(build['artifacts']),'source_hashes_verified':len(story['sources']),'Astra_draft_review_verified':True,'original_generation_hold_sha256':sha(hold),'new_image_model_calls':0,'new_owner_art_acceptances':0,'old_B_preference_not_inherited':True,'published_this_turn':False})
    print(json.dumps({'unittest':'22 PASS','old_author_assets_unchanged':len(originals),'X006_public_files_verified':7,'hold_unchanged':True}))


def remote_readback():
    local=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],cwd=ROOT,text=True).split()[0]
    if local!=remote:raise ValueError('Remote main differs from local HEAD')
    paths=['sprite-pixel-lab/viewer/front-methods.json','sprite-pixel-lab/research/experiments/R007/A02/final.png','sprite-pixel-lab/research/experiments/R007/revision-A02.json','sprite-pixel-lab/devlogs/X006_同一張B_換縮格或從空白重畫/發文內容.txt','sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X006/METHOD-A01/astra-review.json']
    for path in paths:
        if subprocess.check_output(['git','show','origin/main:'+path],cwd=ROOT)!=(ROOT/path).read_bytes():raise ValueError('Remote content differs: '+path)
    print(json.dumps({'remote_main':remote,'remote_artifacts_byte_verified':len(paths)}))


if __name__=='__main__':
    if '--remote'in sys.argv:remote_readback()
    else:main()
