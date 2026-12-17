"""Report R004 observed pixels/timings without grading facial aesthetics."""
from pathlib import Path
import json
import hashlib
from PIL import Image
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'sprite-comfyui-lab/research/experiments/R004'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,obj):
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def rgb(p):
    with Image.open(p) as im:return np.array(im.convert('RGB'))
def main():
    original=rgb(BASE/'inputs/full.png');mask=np.array(Image.open(BASE/'inputs/mask-full.png'))>0
    head=original[8:136,184:312];mask_head=mask[8:136,184:312]
    groups=[];panels=[Image.fromarray(head).resize((512,512),Image.Resampling.NEAREST)]
    for group in 'AB':
        job=BASE/'attempts'/('COMFY-R004-FACE-'+group+'03');result=read(job/'gui-result.json')
        mapped=rgb(BASE/'mapped'/group/'candidate.png');final_path=BASE/'comfy-v3'/('COMPOSITE-'+group)/'result.png';final=rgb(final_path)
        local_original=original if group=='A' else head;local_mask=mask if group=='A' else mask_head
        raw_change=np.any(mapped!=local_original,axis=2);delta=np.any(final!=original,axis=2)
        expected=original.copy();source=mapped if group=='A' else np.pad(mapped,((8,376),(184,200),(0,0)))
        expected[mask]=source[mask]
        row={'group':group,'job_id':job.name,'image_calls':1,'raw_sha256':sha(job/'raw.png'),
            'native_dimensions':result['dimensions'],'image_tool_elapsed_ms':result['image_tool_elapsed_ms'],
            'mapped_sha256':sha(BASE/'mapped'/group/'candidate.png'),'final_sha256':sha(final_path),
            'final_composite_exact_recipe':bool(np.array_equal(final,expected)),
            'final_outside_mask_changed_pixels':int(delta[~mask].sum()),'outside_mask_pixel_denominator':int((~mask).sum()),
            'inside_mask_changed_pixels':int(delta[mask].sum()),'inside_mask_pixel_denominator':int(mask.sum()),
            'mapped_model_outside_mask_changed_pixels':int(raw_change[~local_mask].sum()),
            'mapped_model_observed_outside_mask_denominator':int((~local_mask).sum()),
            'raw_observed_domain':'whole512 canvas after fixed mapping' if group=='A' else 'head128 crop only after fixed mapping; original crop exterior UNKNOWN',
            'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
        groups.append(row)
        crop=Image.fromarray(final[8:136,184:312]);panels.append(crop.resize((512,512),Image.Resampling.NEAREST))
        crop.save(BASE/'diagnostics'/('final-head-'+group+'.png'))
        Image.fromarray(mapped[8:136,184:312] if group=='A' else mapped).save(BASE/'diagnostics'/('mapped-head-'+group+'.png'))
    strip=Image.new('RGB',(1536,512));[strip.paste(im,(i*512,0)) for i,im in enumerate(panels)]
    strip.save(BASE/'diagnostics/head-comparison-original-A-B.png')
    cal=read(BASE/'checks/calibration-v3.json')
    summaries=[read(BASE/series/name/'result.json') for series in ['comfy','comfy-v3'] for name in read(BASE/series/'planned-ids.json') if (BASE/series/name/'result.json').exists()]
    summary={'round':'R004','calibration':cal['status'],'imagegen_builtin_tool_invocations':3,'returned_native_images':len(groups),
        'input_failed_tool_invocations':1,'old_B01_invocations':0,'A02_pre_image_reader_failures':1,'old_B02_invocations':0,'A05_fresh_invocations':2,
        'imagegen_API_calls':0,'local_model_calls':0,'Comfy_graph_submissions':len(summaries),
        'calibration_graphs':8,'initial_calibration_exact_passes':2,'initial_calibration_exact_failures':2,'new_calibration_exact_passes':4,
        'calibration_recovery':'L8 decode white0.996108949→same support RGBwhite1.0; preserved original FAIL',
        'final_compositions':2,'automatic_retries':0,'explicit_reviewed_recovery_work_orders':2,'groups':groups,
        'program_result':'PASS' if all(g['final_composite_exact_recipe'] and g['final_outside_mask_changed_pixels']==0 for g in groups) else 'FAIL',
        'quality_successes':'NOT_ASSESSED_BY_PROGRAM','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},
        'owner_reviewed_new_candidates':0,'owner_accepted_new_candidates':0,'owner_rejected_new_candidates':0,
        'acceptance_denominator':'0 reviewed / 2 new candidates; no acceptance rate yet',
        'limits':['n=1 each; fixed A then B','Context and face sampling density coupled','Mapped RGB difference is not semantic defect measurement',
            'Outside-mask exact protection comes from compositing, not imagegen','R003 source remains owner REJECTED; other body defects retained']}
    put(BASE/'summary.json',summary)
    print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
