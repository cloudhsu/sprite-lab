"""One viewer, two three-frame diagnostic sequences, explicit once playback."""
from pathlib import Path
import copy,hashlib,json
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:'../'+p.relative_to(APP).as_posix()


def main():
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before)
    assert not any(v['id'].startswith('R038-') for v in catalog['versions'])
    original=next(v for v in catalog['versions'] if v['id']=='R016-V002')
    timeline=read(BASE/'inputs/timeline-used.snapshot.json');phases={v['id']:v['phase'] for v in timeline['frames']}
    for group in ['CONTROL','CANDIDATE']:
        sequence=read(BASE/'sequences'/(group+'.json'));frames=[]
        for index,row in enumerate(sequence['frames']):
            frame=copy.deepcopy(next(v for v in original['directions']['SE']['frames'] if v['id']==row['id']))
            name='F03-'+group if row['id']=='F03' else row['id']+'-common'
            recipe=read(BASE/'inputs'/(name+'.json'))
            frame.update(image='../'+row['source'],phase=phases[row['id']],duration_ms=row['duration_ms'],
                composition_record=rel(BASE/'inputs'/(name+'.json')),diagnostic_only=True,source_only=False,
                primary_label='三格對照診斷／非正式成果',verdict='TEMPORAL_REVIEW_PENDING',
                note='單次播放90／140／65ms，停在F04；兩組只換F03握持窗，舊定位未知保留。',
                layers=[{'id':part['id'],'label':part['id']+'／診斷引用','image':'../'+part['source'],'sha256':part['sha256']} for part in recipe['layers']],
                diagnostics=[{'id':'R038-'+key,'label':label,'image':rel(BASE/'previews'/file)} for key,label,file in [
                    ('strip','兩組有序逐格／淺底','ordered-fullframes-light.png'),('dark','兩組有序逐格／深底','ordered-fullframes-navy.png'),
                    ('teal','兩組有序逐格／青底','ordered-fullframes-teal.png'),('crop','同一固定上身裁窗／非1x即時判讀','ordered-upperbody-fixed-crop.png')]],
                sources=[{'label':name,'path':rel(BASE/name)} for name in ['contracts/trial-v1.json','contracts/execution-addendum-v1.json','checks/clip-export.json','sequences/'+group+'.json',
                    'previews/'+group+'-native-once.apng','previews/'+group+'-512-once.apng','previews/paired-teal-once.apng','WORKFLOW.md','STATISTICS.md']])
            frames.append(frame)
        catalog['versions'].append({'id':'R038-'+group,'label':'R038 · '+group+'三格單次對照／非完整攻擊','artifact_kind':'DIAGNOSTIC_TEMPORAL_SEQUENCE',
            'status':'TEMPORAL_REVIEW_PENDING','review_ready':False,'owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),
            'models':{'orchestrator':'root exactsource clip export; existing Luna art','image_model':None,'note':'本輪0call，引用原圖；底層image model未公開。'},
            'directions':{'SE':{'status':'TEMPORAL_REVIEW_PENDING','playback_mode':'once','playback_allowed':True,
                'sequence_label':'三格單次對照 · 295ms／非完整atk01','note':'只評F02→F03與F03→F04，末格停止；重播回F02不當自然動作。','frames':frames}}})
    with (BASE/'checks/catalog-before-R038.json').open('xb') as stream:stream.write(before)
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    print('R038_TWO_ONCE_THREE_FRAME_DIAGNOSTICS_REGISTERED')


if __name__=='__main__':main()
