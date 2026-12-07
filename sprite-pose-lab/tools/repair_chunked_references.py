"""Append a viewer-only correction; retain earlier artifacts/receipts and all art bytes."""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import argparse,json
from PIL import Image
import motion_production as p
from assemble_chunked_strip import rendered_targets,source_base_for
from process_motion_job import save

def repair(base,direction):
    base=relocate(Path(base)).resolve();out=base/f'exports/move/{direction}';before=p.read(out/'receipt.json')
    dest=base/f'inspection/move/{direction}/A02';dest.mkdir(parents=True,exist_ok=False)
    catalog=p.read(p.APP/'viewer/catalog.json');clip=next(s for s in catalog['sequences']if s['id']==f'ATLAS-MOVE-P{base.name[1:]}')['directions'][direction]
    rows=[]
    for part in ['PART1','PART2']:
        folder=base/f'parts/{direction}/{part}';r=p.read(folder/'receipt.json');source=source_base_for(folder,base)
        job=source/'attempts'/r['source_job'];inputs=p.read(job/'inputs.json');targets=rendered_targets(inputs)
        scale=r['shared_matrix']['scale'];top=-r['shared_matrix']['translation'][1]
        for i,row in enumerate(r['records']):
            frame=row['frame'];guide=dest/(frame+'-guide.png');native=dest/(frame+'-native-guide.png');targets[i].save(guide)
            with Image.open(folder/'native-cells'/(frame+'.png'))as image:size=image.size
            targets[i].transform(size,Image.Transform.AFFINE,(scale,0,0,0,scale,-top),Image.Resampling.BICUBIC).save(native)
            item=next(x for x in clip['frames']if x['id']==frame)
            rows.append({'frame':frame,'source_job':r['source_job'],'submitted_ref':inputs['references'][1],
                         'logical_column':i,'crop':[i*418,70,(i+1)*418,488],
                         'old_guide_path':item['guide'],'old_native_guide_path':item['native_guide'],
                         'corrected_guide':str(guide),'guide_sha256':p.sha(guide),'native_guide_sha256':p.sha(native),
                         'art_sha256':p.sha(out/'frames'/(frame+'.png'))})
            item['guide']='../'+lab_relative(guide, p.APP).as_posix();item['native_guide']='../'+lab_relative(native, p.APP).as_posix()
    if p.sha(out/'animation.png')!=before['animation_sha256']:raise ValueError('Animation changed')
    for row in rows:
        original=next(x for part in ['PART1','PART2']for x in p.read(base/f'parts/{direction}/{part}/receipt.json')['records']if x['frame']==row['frame'])
        if row['art_sha256']!=original['derived_sha256']:raise ValueError('Art changed')
    receipt={'status':'VIEWER_REFERENCE_CORRECTED_NO_ART_CHANGE','reason':'Original Astra found borrowed first-half context displayed using new second-half anchor.',
      'rows':rows,'prior_export_receipt_sha256':p.sha(out/'receipt.json'),'animation_sha256_unchanged':before['animation_sha256'],
      'image_calls':0,'art_changes':0,'script_sha256':p.sha(__file__),'assembler_sha256':p.sha(relocate(Path(__file__)).with_name('assemble_chunked_strip.py')),
      'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    save(dest/'receipt.json',receipt);clip['reference_correction']='../'+lab_relative(dest/'receipt.json', p.APP).as_posix()
    save(p.APP/'viewer/catalog.json',catalog,True)
    print(json.dumps({'round':base.name,'corrected_guides':8,'image_calls':0,'art_changes':0,'animation_sha256':before['animation_sha256']}))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--base',required=True);a.add_argument('--direction',required=True);v=a.parse_args();repair(v.base,v.direction)
