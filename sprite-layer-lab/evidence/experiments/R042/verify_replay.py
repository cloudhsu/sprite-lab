"""Replay cleanplate and source gates; never create a rejected composite."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json,sys
import numpy as np
from PIL import Image
from blade_core import canonical_source,split_slot,native_support_report,candidate_support_report
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path);args=parser.parse_args()
    if args.receipt and args.receipt.resolve().is_relative_to(BASE) and (BASE/'checkpoints/C001').exists():raise ValueError('Frozenround; appendnewreceipt outsideonly')
    target=APP/'runtime'/('REPLAY-R042-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));target.mkdir()
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    old=read(BASE/'inputs/F02-three-layer-recipe.snapshot.json');old['layers']=[v for v in old['layers'] if v['id']=='BODY'];body,_=compose_locked(old,APP);body.save(target/'body.png');expected=BASE/'layers/F02-original-BODY-cleanplate1254.png';assert sha(target/'body.png')==sha(expected)
    control=np.array(Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA'));m=np.asarray(Image.open(BASE/'inputs/replacement-slot1254.png'))>0;p=np.asarray(Image.open(BASE/'inputs/visible-body-protection1254.png'))>0;front=np.array(Image.open(BASE/'inputs/OLD-RIGHT-front1254.png').convert('RGBA'));b=np.array(body)
    files=[expected]
    for name,source in [('F02-no-blade-diagnostic1254.png',np.zeros_like(control)),('F02-original-blade-reinserted1254.png',front)]:
        out=split_slot(control,b,source,m,p)['final'];path=target/name;Image.fromarray(out).save(path);expected=BASE/'composites'/name;assert sha(path)==sha(expected);files.append(expected)
    raw=Image.open(BASE/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png');canonical=canonical_source(raw);path=target/'canonical.png';canonical.save(path);expected=BASE/'layers/CANDIDATE-full-blade-canonical1254.png';assert sha(path)==sha(expected);files.append(expected)
    assert np.array_equal(np.array(raw.convert('RGBA')),np.array(canonical))
    root=np.asarray(Image.open(BASE/'inputs/deliberate-root-occlusion1254.png'))>0;record=read(BASE/'checks/raw-source-report.json');assert native_support_report(raw,m,root)==record['native_source_support'];assert candidate_support_report(np.asarray(canonical),m,root)==record['source_support'];assert not (BASE/'composites/F02-CANDIDATE.png').exists()
    result={'status':'PASS','exact_derived_raster_files':[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p)} for p in files],'exact_raster_count':len(files),'native_and_canonical_gate_reports_exact':True,'raw_to_canonical_RGBA_changes':0,'candidate_composite_created':False,'image_calls':0,'runtime_output':target.relative_to(APP).as_posix(),'art_acceptance':'NOT_INFERRED'}
    payload=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();(target/'receipt.json').write_bytes(payload)
    if args.receipt:
        with args.receipt.open('xb') as f:f.write(payload)
    print(json.dumps({'status':'PASS','exact_derived_rasters':len(files),'native_extent2630_reproduced':True,'new_image_calls':0}))
if __name__=='__main__':main()
