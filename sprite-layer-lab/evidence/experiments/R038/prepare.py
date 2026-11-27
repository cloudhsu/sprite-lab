"""Freeze a three-exposure temporal diagnostic before producing clips."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,subprocess
from PIL import Image

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    for name in ['inputs','contracts','checks','reviews','previews','sequences']:(BASE/name).mkdir()
    copies=[]
    for frame in ['F02','F04']:
        for ext in ['png','json']:copies.append((f'evidence/experiments/R016/composites/R016-V002/SE-{frame}.{ext}',f'{frame}-common.{ext}'))
    for group in ['CONTROL','CANDIDATE']:
        for ext in ['png','json']:copies.append((f'evidence/experiments/R037/composites/{group}.{ext}',f'F03-{group}.{ext}'))
    copies += [('evidence/experiments/R016/composites/R016-V002/SE-sequence.json','old-full-sequence.snapshot.json'),
        ('action-timeline.json','timeline-used.snapshot.json'),('METHOD.md','METHOD-used.snapshot.md'),('runtime/generation-hold.json','hold-before.json'),
        ('actors.json','actors-used.snapshot.json'),('viewer/app.js','viewer-app-before.snapshot.js'),
        ('evidence/experiments/R037/checkpoints/C001/inventory.json','R037-C001.snapshot.json'),
        ('evidence/experiments/R037/outcome.json','R037-outcome.snapshot.json'),
        ('evidence/experiments/R036/checkpoints/C001/inventory.json','R036-C001.snapshot.json')]
    for frame in ['F02','F03','F04']:copies.append((f'evidence/experiments/R015/guides/SE/{frame}/landmarks.json',f'{frame}-guide-landmarks.snapshot.json'))
    records=[]
    for source,name in copies:
        src=APP/source;dst=BASE/'inputs'/name;shutil.copyfile(src,dst)
        records.append({'source':source,'copy':dst.relative_to(APP).as_posix(),'sha256':sha(dst)})
    timeline=read(BASE/'inputs/timeline-used.snapshot.json');frames=[f for f in timeline['frames'] if f['id'] in ['F02','F03','F04']]
    durations=[f['duration_ms'] for f in frames];assert durations==[90,140,65]
    pivot=[627.,959.7679596858778];recipes=[]
    for name in ['F02-common','F03-CONTROL','F03-CANDIDATE','F04-common']:
        recipe=read(BASE/'inputs'/(name+'.json'));im=Image.open(BASE/'inputs'/(name+'.png'))
        assert list(im.size)==recipe['canvas']==[1254,1254] and recipe['pivot']==pivot
        used=[]
        for layer in recipe['layers']:
            assert sha(APP/layer['source'])==layer['sha256']
            used.append({k:layer[k] for k in ['id','source','sha256','paste_xy']})
        recipes.append({'input':name,'recipe_sha256':sha(BASE/'inputs'/(name+'.json')),'actual_layers':used,
            'full_source_records':'See frozen source_cells/unscoped_source_layers for old neighbors; full arm/weapon retained in R037 inputs for F03'})
    save(BASE/'checks/input-proof.json',{'status':'PASS_FIXED_CANVAS_TIMING_AND_SOURCE_LAYERS','source_copies':len(records),'pivot':pivot,'durations_ms':durations,
        'total_duration_ms':sum(durations),'unique_input_frames':4,'logical_exposures':6,'recipes':recipes,'new_image_calls':0})
    contract={'id':'R038-SE-F02-F04-CONTACT-TEMPORAL-v1','status':'FROZEN_DIAGNOSTIC_CONTRACT','created_at_utc':datetime.now(timezone.utc).isoformat(),
        'method_used':'0.26','lab':'layer','action':'atk01','direction':'SE','frame_ids':['F02','F03','F04'],
        'question':'Does replacing only F03 contact window create a distinct hand/hilt/blade discontinuity between exactly the same neighboring poses?',
        'groups':{'CONTROL':['same old F02','R037CONTROL F03','same old F04'],'CANDIDATE':['same old F02','R037CANDIDATE F03','same old F04']},
        'changed_factor':'Only F03contact-windowRGBA already frozen inR037; no new art, registration, mask or timing changes',
        'fixed_inputs':records,'canvas':[1254,1254],'pivot':pivot,'durations_ms':durations,'duration_total_ms':295,
        'playback':{'mode':'once','end':'Hold F04, no F04-to-F02 transition graded','repeat_button':'Restart F02 after finishing','speed':'Nominal1x plus selectable slowdown; static enlarged crops clearly separate from timed observations'},
        'exports':{'native_APNG':2,'whole_canvas512_APNG':2,'paired_comparison_APNG_three_backgrounds':3,
            'APNG_loop':1,'disposal':0,'blend':0,'frame_decode':'Every decodedRGBA equals declared fullframe source at its declared resolution, durations read back90/140/65',
            'final_RGBA_altered':False,'guide_RGB_reads':0},
        'criteria':{'mechanical':['exactcommonF02/F04','same1254canvas/pivot','F03diff remains only mappedwindow','all decodedAPNGframes and readbackdurations correct','viewer once stops atF04 and replay restartsF02','old cyclic version unchanged'],
            'temporal_timer_observation':'Warm image browser at1x; record actualperformance timestamps, nominal90/140/65; reportjitter. More than35ms per exposure or60ms total => capture timing insufficient, not art failure',
            'visual':['hand/grip/hilt/blade change atF02→F03 andF03→F04','shared shoulder/body/foot/style jumps separately','three backgrounds and same fixed ground reference','candidateonly changes distinguished from pre-existing motion'],
            'observation_policy':'Astra reviews actual unmarked fullframes and ordered timed-capture images; state if evidence is sequential stills rather than direct real-time motion. Root software trace does not equal human visual acceptance.',
            'optional_visible_features':'Native image blade-root/guard and tip with radius before descriptive metrics; no bone inference or threshold promotion',
            'production_permission':False,'old_unknowns':'R036geometry, arm length, hidden graspaxis, freehand and boots unchanged','owner_acceptance':'NOT_REVIEWED'},
        'budgets':{'image_calls':0,'art_retries':0,'groups':2,'source_pose_phases':3},
        'stops':['Any sourcehash/canvas/pivot mismatch => stop','Any outsidewindow groupdiff => stop implementation','Any unsupported timer capture => retain failedtrace and reportunknown','No edits to parents or new generation to improve a scored clip'],
        'interpretation':'Two common legacy neighbors can reveal shared style or attachment jumps; same acrossgroups does not make them correct. A local candidate cannot become formal eightdirection animation from this threeframe test.'}
    save(BASE/'contracts/trial-v1.json',contract)
    previous=APP/'runtime/git-readback-c774aee6811956cea5195a66796cd6153dce1b34.json'
    assert previous.exists();dest=APP/'evidence/git/readbacks/c774aee6811956cea5195a66796cd6153dce1b34.json';dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists()
    before=sha(previous);previous.rename(dest);assert sha(dest)==before
    save(BASE/'checks/previous-readback-retention.json',{'status':'PREVIOUS_REMOTE_PROOF_RETAINED_BYTE_EXACT','sha256':before,
        'previous_location':'runtime/git-readback-c774aee6811956cea5195a66796cd6153dce1b34.json','location':dest.relative_to(APP).as_posix(),
        'source_fact':'Previousworkingtree cleancheck preceded creation of this untrackedcloseoutreceipt; currentcontinuation foundthe receipt and retainsit in formal evidence for nextcommit.',
        'previous_remote28file_result':'StillPASS;verifiedremotecommit c774aee, no claim changed','source_art_or_parent_changes':0})
    save(BASE/'checks/turn-classification.json',{'previous_turn':'PROGRESS','previous_commit':'c774aee6811956cea5195a66796cd6153dce1b34',
        'evidence':'Actual2newcalls,R036198files,R037105files,method0.26,L044andremote28files verified',
        'unresolved_priority':['Acrossframe grip/hilt/blade continuity undercommontiming','Shared capfringe and style','Unknowngeometry/freehand/boots','New64formalframes notdone'],
        'selected':'Zero-generation common-neighbor temporalcontrast; actualdata determines next repairfactor'})
    print(json.dumps({'status':'R038_CONTRACT_READY','source_copies':len(records),'image_call_budget':0,'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))


if __name__=='__main__':main()
