"""Freeze S/F02 source attribution before computing any pixel ablations."""
from pathlib import Path
import hashlib,json,shutil,sys
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert not (BASE/'contracts/trial-v1.json').exists()
    for n in ['inputs','contracts','checks','reviews','diagnostics','previews']:(BASE/n).mkdir(exist_ok=True)
    parent=APP/'evidence/experiments/R051';cp=parent/'checkpoints/C001/inventory.json';assert sha(cp)=='f27ac2e5ad98afb24a5ce22b991c647abafffb98b54d4b0bca6f43b893da3800';iv=read(cp);assert len(iv['files'])==760
    for row in iv['files']:assert sha(parent/row['path'])==row['sha256']
    files={}
    def pin(path,role):
        p=APP/path;files.setdefault(path,{'path':path,'sha256':sha(p),'bytes':p.stat().st_size,'role':role});return files[path]
    native='evidence/experiments/R051/composites/INTEGRATED/S/F02';recipe=read(APP/(native+'.json'));assert len(recipe['layers'])==6
    for suffix in ['.json','.png']:pin(native+suffix,'Frozen S/F02 baseline')
    oldpath=recipe['parent_recipe'];pin(oldpath,'Full lineage recipe');old=read(APP/oldpath)
    for layer in recipe['layers']+old['unscoped_source_layers']:assert pin(layer['source'],'Scoped or complete pre-scope art')['sha256']==layer['sha256']
    for cell in old['source_cells'].values():
        for key in ['path','raw','unregistered_path']:
            if key in cell:pin(cell[key],'Complete historical source cell/raw preserved')
    stem='evidence/experiments/R015/formal-layers/R015-S-V006/F02/'
    for name in ['RIGHT-complete1254.png','RIGHT-front-mask512.png','RIGHT-edge-rejoined512.png','RIGHT-back-export1254.png','RIGHT-front-export1254.png','BODY-export1254.png']:pin(stem+name,'Complete parent / original split / class mask')
    folder='evidence/experiments/R016/formal-layers/R016-S-V004/F02/'
    for name in ['replacement-mask1254.png','PAULDRON-and-socket-complete512.png','cap-visible-scope-mask512.png','PAULDRON-metal-mask512.png','BODY-old-plate-erased-mask512.png','BODY-old-cap-cloth-restoration.json']:pin(folder+name,'Prior actual masking and restoration lineage')
    for path in ['evidence/experiments/R015/formal-layers/R015-S-V006/pipeline-snapshots/compose_direction.py','evidence/experiments/R016/formal-layers/R016-S-V004/compose_caps.snapshot.py','tools/export_locked_frame.py','evidence/experiments/R051/reviews/art-matrix.json','evidence/experiments/R051/outcome.json']:
        if (APP/path).exists():pin(path,'Actual source-generation process or parent review')
    for key in ['F01','F03']:
        for ext in ['png','json']:pin('evidence/experiments/R051/composites/INTEGRATED/S/'+key+'.'+ext,'Adjacent phase context only, not new candidate')
    for src,name in [('METHOD.md','METHOD-used.md'),('runtime/generation-hold.json','hold-before.json'),('action-timeline.json','timeline-used.json'),('actors.json','actors-used.json')]:
        pin(src,'Current authority snapshot')['copy']='inputs/'+name;shutil.copyfile(APP/src,BASE/'inputs'/name)
    pin('evidence/experiments/R051/checkpoints/C001/inventory.json','Frozen previous experiment inventory')
    index={'source_commit':'0852e6c327c343c427ac0cf17578d001f5e43168','parent_verified_files':760,'recipe':native+'.json','expected_PNG':native+'.png','layers':recipe['layers'],'unscoped_source_layers':old['unscoped_source_layers'],'complete_RIGHT':stem+'RIGHT-complete1254.png','class512':stem+'RIGHT-front-mask512.png','RIGHT512':stem+'RIGHT-edge-rejoined512.png','files':list(files.values())};save(BASE/'inputs/source-index.json',index)
    save(BASE/'contracts/trial-v1.json',{'id':'R052-S-F02-NATIVE-SOURCE-ATTRIBUTION','status':'FROZEN_DIAGNOSTIC_TRIAL','previous_goal_turn':'PROGRESS R051 full8 integration and L054, remote0852e6c all824changedbytes confirmed','method_used':'0.37','hypothesis':'Visible axillary point and diagonal sleeve line may have distinct source or compositing causes. Native ordered prefix/leave-one-out and complete-parent comparison can identify contributions without deleting art.','input_index_sha256':sha(BASE/'inputs/source-index.json'),'prestudy_sha256':sha(BASE/'reviews/astra-prestudy.json'),'fixed':'Exact6sourceRGBA/xy/order,1254canvas/pivot, frozen S/F02, full parents, existing mask; historical transforms are lineage, not new scaling','factor':'One original source omitted at a time for attribution only; prefixes and single layers provide observations, not repair candidates','budgets':{'image_calls':0,'new_raws':0,'new_art_frame_candidates':0,'diagnostic_single_layers':6,'diagnostic_prefixes':6,'diagnostic_leave_one_out':6,'retunes':0},'queries':read(BASE/'reviews/astra-prestudy.json'),'checks':['Reproduce original control byte-exact with formal-source reader on fresh transparent canvas','Every fixed sample records sourceRGBA,prefixRGBA,leave-one-outRGBA and alpha-over effective weights; weights are not anatomical ownership','Trace complete RIGHT vs original split, native512 class and1254 export; quantify internal alpha deficit separately from outer silhouette','Verify scope membership and original outside-repair inheritance; do not blame topcap from screen proximity','Protect real sleeve/cap/chest and background gap samples; no sourcepixel edits or masks in this diagnostic','All original frame/source/hold hashes remain equal; only diagnostic outputs'],'stop':['Any input drift or baseline mismatch','Unobservable contribution stays UNKNOWN','No source edits/new art generation in R052; repair requires separate frozen contract after review'],'quality_scope':'Visible point/line attribution only; no anatomy/handedness/boot/weightbearing certification or owner acceptance','owner_review':{'status':'NOT_REVIEWED'},'generation':'Hold unchanged; no Luna invocation or R043 retry','journal':'Evaluate after cause and any separately validated repair; do not create filler article for merely restating observations'})
    print(json.dumps({'status':'R052_PREREGISTERED','source_files':len(files),'input_index_sha256':sha(BASE/'inputs/source-index.json'),'contract_sha256':sha(BASE/'contracts/trial-v1.json')}))
if __name__=='__main__':main()
