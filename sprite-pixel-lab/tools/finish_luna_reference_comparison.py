"""R013: three new Luna raws plus the predeclared R012 A01 control, fixed BOX."""
from pathlib import Path
import hashlib,json,subprocess,sys,time
import numpy as np
from PIL import Image
import finish_b_repeat as box
from reference_pixels import previews

ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';BASE=APP/'research/experiments/R013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as f:f.write(json.dumps(v,ensure_ascii=False,indent=2)+'\n')

def main():
    contract=json.loads((BASE/'contract.json').read_bytes())
    ids=['PIXEL-R012-ORIGINAL-A01',*contract['jobs']];samples=[]
    for job in ids:
        round_id='R012'if job.startswith('PIXEL-R012')else'R013';attempt=APP/'research/experiments'/round_id/'attempts'/job
        receipt=json.loads((attempt/'gui-result.json').read_bytes());raw=attempt/'raw.png'
        if sha(raw)!=receipt['raw_sha256']or not receipt['byte_identical_copy']:raise ValueError('Raw source mismatch')
        arm=json.loads((attempt/'inputs.json').read_bytes())['arm'];sample=job.split('-',2)[2]
        samples.append({'sample_id':sample,'job_id':job,'round':round_id,'arm':arm,'raw_path':raw.relative_to(ROOT).as_posix(),'raw_sha256':sha(raw),'call_receipt':(attempt/'gui-result.json').relative_to(ROOT).as_posix(),'image_tool_elapsed_ms':receipt['image_tool_elapsed_ms'],'reused_control':round_id=='R012'})
    baseline_raw=APP/'research/experiments/R004/attempts/PIXEL-R004-PIXEL-B01/raw.png';baseline_box=APP/'research/experiments/R006/BOX/final.png'
    original=Image.open(baseline_raw).convert('RGBA');baseline=Image.open(baseline_box).convert('RGBA');replay,_=box.convert(original)
    if replay.tobytes()!=baseline.tobytes():raise ValueError('Accepted BOX replay mismatch')
    put(BASE/'checks/BOX-baseline.json',{'source_sha256':sha(baseline_raw),'accepted_BOX_sha256':sha(baseline_box),'pixels_equal':True,'BOX_function_sha256':sha(Path(box.__file__))})
    for sample in samples:
        raw=Image.open(ROOT/sample['raw_path']).convert('RGBA');out=BASE/'processed'/sample['sample_id'];out.mkdir(parents=True,exist_ok=False)
        started=time.perf_counter();im,transform=box.convert(raw);im.save(out/'final.png');previews(im,out,'final')
        a=np.array(im);bbox=im.getbbox();colors=len({tuple(v)for v in a.reshape(-1,4)if v[3]});flags=[]
        if list(np.unique(a[:,:,3]))!=[0,255]:flags.append('alpha_not_binary')
        if colors>32:flags.append('palette_exceeded')
        if not bbox or not(0<bbox[0]<bbox[2]<128 and 0<bbox[1]<bbox[3]<128):flags.append('unsafe_border')
        if np.any(a[a[:,:,3]==0]!=0):flags.append('transparent_RGB')
        sample.update({'BOX_path':(out/'final.png').relative_to(ROOT).as_posix(),'BOX_sha256':sha(out/'final.png'),'transform':transform,'visible_colors':colors,'mechanical_flags':flags,'processing_seconds':time.perf_counter()-started,'manual_pixel_edits':0,'raw_pixel_equal_accepted_B':raw.size==original.size and raw.tobytes()==original.tobytes(),'BOX_pixel_equal_accepted_B':im.tobytes()==baseline.tobytes(),'owner_review':{'status':'NOT_REVIEWED','label':'本輪新原圖／BOX作者尚未驗收'}})
        put(out/'receipt.json',sample)
    checker=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py');calls=[]
    for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
        command=[sys.executable,str(checker),mode,*[str(ROOT/s['BOX_path'])for s in samples]]
        r=subprocess.run(command,capture_output=True,text=True,encoding='utf-8');calls.append({'mode':mode,'command':command,'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    put(BASE/'checks/shared-qc.json',{'checker_sha256':sha(checker),'calls':calls,'file_mode_inspections':16,'limits':'Mechanical observations only, not owner art acceptance.'})
    statistics={'R013_new_image_calls':3,'reused_R012_raw_controls':1,'comparison_raw_samples':4,'derived_BOX_outputs':4,'new_image_retries':0,'mechanical_BOX_files_checked':4,'mechanical_BOX_files_passed':sum(not s['mechanical_flags']for s in samples),'shared_checker_invocations':4,'shared_checker_flags':sum(c['exit_code']==1 for c in calls),'shared_checker_errors':sum(c['exit_code']>1 for c in calls),'owner_reviewed_new_assets':0,'new_owner_acceptances':0,'new_owner_rejections':0,'combined_image_tool_elapsed_ms':sum(s['image_tool_elapsed_ms']for s in samples),'R013_new_image_tool_elapsed_ms':sum(s['image_tool_elapsed_ms']for s in samples if not s['reused_control'])}
    put(BASE/'statistics.json',statistics)
    put(BASE/'analysis-index.json',{'question':'Only replace reference image content, fixed original B prompt and BOX function','combined_design':'R012 A01 frozen reused control + R013 three newly generated samples; two samples per source, across explicit batch boundary','samples':samples,'statistics':statistics,'limits':['n=2 per source','source style, standing pose and shapes are bundled','seed and backing model UNKNOWN','exact static copies do not prove pose generalization','all eight raw/BOX views remain NOT_REVIEWED']})
    print(json.dumps(statistics))

if __name__=='__main__':main()
