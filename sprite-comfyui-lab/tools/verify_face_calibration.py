"""Required direct RGB-v3 result comparison before the two-call Luna lease."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parents[1]/'research/experiments/R004'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rgb(p):return np.array(Image.open(p).convert('RGB'))
a=BASE/'comfy-v3/CAL-COLOR-A/result.png';b=BASE/'comfy-v3/CAL-COLOR-B/result.png';e=BASE/'inputs/expected-color.png'
diff_ab=int(np.any(rgb(a)!=rgb(b),axis=2).sum())
diff_ae=int(np.any(rgb(a)!=rgb(e),axis=2).sum());diff_be=int(np.any(rgb(b)!=rgb(e),axis=2).sum())
cal=json.loads((BASE/'checks/calibration-v3.json').read_bytes())
ok=cal['status']=='PASS' and diff_ab==diff_ae==diff_be==0
with (BASE/'checks/calibration-v3-direct-comparison.json').open('x',encoding='utf-8') as f:
    json.dump({'status':'PASS' if ok else 'FAIL','source_scope':'Actual RGB-mask comfy-v3 results, not legacy L8 results',
        'files':[{'path':str(p),'sha256':sha(p)} for p in [a,b,e]],'A_vs_B_different_pixels':diff_ab,'A_vs_expected_different_pixels':diff_ae,'B_vs_expected_different_pixels':diff_be,
        'receipt_correction':'calibration-v3.json A_B_diagnostic_equal was calculated on old comfy L8 files; this receipt supersedes only that direct-comparison claim.',
        'new_graph_submissions':0,'new_model_calls':0},f,ensure_ascii=False,indent=2);f.write('\n')
print('Direct RGB calibration', 'PASS' if ok else 'FAIL')
if not ok:raise SystemExit(1)
