"""Replay four source-only clips and validate all seven retained APNG payloads."""
from pathlib import Path
from datetime import datetime,timezone
import argparse,hashlib,importlib.util,json,platform
import numpy as np
from PIL import Image,__version__ as pillow_version
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--receipt',type=Path);args=parser.parse_args()
    if args.receipt and args.receipt.resolve().is_relative_to(BASE) and (BASE/'checkpoints/C001').exists():raise ValueError('Frozen sources: write a new external/amendment receipt')
    contract=read(BASE/'contracts/trial-v1.json');export=read(BASE/'checks/clip-export.json')
    for row in contract['fixed_inputs']:assert sha(BASE/'inputs'/Path(row['copy']).name)==row['sha256']
    target=APP/'runtime'/('REPLAY-R038-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'));target.mkdir()
    spec=importlib.util.spec_from_file_location('r038_exact_apng',BASE/'build_clips.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.BASE=target
    expected={Path(row['path']).name:row for row in export['APNG_files']};regenerated=[]
    for group in ['CONTROL','CANDIDATE']:
        images=[Image.open(BASE/'inputs'/n).convert('RGBA') for n in ['F02-common.png','F03-'+group+'.png','F04-common.png']]
        for suffix,frames in [('native',images),('512',[im.resize((512,512),Image.Resampling.NEAREST) for im in images])]:
            name=group+'-'+suffix+'-once.apng';out=target/name;module.apng(out,frames,contract['durations_ms'])
            assert sha(out)==expected[name]['sha256'],name
            regenerated.append({'file':name,'sha256':sha(out),'byte_equal':True})
    decoded=[]
    for row in export['APNG_files']:
        p=BASE/row['path'];assert sha(p)==row['sha256'];im=Image.open(p);assert im.n_frames==3 and im.info['loop']==1
        frames=[]
        for i,d in enumerate(contract['durations_ms']):
            im.seek(i);assert im.info['duration']==d
            frames.append({'index':i,'duration_ms':im.info['duration'],'RGBA_payload_sha256':hashlib.sha256(np.array(im.convert('RGBA')).tobytes()).hexdigest()})
        decoded.append({'path':row['path'],'canvas':list(im.size),'frames':frames})
    result={'status':'PASS','regenerated_source_APNG_byte_equal':regenerated,'retained_APNG_decode_checks':decoded,'regenerated_files':4,'decoded_retained_files':7,'decoded_retained_frames':21,
        'scope':'Four native/512source clips rerun by originalexportfunction. Three paired displayboards payloads/timing validated, not claimed independently rerendered.',
        'runtime_output':target.relative_to(APP).as_posix(),'dependencies':{'python':platform.python_version(),'Pillow':pillow_version,'numpy':np.__version__},'image_calls':0,'art_acceptance':'NOT_INFERRED'}
    payload=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode();(target/'receipt.json').write_bytes(payload)
    if args.receipt:
        args.receipt.parent.mkdir(parents=True,exist_ok=True)
        with args.receipt.open('xb') as stream:stream.write(payload)
    print(json.dumps({'status':'PASS','regenerated_APNG_byte_equal':4,'retained_decode_frames':21,'image_calls':0}))


if __name__=='__main__':main()
