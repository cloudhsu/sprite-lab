"""Extract a bounded half-strip using the existing fixed-column math.

This stage never publishes a half-cycle as a complete movement clip.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
from concurrent.futures import ThreadPoolExecutor
import argparse,importlib.util,json,math,subprocess,sys
import numpy as np
from PIL import Image
import motion_production as p

CHECKER=relocate(Path('D:/Cloud/cloudbox-skills/.agents/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py'))

def validate_pair(first,second):
    good='PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING'
    if first['status']!=good or second['status']!=good:raise ValueError('Unusable part')
    if first['dimensions']!=second['dimensions']or first['shared_matrix']!=second['shared_matrix']:raise ValueError('Parts do not share exact dimensions/matrix')
    if first['global_source_indices']!=list(range(4))or second['global_source_indices']!=list(range(4,8)):raise ValueError('Global phase order differs')

def extract(base,job_id):
    base=relocate(Path(base)).resolve();job=base/'attempts'/job_id;inputs=p.read(job/'inputs.json');meta=p.read(job/'gui-result.json')
    if inputs['layout']!='CHUNKED_EQUAL_COLUMNS':raise ValueError('Not a chunk contract')
    expected={'PART1':list(range(4)),'PART2':list(range(4,8))}
    if inputs['part']not in expected or inputs['source_frame_indices']!=expected[inputs['part']]or inputs['grid']!=[4,1]or inputs['direction']not in ['N','NE','E','SE','S','SW','W','NW']:raise ValueError('Invalid chunk identity or phases')
    if p.sha(job/'raw.png')!=meta['raw_sha256']:raise ValueError('Raw changed')
    contract=p.read(base/'contract.json');gate=contract['return_gate'];count=inputs['grid'][0]
    core=base/'inputs/padded-core.py';spec=importlib.util.spec_from_file_location('bound_column_math',core);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    with Image.open(job/'raw.png')as raw:
        dimensions=list(raw.size)
        if raw.mode!='RGBA'or abs(raw.width/raw.height-gate['aspect'])>gate['absolute_tolerance']or raw.width//count<gate['minimum_column_width']:raise ValueError('Return mode/aspect/resolution gate failed')
        bounds,columns=m.split_columns(raw,count)
    out=base/f'parts/{inputs["direction"]}/{inputs["part"]}';native=out/'native-cells';native.mkdir(parents=True,exist_ok=False);derived=out/'derived-cells';derived.mkdir()
    width=math.ceil(dimensions[0]/count);records=[];frames=[]
    for i,(column,global_index)in enumerate(zip(columns,inputs['source_frame_indices'])):
        name=f'F{global_index+1:02}';column.save(native/(name+'.png'))
        mapped,loss=m.map_column(column,width,inputs['padding']['top']);mapped.save(derived/(name+'.png'));frames.append(mapped)
        a=np.array(column)[:,:,3];edge=np.concatenate([a[:,:2].ravel(),a[:,-2:].ravel()])
        records.append({'frame':name,'native_window':[bounds[i],0,bounds[i+1],dimensions[1]],
            'native_sha256':p.sha(native/(name+'.png')),'derived_sha256':p.sha(derived/(name+'.png')),
            'solid_edge_pixels':int((edge>=128).sum()),**loss})
    checks=out/'checks';checks.mkdir()
    for label,color in [('light','#f5f1e7'),('dark','#24343e'),('teal','#007e82')]:
        board=Image.new('RGBA',(418*count,418),color)
        for i,frame in enumerate(frames):board.alpha_composite(frame,(i*418,0))
        board.convert('RGB').save(checks/(label+'.png'))
    status='FAIL_SOLID_MAPPING_LOSS'if any(r['outside_alpha_ge128']for r in records)else'FAIL_SOLID_COLUMN_EDGE'if any(r['solid_edge_pixels']for r in records)else'PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING'
    modes=['edge-clip','stray-fragment','matte-residue','edge-fringe']
    def inspect(args):
        row,mode=args;r=subprocess.run([sys.executable,'-X','utf8',str(CHECKER),mode,str(derived/(row['frame']+'.png'))],capture_output=True,text=True,encoding='utf-8')
        (checks/(row['frame']+'-'+mode+'.stdout.log')).write_text(r.stdout,encoding='utf-8');(checks/(row['frame']+'-'+mode+'.stderr.log')).write_text(r.stderr,encoding='utf-8')
        return {'frame':row['frame'],'mode':mode,'exit_code':r.returncode}
    with ThreadPoolExecutor(max_workers=4)as pool:qc=list(pool.map(inspect,[(r,mode)for r in records for mode in modes]))
    report={'status':status,'part':inputs['part'],'source_job':job_id,'raw_sha256':meta['raw_sha256'],'dimensions':dimensions,
       'global_source_indices':inputs['source_frame_indices'],'all_raw_rgba_reconstructed':True,
       'shared_matrix':{'scale':418/width,'translation':[0,-inputs['padding']['top']]},'records':records,
       'checker_sha256':p.sha(CHECKER),'checker_invocations':len(qc),'qc_rows':qc,
       'full_cycle_exported':False,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    p.put(out/'receipt.json',report)
    with (base/'WORKFLOW.md').open('a',encoding='utf-8')as f:f.write(f'\nS04-{inputs["part"]}：一張raw {meta["raw_sha256"]}，{dimensions}；固定4全高欄可RGBA還原，狀態{status}。零生成的原生欄／418衍生／三底／逐模式QC保留；不是完整8格循環。\n')
    print(json.dumps({'status':status,'part':inputs['part'],'dimensions':dimensions,'solid_lost':sum(r['outside_alpha_ge128']for r in records),'solid_edges':sum(r['solid_edge_pixels']for r in records),'qc_flags':sum(r['exit_code']!=0 for r in qc)}))
    return report

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--base',required=True);a.add_argument('--job',required=True);v=a.parse_args();r=extract(v.base,v.job);sys.exit(0 if r['status']=='PART_MECHANICALLY_EXTRACTED_AI_REVIEW_PENDING'else 2)
