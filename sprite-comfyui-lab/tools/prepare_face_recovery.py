"""R004 A03: retain failed calibration and prepare RGB-mask-only recovery."""
from pathlib import Path
import json,uuid,hashlib,shutil
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab';BASE=LAB/'research/experiments/R004'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    target=LAB/'tools/face_trial_v3.py'
    if target.exists() or (BASE/'comfy-v3').exists():raise ValueError('Fresh recovery only')
    text=(LAB/'tools/face_trial_v2.py').read_text('utf-8')
    for a,b in [('candidate-v2.json','candidate-v3.json'),('preflight.json','preflight-v3.json'),
        ("BASE/'runtime-inputs.json'","BASE/'runtime-inputs-v3.json'"),
        ("BASE/'comfy'","BASE/'comfy-v3'"),("BASE/'comfy/planned-ids.json'","BASE/'comfy-v3/planned-ids.json'"),
        ('checks/calibration.json','checks/calibration-v3.json')]:
        if a not in text:raise ValueError('Missing replacement '+a)
        text=text.replace(a,b)
    text=text.replace("LAB/'tests/test_face_trial_guards.py',","LAB/'tests/test_face_trial_guards.py', LAB/'tests/test_face_trial_v3.py', LAB/'tools/prepare_face_recovery.py',")
    with target.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    runtime=json.loads((BASE/'runtime-inputs.json').read_bytes())
    for size in ['full','head']:
        src=BASE/'mask-reader-probe'/('rgb-mask-'+size+'.png')
        old=np.array(Image.open(BASE/'inputs'/('mask-'+size+'.png')))
        new=np.array(Image.open(src))
        if not all(np.array_equal(new[:,:,c],old) for c in range(3)):raise ValueError('Mask support changed')
        name='R004-mask-'+size+'-RGB.png';dst=LAB/'runtime/ComfyUI/input'/name
        with src.open('rb') as a,dst.open('xb') as b:shutil.copyfileobj(a,b)
        runtime[name]={'source':str(src),'sha256':sha(src)}
    put(BASE/'runtime-inputs-v3.json',runtime)
    planned={}
    for folder in sorted((BASE/'comfy').iterdir()):
        if not folder.is_dir():continue
        api=json.loads((folder/'api.json').read_bytes());ui=json.loads((folder/'ui.json').read_bytes())
        name=folder.name
        api['3']['inputs']['image']=api['3']['inputs']['image'].replace('.png','-RGB.png')
        api['6']['inputs']['filename_prefix']+='-V3'
        for node in ui['nodes']:
            if node['id']==3:node['widgets_values'][0]=api['3']['inputs']['image']
            if node['id']==6:node['widgets_values'][0]=api['6']['inputs']['filename_prefix']
        put(BASE/'comfy-v3'/name/'api.json',api);put(BASE/'comfy-v3'/name/'ui.json',ui)
        planned[name]=str(uuid.uuid4())
    put(BASE/'comfy-v3/planned-ids.json',planned)
    put(BASE/'calibration-recovery-A03.json',{'status':'AWAITING_ORIGINAL_ASTRA','reason':'Actual pinned decoder maps L8 white255 to0.996108949; RGB white255 to1.0',
        'changed_factor':'PNG encoding of the identical binary mask L8→RGB; all three RGB channels equal original L8 pixels',
        'unchanged':['source A01','head crop184,8,312,136','2490 support pixels','same edit prompt and two Luna packets','fixed composition coordinates','Luna2call cap, no retry'],
        'initial_calibration':'4/4 graphs executed;2/4 exact tests passed;diagnostic A/Bequal but both 1LSB wrong; no Luna release',
        'new_budget':{'fresh_RGB_calibration_graphs':4,'fresh_final_composition_graphs':2,'cumulative_R004_graph_cap':10,'Luna_image_calls_cap':2,'API_calls':0,'local_model_calls':0,'retry_per_named_graph':0},
        'gate':'All4 new RGB-mask exact calibration checks must PASS; do not change tolerance or upstream Comfy source',
        'guard':'sprite-comfyui-lab/tools/face_trial_v3.py','candidate':'candidate-v3.json','preflight':'preflight-v3.json',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}})
    print('Fresh RGB-mask recovery prepared; no graph/model call')
if __name__=='__main__':main()
