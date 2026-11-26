from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,shutil
a=Path(__file__).resolve().parent;p=a.parents[2];rows=[]
for name in ['viewer/index.html','viewer/app.js','viewer/style.css']:
 f=p/name;out=a/'before'/name;out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();shutil.copyfile(f,out);rows.append({'path':name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(a/'request.json').write_text(json.dumps({'id':'R016-A002','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'user_original':'幫我把右邊的合成圖,人物改成半透明可透視','scope':'Right preview transparency and optional layer-through reconstruction only. No generation or frozen sprite edits.','before_ui':rows,'source_checkpoint':'evidence/experiments/R016/checkpoints/C001/inventory.json','owner_acceptance':'NOT_REVIEWED'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
