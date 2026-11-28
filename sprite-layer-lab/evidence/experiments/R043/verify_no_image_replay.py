"""Reproduce input engineering only; no model image or art claim exists."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,json
import numpy as np
from PIL import Image
from build_guide import create
from blade_core import native_support_report,split_slot
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path);args=parser.parse_args()
    if args.receipt and args.receipt.resolve().is_relative_to(BASE) and (BASE/'checkpoints/C001').exists():raise ValueError('Frozenround; newreceipt outsideonly')
    target=APP/'runtime'/('REPLAY-R043-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));target.mkdir();image,metadata=create();assert metadata==read(BASE/'contracts/guide-calibration-v1.json');image.save(target/'guide.png');expected=BASE/'inputs/04-F02-blade-geometry-native1254.png';assert sha(target/'guide.png')==sha(expected)
    slot=np.asarray(Image.open(BASE/'inputs/replacement-slot1254.png'))>0;root=np.asarray(Image.open(BASE/'inputs/deliberate-root-occlusion1254.png'))>0;assert native_support_report(image,slot,root)==read(BASE/'checks/guide-support.json')['native_support']
    control=np.array(Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA'));body=np.array(Image.open(BASE/'layers/F02-original-BODY-cleanplate1254.png').convert('RGBA'));p=np.asarray(Image.open(BASE/'inputs/visible-body-protection1254.png'))>0;overlay=split_slot(control,body,np.array(image),slot,p)['final'];Image.fromarray(overlay).save(target/'overlay.png');expected_overlay=BASE/'previews/GUIDE-over-original-guard1254.png';assert sha(target/'overlay.png')==sha(expected_overlay)
    job=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01';assert not (job/'raw.png').exists() and not (job/'gui-result.json').exists();assert not (BASE/'composites/F02-CANDIDATE.png').exists()
    result={'status':'PASS_INPUT_ENGINEERING_ONLY','guide_and_overlay_byte_exact':2,'calibration_metadata_equal':True,'guide_support_equal':True,'model_source_absent':True,'candidate_composite_absent':True,'new_image_tool_calls':0,'runtime_output':target.relative_to(APP).as_posix(),'not_claimed':'Guideeffect orsourcequality'};data=(json.dumps(result,indent=2)+'\n').encode();(target/'receipt.json').write_bytes(data)
    if args.receipt:
        with args.receipt.open('xb') as f:f.write(data)
    print(json.dumps(result))
if __name__=='__main__':main()
