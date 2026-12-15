"""Independent read-only gates over written PNGs; receipt is new, never overwrite research."""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image
APP=Path(__file__).resolve().parents[1];ROOT=APP.parent;RUN=APP/'research/experiments/R001'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def verify():
    c=json.loads((RUN/'contract.json').read_bytes());r=json.loads((RUN/'result.json').read_bytes());rows=[]
    assert sha(RUN/'contract.json')==r['contract_sha256']
    assert sha(APP/'tools/run_r001.py')==c['environment']['runner_sha256']
    for source in c['frames']:
        assert sha(ROOT/source['path'])==source['sha256']
    for variant in r['variants']:
        for row in variant['frames']:
            p=APP/row['output'];assert sha(p)==row['output_sha256']
            with Image.open(p) as im:
                assert im.mode=='P' and im.size==(128,128)
                a=np.asarray(im);rgba=np.asarray(im.convert('RGBA'))
                assert set(np.unique(a)).issubset(set(range(16)))
                assert set(np.unique(rgba[:,:,3])).issubset({0,255})
                assert np.array_equal(a==0,rgba[:,:,3]==0)
                palette=im.getpalette()
                expected=[v for n in c['fixed']['palette_rgb'] for v in [(n>>16)&255,(n>>8)&255,n&255]]
                assert palette[:48]==expected
                assert (rgba[:,:,3]>0).sum()==row['visible_pixels']
                rows.append({'output':row['output'],'sha256':sha(p),'status':'PASS'})
        assert sha(APP/variant['frames'][0]['output'])==sha(APP/variant['frames'][7]['output'])
    native=json.loads((RUN/'native-A02/receipt.json').read_bytes())
    assert native['end_holds_F08'] and native['render_ticks']==298
    for bg in ['dark','light']:
        trace=[t for t in native['trace'] if t['background']==bg]
        times=[sum(c['fixed']['timing_ms'][:i]) for i in range(8)]
        observed=[next(t['simulation_ms'] for t in trace if t['frame']==i+1) for i in range(8)]
        assert observed==times
    report={'status':'PASS','scope':'Source hashes, written PNG palette/alpha, reuse, deterministic native phase starts',
        'checks':rows,'source_hashes_unchanged':True,'written_pngs_checked':len(rows),'native_phase_starts_ms':times,
        'aesthetic_review':'NOT_EVALUATED','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    path=RUN/'checks/mechanical-A02.json';path.parent.mkdir(exist_ok=True)
    with path.open('x',encoding='utf-8') as stream:json.dump(report,stream,ensure_ascii=False,indent=2);stream.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False))


if __name__=='__main__':verify()
