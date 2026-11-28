"""Reuse frozen control/criteria, replace only reference4 content+role sentence."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];OLD=BASE.parent/'R042'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    for n in ['inputs','contracts','checks','reviews','previews','layers','composites','attempts']:(BASE/n).mkdir()
    rows=[];excluded={'METHOD-used.snapshot.md','METHOD-after-0.30.snapshot.md','actors-used.snapshot.json','hold-before.json'}
    for src in sorted((OLD/'inputs').iterdir()):
        if not src.is_file() or src.name in excluded:continue
        dst=BASE/'inputs'/src.name;shutil.copyfile(src,dst);rows.append({'source':src.relative_to(APP).as_posix(),'copy':dst.relative_to(BASE).as_posix(),'sha256':sha(dst)})
    extras=[(APP/'METHOD.md','inputs/METHOD-used.snapshot.md'),(APP/'actors.json','inputs/actors-used.snapshot.json'),(APP/'runtime/generation-hold.json','inputs/hold-before.json'),(APP.parent/'lab-registry.json','inputs/lab-registry.snapshot.json'),(OLD/'layers/F02-original-BODY-cleanplate1254.png','layers/F02-original-BODY-cleanplate1254.png'),(OLD/'outcome.json','inputs/R042-outcome.snapshot.json'),(OLD/'contracts/trial-v1.json','inputs/R042-trial.snapshot.json'),(OLD/'contracts/interpretation-v2.json','inputs/R042-interpretation-v2.snapshot.json'),(OLD/'checks/clearance-proof.json','inputs/R042-clearance-proof.snapshot.json'),(OLD/'reviews/astra-clearance.json','inputs/R042-clearance-review.snapshot.json'),(OLD/'reviews/astra-source.json','inputs/R042-source-review.snapshot.json'),(OLD/'checks/raw-source-report.json','inputs/R042-raw-source-report.snapshot.json'),(OLD/'checkpoints/C001/inventory.json','inputs/R042-C001.snapshot.json'),(OLD/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/raw.png','inputs/CONTROL-R042-raw1254.png'),(OLD/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/prompt.txt','inputs/CONTROL-R042-prompt.txt'),(OLD/'attempts/R042-SE-F02-VISIBLE-BLADE-A01/tool-packet.json','inputs/CONTROL-R042-packet.snapshot.json'),(OLD/'blade_core.py','blade_core.py')]
    for src,name in extras:
        dst=BASE/name;assert not dst.exists();shutil.copyfile(src,dst);rows.append({'source':str(src),'copy':dst.relative_to(BASE).as_posix(),'sha256':sha(dst)})
    assert read(BASE/'inputs/lab-registry.snapshot.json')['labs'][0]['id']=='layer'
    save(BASE/'checks/input-provenance.json',{'status':'SOURCE_COPIES_EXACT','sources':rows,'inherited_first3_refs_and_masks':'Byte-exactR042; onlyref4newgeometryguide','old_control':'HistoricalR042onecall, no freshcontrolgeneration; no statisticalgeneralization','new_image_calls':0})
    save(BASE/'checks/turn-classification.json',{'previous_goal_turn':'PROGRESS','previous_commit':'a214c0dfbd87ad6fddcf95be1639031b1e8da9ea','evidence':'R042160frozenfiles,onecallsourcefail,method0.30,L048,225remotecontentchecks','scope':'Old64candidatesremain, newmethodeightdirectionvalidationunfinished; no artacceptance claimed','priority':'Actualref4guide substitution trial, not moremeasurementwithoutgeneration'})
    save(BASE/'contracts/proposal-v1.json',{'id':'R043-REF4-GEOMETRY-SUBSTITUTION-v1','status':'PRE_CALL_DESIGN_PENDING_GUIDE_REVIEW','lab':'layer','action':'atk01','direction':'SE','frame':'F02','method_used':'0.30','hypothesis':'Fullcanvas isolatedbladegeometry reference can improve bladebase termination against R042 enlargedcontext reference','fixed':'First3referencebytes, slot/body/root masks, location8/10px, native+canonicalalpha40, sourceoperator andoriginalBODY; sameexistingLuna','changed_bundle':'Reference4 representation/magnification/context anditsroleparagraph only','guide':'OriginalF02projectedBLADE similarityaligned to2Dobservedentry/tip; originalmesh/camera andmatrix saved; neutralinputonly, neverfinalart','limits':'Meshbasecenter vs visibleguardentry semantics differ; guidealignment notphysical3Dreconstruction, rawneverrescaled; onehistoricalcontrol+onefreshcandidate not broadsuccessrate','budget':{'new_image_calls':1,'automatic_retry':0},'production_allowed':False,'owner_acceptance':'NOT_REVIEWED'})
    print(json.dumps({'status':'R043_INPUTS_READY','source_copies':len(rows),'new_image_calls':0}))
if __name__=='__main__':main()
