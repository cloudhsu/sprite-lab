"""Replay from the original sources, independently verify alpha union, and freeze."""
from datetime import datetime,timezone
from fractions import Fraction
import shutil,sys,json
import numpy as np
from PIL import Image
from register import BASE,APP,read,save,sha
from partition_core import partition
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    assert not (BASE/'checkpoints/C001').exists()
    assert read(BASE/'checks/unit-tests.json')['exit_code']==0 and read(BASE/'checks/viewer-browser.json')['status']=='PASS'
    contract=read(BASE/'contracts/trial-v1.json')
    for v in contract['inputs']:
        if 'copy' in v:assert sha(BASE/v['copy'])==v['sha256']
        if v['path']!='METHOD.md':assert sha(APP/v['path'])==v['sha256'],v['path']
    assert sha(APP/'METHOD.md')==sha(BASE/'inputs/METHOD-after-0.32.md')
    root=APP/'runtime/REPLAY-R046';assert not root.exists();root.mkdir()
    old=read(APP/contract['baseline_recipe']);source=np.asarray(Image.open(APP/old['layers'][2]['source']).convert('RGBA'));mask=np.asarray(Image.open(BASE/contract['mask']['path']).convert('L'))
    remaining,core=partition(source,mask);outputs=[]
    for name,a in [('BODY-minus-verified-cap-core1254.png',remaining),('CAP-verified-original-core1254.png',core)]:
        p=root/name;Image.fromarray(a).save(p);assert sha(p)==sha(BASE/'layers'/name);outputs.append({'path':'layers/'+name,'byte_exact':True})
    for key in ['A','B','C','D']:
        recipe=read(BASE/'composites'/(key+'.json'));im,log=compose_locked(recipe,APP);p=root/(key+'.png');im.save(p);assert sha(p)==recipe['final_sha256']==sha(BASE/'composites'/p.name);assert log['raster_reads']==recipe['raster_reads'];outputs.append({'path':'composites/'+p.name,'byte_exact':True})
    for key in ['A','D']:
        seq=read(BASE/'sequences'/(key+'.json'));frames=[]
        for row in seq['frames']:assert sha(APP/row['source'])==row['sha256'];frames.append(Image.open(APP/row['source']).convert('RGBA'))
        for scale in [1254,512]:
            ims=[f.resize((scale,scale),Image.Resampling.NEAREST) for f in frames];p=root/(key+'-'+str(scale)+'-once.apng');ims[0].save(p,format='PNG',save_all=True,append_images=ims[1:],duration=[90,140,65],loop=1,disposal=0,blend=0);assert sha(p)==sha(BASE/'previews'/p.name);outputs.append({'path':'previews/'+p.name,'byte_exact':True})
    alpha=read(BASE/'checks/alpha-order-rounding.json');assert alpha['affected_pixels']==1
    point=alpha['rows'][0];x,y=point['xy'];expected={}
    for key in ['C','D']:
        recipe=read(BASE/'composites'/(key+'.json'));union=Fraction(1)
        for row in recipe['layers']:
            a=int(np.asarray(Image.open(APP/row['source']).convert('RGBA'))[y,x,3]);union*=Fraction(255-a,255)
        expected[key]=255*(1-union);assert [expected[key].numerator,expected[key].denominator]==point['groups'][key]['exact_union_alpha_fraction']
    assert expected['C']==expected['D']==Fraction(73283,289)
    parents=[]
    for name,count in [('R044',117),('R045',44)]:
        base=BASE.parent/name;p=base/'checkpoints/C001/inventory.json';v=read(p);assert len(v['files'])==count
        for row in v['files']:assert sha(base/row['path'])==row['sha256'],(name,row['path'])
        parents.append({'round':name,'files':count,'inventory_sha256':sha(p)})
    save(BASE/'checks/replay.json',{'status':'PASS_SOURCE_BYTE_REPLAY_AND_EXACT_ALPHA_CHECK','outputs':outputs,'byte_equal_output_files':10,'distinct_replayed_content_hashes':len({sha(root/row['path'].split('/')[-1]) for row in outputs}),'exact_alpha_fraction':[73283,289],'parents_preserved':parents,'hold_byte_equal':sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json'),'no_raw_model_generation':True})
    shutil.copyfile(APP.parent/'tests/test_r046_partition.py',BASE/'checks/test_r046_partition.py.snapshot')
    from record_workflow_step import record_event
    prefix='evidence/experiments/R046/'
    record_event(APP,{'event_id':'R046-S05-ARCHIVE','round_id':'R046','actor':'root+existingAstra','action':'atk01','direction':'NE','frame':'CLIP','stage':'archive','archive_scope':'TRIAL','execution':'DONE','verdict':'REVIEW','operation':'單格核心拆層可重播；跨格紋飾不一致，原NE動畫不替換','reason':'保存局部改善與序列暫緩兩種結果；一倍速感知與owner接受仍未知','inputs':[prefix+'contracts/trial-v1.json'],'outputs':[prefix+'outcome.json',prefix+'checks/replay.json',prefix+'WORKFLOW.md'],'checks':[{'name':'source_replay','verdict':'PASS','source':prefix+'checks/replay.json'},{'name':'temporal_design','verdict':'FAIL','source':prefix+'reviews/astra-art.json'}]})
    from build_stage_board import build;build(APP)
    cp=BASE/'checkpoints/C001';cp.mkdir(parents=True);files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(BASE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and 'checkpoints' not in p.relative_to(BASE).parts]
    save(cp/'inventory.json',{'id':'R046-C001','status':'FROZEN_LOCAL_CORE_DECOMPOSITION_SEQUENCE_DESIGN_HELD','recorded_at_utc':datetime.now(timezone.utc).isoformat(),'method_used':'0.31','method_after':'0.32','image_calls':0,'candidate_frames':1,'owner_acceptance':'NOT_REVIEWED','files':files,'corrections':'Append amendments; preserve frozen bytes'})
    print(json.dumps({'status':'FROZEN','source_files':len(files),'inventory_sha256':sha(cp/'inventory.json'),'source_byte_replay_files':10}))

if __name__=='__main__':main()
