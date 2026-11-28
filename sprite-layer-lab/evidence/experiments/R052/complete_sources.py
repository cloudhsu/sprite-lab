"""Add original outside-scope provenance before running attribution."""
from prepare import BASE,APP,read,save,sha
index=read(BASE/'inputs/source-index.json');old=read(APP/read(APP/index['recipe'])['parent_recipe']);local=old['local_replacement'];path=local['baseline'];assert sha(APP/path)==local['baseline_sha256']
files=[{'path':path,'sha256':sha(APP/path),'role':'Historical pre-cap baseline inherited outside replacement scope'}]
recipe=path[:-4]+'.json'
if (APP/recipe).exists():files.append({'path':recipe,'sha256':sha(APP/recipe),'role':'Original historical baseline recipe'})
save(BASE/'contracts/AD001-historical-baseline-lineage.json',{'status':'SUPPLEMENTARY_INPUT_LINEAGE_BEFORE_DIAGNOSTICS','parent_trial_sha256':sha(BASE/'contracts/trial-v1.json'),'reason':'Explicitly bind local_replacement.baseline because ORIGINAL-outside-repair is already a baked historical composite. Attribution must continue through that lineage. Original42inputs anddiagnostic scope unchanged.','files':files,'replacement_mask':local['mask'],'replacement_mask_already_in_v1':True,'new_art_candidates':0,'new_image_calls':0})
print('R052_BASELINE_LINEAGE_BOUND',len(files))
