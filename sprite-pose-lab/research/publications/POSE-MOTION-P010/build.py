from pathlib import Path
import importlib.util,json,math
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
s=json.loads((BASE/'story.json').read_text(encoding='utf-8'))
for c in s['assertions']:
 value=json.loads((APP/c['path']).read_text(encoding='utf-8'))
 for key in c['keys']:value=value[key]
 if isinstance(c['value'],float):
  if not math.isclose(value,c['value'],abs_tol=1e-8):raise ValueError('Numeric evidence changed')
 elif value!=c['value']:raise ValueError('Evidence assertion failed')
spec=importlib.util.spec_from_file_location('pose_v2',BASE.parent/'POSE-R003-P002/build_v2.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.main(BASE)
