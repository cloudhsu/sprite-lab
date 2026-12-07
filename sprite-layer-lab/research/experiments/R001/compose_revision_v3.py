"""Config-only seam experiment: move whole existing arm layers, preserve V1/V2."""
from pathlib import Path
import json,hashlib,copy,subprocess,sys
from datetime import datetime,timezone
from PIL import Image,ImageChops,ImageDraw
root=Path(__file__).resolve().parent;project=root.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def put(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')
def url(path):return '../'+path.relative_to(project).as_posix()
name='R001-V003';dest=root/'composites'/name;dest.mkdir(exist_ok=False)
previews=root/'previews'/name;previews.mkdir(exist_ok=False)
deltas={'K01':[-15,-15],'K02':[-15,-10],'K03':[-20,-30]}
put(root/'contracts/composition-revision-v3.json',{'id':'R001-COMP-v3','predecessor':'R001-V002','trigger':'Astra review exposed sleeve-top cut edges; user clarified whole-part translation before composition.','method_version':'0.4','method_sha256':sha(project/'METHOD.md'),'delta_relative_to_v2':deltas,'constant':['all raw source bytes','all masks','body placement','canvas','source scale','layer order'],'change':'Whole arm-layer translations only; no anatomy repaint, rotation, scale or warp.','created_at_utc':datetime.now(timezone.utc).isoformat(),'acceptance':'PENDING'})
catalog=json.loads((project/'viewer/catalog.json').read_text(encoding='utf-8'))
version=copy.deepcopy(catalog['versions'][-1]);version['id']=name;version['label']=name+' · 整層平移／袖口覆蓋';version['method_version']='0.4';version['directions']['NW']['note']='同一批原圖，只調整整層位移與肩甲覆蓋；三姿勢候選，尚待審閱。'
frames=[];gif=[];contact=Image.new('RGB',(1536,560),'#eef2ec')
for index,old_frame in enumerate(version['directions']['NW']['frames']):
    key=old_frame['id'];old_path=root/'composites/R001-V002'/f'NW-{key}.json';recipe=json.loads(old_path.read_text(encoding='utf-8'))
    recipe['version']=name;recipe['composition_method_version']='0.4';recipe['composition_method_sha256']=sha(project/'METHOD.md');recipe['predecessor_recipe_sha256']=sha(old_path);recipe['renderer_sha256']=sha(Path(__file__));recipe['delta_relative_to_predecessor']=deltas[key]
    recipe['revision_contract_sha256']=sha(root/'contracts/composition-revision-v3.json')
    recipe['layers'][0]['translation']=[a+b for a,b in zip(recipe['layers'][0]['translation'],deltas[key])]
    image=Image.new('RGBA',tuple(recipe['canvas']),(0,0,0,0))
    sources={entry['id']:entry for entry in recipe['layers']}
    for operation in recipe['operations']:
        source=sources[operation['source']];path=root/source['path'];assert sha(path)==source['sha256'];layer=Image.open(path).convert('RGBA')
        if operation['mask']:
            mask_path=root/operation['mask'];assert sha(mask_path)==operation['mask_sha256'];mask=Image.open(mask_path).convert('L');layer.putalpha(ImageChops.multiply(layer.getchannel('A'),mask))
        image.alpha_composite(layer,tuple(source['translation']))
    output=dest/f'NW-{key}.png';image.save(output);recipe['output_sha256']=sha(output)
    record=dest/f'NW-{key}.json';put(record,recipe)
    frame=copy.deepcopy(old_frame);frame['image']=url(output);frame['composition_record']=url(record);frame['verdict']='待審閱';frames.append(frame)
    for bg,label in [('#edf1e8','light'),('#202d35','dark'),('#087ac2','blue')]:
        canvas=Image.new('RGBA',image.size,bg);canvas.alpha_composite(image);canvas.convert('RGB').save(previews/f'NW-{key}-{label}.png')
    thumb=Image.new('RGBA',image.size,'#eef2ec');thumb.alpha_composite(image);thumb=thumb.convert('RGB').resize((512,512),Image.Resampling.LANCZOS);contact.paste(thumb,(512*index,0));ImageDraw.Draw(contact).text((512*index+16,526),key+' / '+name,fill='#274b43');gif.append(thumb.resize((420,420),Image.Resampling.LANCZOS))
contact.save(previews/'NW-contact.png');gif[0].save(previews/'NW-keyposes.gif',save_all=True,append_images=gif[1:],duration=[f['duration_ms'] for f in frames],loop=0,disposal=2)
version['directions']['NW']['frames']=frames;version['preview_gif']=url(previews/'NW-keyposes.gif');version['contact_sheet']=url(previews/'NW-contact.png')
put(dest/'index.json',{'version':name,'frames':frames,'canvas':recipe['canvas'],'source_count':4,'scope':'three key poses, not full six/eight-frame animation','owner_acceptance':'PENDING','required_denominator':3,'final_pass_count':None})
catalog['versions'].append(version);(project/'viewer/catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Saturated-background checks for all earlier edge-fringe flags, preserving originals.
for prior in ['R001-V001','R001-V002']:
    image=Image.open(root/'composites'/prior/'NW-K03.png').convert('RGBA');bg=Image.new('RGBA',image.size,'#087ac2');bg.alpha_composite(image);bg.convert('RGB').save(root/'previews'/prior/'NW-K03-blue.png')
checker=Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py')
runs=[]
for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe','sequence-qc']:
    argv=[sys.executable,str(checker),mode,*[str(dest/f"NW-{frame['id']}.png") for frame in frames]]
    if mode=='sequence-qc':argv.append('--reject-edge-touch')
    result=subprocess.run(argv,capture_output=True);log=root/'checks'/f'{name}-{mode}.txt';log.write_bytes(result.stdout+b'\nSTDERR:\n'+result.stderr);runs.append({'mode':mode,'exit_code':result.returncode,'argv':argv,'checker_sha256':sha(checker),'log':log.relative_to(root).as_posix()})
put(root/'checks/mechanical-qc-v3.json',{'runs':runs,'limits':'Mechanical flags retained for manual review, not owner acceptance.'})
print(json.dumps({'version':name,'whole_layer_translation_only':True,'all_sources_unchanged':True,'frames':3,'qc_exit_codes':[run['exit_code'] for run in runs]}))
