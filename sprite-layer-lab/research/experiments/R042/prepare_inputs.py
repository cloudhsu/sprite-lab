"""Bind original 2D stack before a one-call full visible blade replacement."""
from pathlib import Path
import hashlib,json,shutil
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def replay(recipe,skip=()):
    out=Image.new('RGBA',tuple(recipe['canvas']))
    for layer in recipe['layers']:
        if layer['id'] in skip:continue
        p=APP/layer['source'];assert sha(p)==layer['sha256'];out.alpha_composite(Image.open(p).convert('RGBA'),tuple(layer['paste_xy']))
    return out
def main():
    for n in ['inputs','contracts','checks','reviews','previews','layers','composites','attempts']:(BASE/n).mkdir()
    pairs=[('METHOD.md','METHOD-used.snapshot.md'),('ART_BRIEF.md','ART_BRIEF-used.snapshot.md'),('actors.json','actors-used.snapshot.json'),('runtime/generation-hold.json','hold-before.json'),
      ('evidence/experiments/R041/outcome.json','R041-outcome.snapshot.json'),('evidence/experiments/R041/reviews/astra-results.json','R041-review.snapshot.json'),('evidence/experiments/R041/checkpoints/C001/inventory.json','R041-C001.snapshot.json'),
      ('evidence/experiments/R016/composites/R016-V002/SE-F02.json','F02-current-recipe.snapshot.json'),('evidence/experiments/R016/composites/R016-V002/SE-F02.png','F02-original1254.png'),('evidence/experiments/R015/composites/R015-V001/SE-F02.json','F02-three-layer-recipe.snapshot.json'),('evidence/experiments/R015/composites/R015-V001/SE-F02.png','F02-old-three-layer-final1254.png'),
      ('evidence/experiments/R015/formal-layers/R015-SE-V007/F02/RIGHT-complete1254.png','F02-complete-RIGHT1254.png'),('evidence/experiments/R015/formal-layers/R015-SE-V007/F02/RIGHT-edge-rejoined512.png','F02-complete-RIGHT512.png'),
      ('evidence/experiments/R040/inputs/F03-component1254.png','F03-current-completeWEAPON1254.png'),('evidence/experiments/R040/inputs/F03-final1254.png','F03-current-final1254.png'),('evidence/experiments/R040/inputs/F04-final1254.png','F04-original1254.png'),
      ('evidence/experiments/R040/inputs/F02-mesh.snapshot.json','F02-mesh.snapshot.json'),('evidence/experiments/R040/inputs/camera-used.snapshot.json','camera-used.snapshot.json'),('evidence/experiments/R040/inputs/projector-used.snapshot.py','projector-used.snapshot.py'),('evidence/experiments/R040/inputs/native-axis-observations.snapshot.json','observations-used.snapshot.json'),
      ('evidence/experiments/R039/inputs/style-material-native8x13.png','F03-steel-style8x13.png')]
    # Keep exact source layers; do not try to invert a baked composite's alpha.
    for source,name in [('evidence/experiments/R015/composites/R015-V001/SE-F02.json','OLD'),('evidence/experiments/R016/composites/R016-V002/SE-F02.json','CURRENT')]:
        recipe=read(APP/source)
        for layer in recipe['layers']:pairs.append((layer['source'],name+'-'+layer['id']+'1254.png'))
    rows=[]
    for source,name in pairs:
        dst=BASE/'inputs'/name;shutil.copyfile(APP/source,dst);rows.append({'source':source,'copy':dst.relative_to(BASE).as_posix(),'sha256':sha(dst)})
    old=read(BASE/'inputs/F02-three-layer-recipe.snapshot.json');current=read(BASE/'inputs/F02-current-recipe.snapshot.json')
    assert np.array_equal(np.array(replay(old)),np.array(Image.open(BASE/'inputs/F02-old-three-layer-final1254.png').convert('RGBA')))
    assert np.array_equal(np.array(replay(current)),np.array(Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA')))
    no_right=replay(old,('RIGHT-back','RIGHT-front'));no_right.save(BASE/'layers/F02-original-BODY-cleanplate1254.png')
    save(BASE/'checks/input-provenance.json',{'status':'SOURCE_COPIES_AND_ORIGINAL_STACK_REPLAY_VERIFIED','sources':rows,'old_three_layer_replay_changed_pixels':0,'current_six_layer_replay_changed_pixels':0,'cleanplate':{'path':'layers/F02-original-BODY-cleanplate1254.png','sha256':sha(BASE/'layers/F02-original-BODY-cleanplate1254.png'),'recipe':'inputs/F02-three-layer-recipe.snapshot.json','skipped_original_parts':['RIGHT-back','RIGHT-front'],'not_inpainted':True,'scope':'Existing BODY only; blade-removal region must still be reviewed for identity and fidelity beforecall'},'image_calls':0})
    save(BASE/'checks/turn-classification.json',{'previous_turn':'PROGRESS','previous_commit':'aeb8aaa6da9b9860bf44d8c2c353f2f60a45b3bd','evidence':'R041frozen79files,sourcecontrast,L047,139remotechangedfilesverified','priority':'Actualfullvisibleblade trial, guard/grip protected and originalstack background restoration first','full_scope':'Newatk01eightdirectionsstillunfinished;otherexistingunknowns remain'})
    print(json.dumps({'status':'R042_SOURCES_READY','source_copies':len(rows),'old_replay_difference':0,'current_replay_difference':0,'image_calls':0}))
if __name__=='__main__':main()
