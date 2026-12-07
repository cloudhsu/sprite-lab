"""Current zero-generation replay entry; historical frozen scripts remain untouched."""
from pathlib import Path
import argparse,hashlib,importlib.util,io,json
from PIL import Image
from evidence_paths import REPO,relocate

def replay(output):
    output=Path(output).resolve()
    allowed=REPO/'sprite-layer-lab/runtime'
    if not output.is_relative_to(allowed)or output.exists():raise ValueError('Use a new Lab runtime replay directory')
    source=REPO/'sprite-layer-lab/tools/export_locked_frame.py';spec=importlib.util.spec_from_file_location('current_formal_exporter',source);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    app=REPO/'sprite-layer-lab';root=REPO/'sprite-layer-lab/research/experiments'
    expected={root/f'R051/composites/INTEGRATED/{direction}/F{i:02}.json'for direction in ['N','NE','E','SE','S','SW','W','NW']for i in range(1,9)}
    actual=set((root/'R051/composites/INTEGRATED').glob('*/*.json'))
    if actual!=expected:raise ValueError('R051 must contain exactly eight directions times F01..F08')
    recipes=sorted(expected)+[root/'R053/composites/CANDIDATE.json']
    if not recipes[-1].is_file():raise ValueError('Missing R053 candidate')
    rows=[];output.mkdir(parents=True)
    for path in recipes:
        recipe=json.loads(path.read_text('utf-8-sig'));image,reads=module.compose_locked(recipe,app)
        expected=path.with_suffix('.png');buf=io.BytesIO();image.save(buf,format='PNG');encoded=buf.getvalue()
        with Image.open(expected)as original:rgba_equal=image.tobytes()==original.convert('RGBA').tobytes()
        digest=hashlib.sha256(encoded).hexdigest();expected_sha=hashlib.sha256(expected.read_bytes()).hexdigest()
        if not rgba_equal or digest!=expected_sha or reads['guide_raster_reads']!=0:raise ValueError('Replay mismatch: '+str(path))
        dest=output/path.relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);dest.with_suffix('.png').write_bytes(encoded)
        rows.append({'recipe':path.relative_to(REPO).as_posix(),'sha256':digest,'rgba_equal':True,'png_bytes_equal':True,'guide_raster_reads':0})
    return {'status':'PASS_ZERO_GENERATION_REPLAY','R051_integrated_frames':64,'R053_candidates':1,'rows':rows,'exporter_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'image_calls':0,'frozen_receipts_rewritten':0}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);parser.add_argument('--receipt',required=True,type=Path);args=parser.parse_args();result=replay(args.output)
    with args.receipt.open('x',encoding='utf-8')as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:v for k,v in result.items()if k!='rows'}))
