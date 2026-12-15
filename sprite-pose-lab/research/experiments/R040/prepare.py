"""Prepare two fixed cases, model-only comparison, twelve calls; no API access."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

from PIL import Image

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
ORIGIN=Path('D:/Cloud/sprite-lab')
CLI=Path('C:/Users/cloud_hsu/.codex/skills/.system/imagegen/scripts/image_gen.py')
PYTHON=ORIGIN/'sprite-pose-lab/runtime/MODEL-API-PREFLIGHT-20261209/venv/Scripts/python.exe'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    if (HERE/'packet.json').exists():raise FileExistsError('Frozen packet exists')
    (HERE/'inputs').mkdir()
    originals={
        'identity':ORIGIN/'sprite-pose-lab/research/experiments/R001/inputs/identity.png',
        'SE-F05':ORIGIN/'sprite-pose-lab/research/experiments/R001/guides/B-skeleton-volume.png',
        'W-F01-atlas':ORIGIN/'sprite-pose-lab/research/experiments/R006/guides/W-action-atlas.png'}
    shutil.copyfile(originals['identity'],HERE/'inputs/identity.png')
    with Image.open(originals['SE-F05']) as im:
        if im.size!=(1254,1254):raise ValueError('Unexpected SE guide dimensions')
        im.convert('RGBA').resize((1024,1024),Image.Resampling.LANCZOS).save(HERE/'inputs/SE-F05-guide1024.png')
    with Image.open(originals['W-F01-atlas']) as im:
        if im.size!=(1254,1254):raise ValueError('Unexpected W atlas dimensions')
        im.crop((0,0,418,418)).convert('RGBA').resize((1024,1024),Image.Resampling.LANCZOS).save(HERE/'inputs/W-F01-guide1024.png')
    save(HERE/'inputs/provenance.json',{
        'original_sources':[{'role':k,'path':str(p),'sha256':sha(p)} for k,p in originals.items()],
        'guide_transforms':{'SE-F05':'entire 1254 canvas -> 1024 uniform LANCZOS',
                            'W-F01':'predeclared first 418 square cell -> 1024 uniform LANCZOS'},
        'limits':'These two input guides differ by case, never by model. No generated output is transformed. Historical results use a different protocol and cannot prove a model-only effect.'})
    common='''Use case: stylized-concept.
Asset type: one full-body 2D game sprite on a transparent canvas.
Reference 1 supplies character identity, navy clothing, gray shoulder armor, silver-white short layered hair, materials and clean 2D line/cel-shading style ONLY. Its standing pose is not the target.
Reference 2 supplies the target pose, camera, proportions and fixed normalized canvas placement. Technical colors, lines, labels and grids must never appear in output. The skeleton may show hidden joints; do not expose a limb simply to match a visible guide line.
The adult character holds exactly one sword in the anatomical RIGHT hand; the anatomical LEFT hand is empty. Preserve continuous shoulder-elbow-wrist connections, natural left thumb opposition and distinct left/right boots. Preserve complete character and sword within view. Respect perspective foreshortening and natural body occlusion rather than shortening the weapon or moving it to the near hand.
Output exactly ONE square 1024x1024 transparent PNG. Match reference 2's normalized full-canvas composition; do not recenter, enlarge, mirror or independently rescale the character. Finished 2D dark line art and restrained two-step cel shading, no 3D block surfaces. No text, labels, colored bones, grid, ground line, cast shadow, motion effects, reference panels, extra limbs or duplicate weapon.
'''
    cases={
        'SE-F05':'''SE front three-quarter view, facing screen-right and viewer, camera pitched down 30 degrees. F05 of an overhead sword practice movement: LEFT leg leads a planted forward lunge, RIGHT leg supports behind. Torso follows the action. The anatomical RIGHT shoulder-elbow-grip chain is BENT as drawn, not a straight arm. Follow its elbow location and grip proxy. The free LEFT arm follows the blue chain with a relaxed empty left hand. Grip marks are grasp centers, not wrist bones. Do not twist the empty wrist to reveal a hidden palm.''',
        'W-F01':'''W strict left-facing side view, camera pitched down 30 degrees. F01 relaxed ready stance: sword hangs near vertical downward beside the body. Anatomical RIGHT is the FAR weapon arm, naturally partly hidden by torso and clothing. Anatomical LEFT is the NEAR empty arm. Do not attach the sword to the visible near left hand. Keep the sword portions visible in the target and retain naturally hidden portions behind the body; do not swing the arm outward to reveal it.'''}
    jobs=[]
    for case,detail in cases.items():
        (HERE/f'inputs/{case}-prompt.txt').write_text(common+detail+'\n',encoding='utf-8')
    for rep in range(1,4):
        for case in ('SE-F05','W-F01'):
            models=('sunburst','flare') if (rep+(case=='W-F01'))%2 else ('flare','sunburst')
            for model in models:
                job_id=f'POSE-R040-{case}-{model.upper()}-A{rep:02}'
                folder=HERE/'attempts'/job_id
                folder.mkdir(parents=True)
                model_id='gpt-image-2.6-'+model
                command=[str(PYTHON),'-B','-X','utf8',str(CLI),'edit','--model',model_id,
                    '--image',str(HERE/'inputs/identity.png'),'--image',str(HERE/f'inputs/{case}-guide1024.png'),
                    '--prompt-file',str(HERE/f'inputs/{case}-prompt.txt'),'--no-augment',
                    '--size','1024x1024','--quality','medium','--background','transparent',
                    '--output-format','png','--n','1','--out',str(folder/'raw.png')]
                dry=subprocess.run(command+['--dry-run'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
                (folder/'dry-run.stdout.txt').write_text(dry.stdout,encoding='utf-8')
                (folder/'dry-run.stderr.txt').write_text(dry.stderr,encoding='utf-8')
                if dry.returncode:raise ValueError('CLI dry-run failed')
                job={'job_id':job_id,'case':case,'replicate':rep,'model':model_id,'folder':str(folder),'command':command}
                save(folder/'inputs.json',job);jobs.append(job)
    hold=ORIGIN/'sprite-layer-lab/runtime/generation-hold.json'
    bound=[HERE/'run_batch.py',HERE/'prepare.py',CLI,PYTHON]+sorted((HERE/'inputs').glob('*'))
    bound += [Path(j['folder'])/'inputs.json' for j in jobs]
    packet={'experiment_id':'POSE-R040','comparison_id':'CMP002','status':'FROZEN_TRIAL',
        'hypothesis':'With identical guide/prompt/format/quality per case, requested model affects visible handedness, elbow following and occlusion.',
        'single_changed_factor':'requested image model (Sunburst vs Flare)',
        'cases':['SE-F05 bent weapon arm','W-F01 far weapon arm behind body'],
        'replicates_per_case_per_model':3,'invocation_budget':12,'jobs':jobs,
        'stop':'Complete fixed twelve calls unless transport/auth/access/moderation/timeout/input hash failure; then stop remaining jobs. No quality-based early stopping, retries, alternate parameters or post-selection replacement.',
        'fixed':['two ordered refs per case','exact prompt bytes','1024 square','medium rendering quality','transparent PNG','no output transform'],
        'evaluation':{'mechanical':['PNG decode','requested size','actual alpha','edge/crop flags'],
            'AI_visible':['visible right/left hand attachment','right elbow bends and follows guide','occlusion in W','shoulder/elbow/wrist continuity','sword grip and axis','visual identity'],
            'unobservable':'Occluded fingers/grip remain UNKNOWN; 3D correct alone does not certify art.',
            'owner':'NOT_REVIEWED / 作者尚未驗收',
            'interpretation':'Exploratory n=3 per cell, no general success-rate or eight-direction production claim. First-pass draft comparison only; no repair-effect claim.'},
        'parent_hold_path':str(hold),'parent_hold_sha256':sha(hold),
        'credential_file':'D:/Cloud/api_key.txt','python':str(PYTHON),'cli':str(CLI),
        'sdk_retries':'SDK default; HTTP attempts not exposed by original CLI',
        'unknown_metadata':['provider-returned model/snapshot','token usage','actual billed cost','HTTP request ID'],
        'bound_inputs':[{'path':str(p),'sha256':sha(p)} for p in bound]}
    save(HERE/'packet.json',packet)
    print(json.dumps({'jobs':len(jobs),'packet_sha256':sha(HERE/'packet.json'),'paid_calls':0}))


if __name__=='__main__':main()
