"""Prepare fixed component sources for a no-generation transverse-width study."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    for name in ['inputs','contracts','checks','reviews','previews','measurements']:(BASE/name).mkdir()
    copies=[('evidence/experiments/R038/inputs/F02-common.png','F02-final1254.png'),('evidence/experiments/R038/inputs/F03-CANDIDATE.png','F03-final1254.png'),('evidence/experiments/R038/inputs/F04-common.png','F04-final1254.png'),
        ('evidence/experiments/R036/inputs/source-weapon-canonical1024.png','F03-weapon-canonical1024.png'),
        ('evidence/experiments/R038/reviews/astra-unmarked-observations.json','native-axis-observations.snapshot.json'),
        ('evidence/experiments/R039/outcome.json','R039-outcome.snapshot.json'),('evidence/experiments/R039/checkpoints/C001/inventory.json','R039-C001.snapshot.json'),
        ('evidence/experiments/R015/model/camera.json','camera-used.snapshot.json'),('evidence/experiments/R004/pose3d_renderer.py','projector-used.snapshot.py'),
        ('METHOD.md','METHOD-used.snapshot.md'),('ART_BRIEF.md','ART_BRIEF-used.snapshot.md'),('actors.json','actors-used.snapshot.json'),('runtime/generation-hold.json','hold-before.json')]
    for phase in ['F02','F03','F04']:
        copies += [(f'evidence/experiments/R015/model/shared/{phase}-mesh.json',phase+'-mesh.snapshot.json'),(f'evidence/experiments/R015/guides/SE/{phase}/landmarks.json',phase+'-guide-landmarks.snapshot.json')]
    for phase in ['F02','F04']:
        copies += [(f'evidence/experiments/R015/formal-layers/R015-SE-V007/{phase}/RIGHT-complete1254.png',phase+'-component1254.png'),
            (f'evidence/experiments/R015/formal-layers/R015-SE-V007/{phase}/RIGHT-edge-rejoined512.png',phase+'-complete512.png'),
            (f'evidence/experiments/R016/composites/R016-V002/SE-{phase}.json',phase+'-parent-recipe.snapshot.json')]
    rows=[]
    for source,name in copies:
        src=APP/source;dst=BASE/'inputs'/name;shutil.copyfile(src,dst);rows.append({'source':source,'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst)})
    for phase in ['F02','F04']:
        im=Image.open(BASE/'inputs'/(phase+'-complete512.png')).convert('RGBA').resize((1254,1254),Image.Resampling.LANCZOS)
        assert np.array_equal(np.array(im),np.array(Image.open(BASE/'inputs'/(phase+'-component1254.png')).convert('RGBA')))
        recipe=read(BASE/'inputs'/(phase+'-parent-recipe.snapshot.json'));assert recipe['source_cells']['RIGHT']['path'].endswith('R015-SE-V007/'+phase+'/RIGHT-edge-rejoined512.png')
    im=Image.open(BASE/'inputs/F03-weapon-canonical1024.png').convert('RGBA').resize((1254,1254),Image.Resampling.NEAREST);im.save(BASE/'inputs/F03-component1254.png')
    camera=read(BASE/'inputs/camera-used.snapshot.json');assert camera['type']=='ORTHOGRAPHIC' and camera['views']['SE']==-45 and camera['pitch_degrees']==30
    for phase in ['F02','F03','F04']:
        guide=read(BASE/'inputs'/(phase+'-guide-landmarks.snapshot.json'));assert guide['yaw']==-45 and guide['pitch']==30 and guide['export_canvas']==[1254,1254]
        mesh=read(BASE/'inputs'/(phase+'-mesh.snapshot.json'));blade=[p for p in mesh['parts'] if p['id']==15 and p['name']=='BLADE'];assert len(blade)==1 and len(blade[0]['vertices'])==9
        assert Image.open(BASE/'inputs'/(phase+'-component1254.png')).size==(1254,1254)
    save(BASE/'checks/input-provenance.json',{'status':'SOURCE_COPIES_AND_EXISTING_TRANSFORMS_VERIFIED','sources':rows,
        'derived_F03_component':{'source':'inputs/F03-weapon-canonical1024.png','source_sha256':sha(BASE/'inputs/F03-weapon-canonical1024.png'),'output':'inputs/F03-component1254.png','sha256':sha(BASE/'inputs/F03-component1254.png'),
            'transform':'Samefullcanvas NEAREST1024to1254 asR037; notbboxfit'},
        'old_neighbor_transform':'OriginalcompleteRIGHT512 LANCZOS1254 matches retainedcomplete1254 exactly','component_isolation':'F02/F04 completeARM_HAND_SWORD; F03completeWEAPON; midslices must independentlyexcludeotherparts',
        'final_visibility':'Componentalpha is pre-occlusion sourceoutline, not wholecharacteralpha or visible3Dreconstruction; compositevisibility check remainsrequired',
        'blade_mesh_identity':{'id':15,'name':'BLADE','vertex_count':9,'base':list(range(4)),'tip':8},'image_calls':0})
    save(BASE/'checks/turn-classification.json',{'previous_turn':'PROGRESS','previous_commit':'75ee364f5ed5e0a8fd5baf369b3484bd3fef7de3',
        'evidence':'R038115files/R039201files,oneactualgeneration,rejectedmaterial,method0.28,L045 and31remotecontentchecks',
        'priority':'Distinguish transverseprojection fromartstyle before widthorcolorredraw','global_scope':'Fullatk01eightdirections stillunfinished; not redefiningcompletion aswidthmeasurement'})
    print(json.dumps({'status':'R040_INPUTS_READY','source_copies':len(rows),'derived_component_planes':1,'image_calls':0}))


if __name__=='__main__':main()
