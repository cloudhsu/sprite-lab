"""Source-only setup for one bounded F02 blade-material trial; no image call."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    for name in ['inputs','contracts','checks','reviews','attempts','layers','composites','previews']:(BASE/name).mkdir()
    copies=[('evidence/experiments/R038/inputs/F02-common.png','F02-original1254.png'),
        ('evidence/experiments/R038/inputs/F02-common.json','F02-original-recipe.snapshot.json'),
        ('evidence/experiments/R038/inputs/F03-CANDIDATE.png','F03-B-style-context1254.png'),
        ('evidence/experiments/R038/inputs/F04-common.png','F04-common1254.png'),
        ('evidence/experiments/R038/checkpoints/C001/inventory.json','R038-C001.snapshot.json'),
        ('evidence/experiments/R038/outcome.json','R038-outcome.snapshot.json'),
        ('evidence/experiments/R038/reviews/astra-final-review.json','R038-review.snapshot.json'),
        ('evidence/experiments/R026/ASSESSMENT.md','R026-lessons.snapshot.md'),
        ('evidence/experiments/R027/ASSESSMENT.md','R027-lessons.snapshot.md'),
        ('ART_BRIEF.md','ART_BRIEF-used.snapshot.md'),('METHOD.md','METHOD-used.snapshot.md'),
        ('actors.json','actors-used.snapshot.json'),('runtime/generation-hold.json','hold-before.json')]
    records=[]
    for source,name in copies:
        src=APP/source;dst=BASE/'inputs'/name;shutil.copyfile(src,dst);records.append({'source':source,'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst)})
    recipe=read(BASE/'inputs/F02-original-recipe.snapshot.json')
    assert recipe['layers'][0]['id']=='ORIGINAL-outside-repair'
    src=APP/recipe['layers'][0]['source'];assert sha(src)==recipe['layers'][0]['sha256'];dst=BASE/'inputs/ORIGINAL-outside-repair1254.png';shutil.copyfile(src,dst)
    records.append({'source':src.relative_to(APP).as_posix(),'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst)})
    save(BASE/'checks/source-copies.json',{'status':'COPIED_BEFORE_MASK_AND_PROMPT','sources':records,'new_image_calls':0})
    save(BASE/'contracts/proposal-v1.json',{'id':'R039-F02-BLADE-MATERIAL-PROPOSAL','status':'SOURCE_PREPARATION_ONLY_NOT_GENERATION_ALLOWED',
        'method_used':'0.27','scope':'F02 visibleblade interior material only; source geometry, alpha, silhouette, tip, guard,grip,arm/body/boots protected',
        'groups':{'CONTROL':'OriginalF02 + sameF03B +sameF04','CANDIDATE':'SameF02 with fixed interiormask candidateRGB only +sameF03B+sameF04'},
        'planned_generation_budget':{'total_image_calls':1,'automatic_retry':0},'planned_pixel_operator':'ReplaceRGB only in predeclared internalblade mask; retain all originalalpha and exteriorRGBA; recompose original sixlayer recipe via modified ORIGINAL-outside-repair source, freshtransparentcanvas',
        'precall_requirements':['Astra unmarkedF02blade interiorpolygon with safe border/tip/guard exclusions','Original recipe exactreplay, selectedmask wholly in visiblebase, no otherlayer alpha there','Fixedmask createdbeforecandidate, sourcealpha threshold declared, candidatealpha support threshold declared','Exactprompt/orderedrefs/guard/pasteoperator reviewed; boundedhold allowance onlyafterpreflight'],
        'full_parent_retention':'Old fullRIGHT source/atlas and recipe lineage retained. This does not invent a complete hidden sword handle or validate oldhandchirality.',
        'material_not_geometry':'No bladewidth or outline correction claimed; ifmaterialdoesnotaddressdominantjump retainfailure/limit',
        'owner_acceptance':'NOT_REVIEWED','production_allowed':False})
    print(json.dumps({'status':'R039_SOURCE_INPUTS_READY_MASK_PENDING','source_copies':len(records),'actual_image_calls':0}))


if __name__=='__main__':main()
