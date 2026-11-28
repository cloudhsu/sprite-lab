"""Use the existing viewer for both source-controlled three-exposure variants."""
import copy,json
from prepare import BASE,APP,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before)
    assert not any(v['id'].startswith('R044-') for v in catalog['versions'])
    save(BASE/'checks/catalog-before.json',{'path':'viewer/catalog.json','sha256':sha(p),'source_commit':'d7f56eb283aee68f69e678c93c502847c8f0b505','version_count':len(catalog['versions']),'preserved_in_git':True})
    parent=next(v for v in catalog['versions'] if v['id']=='R038-CANDIDATE')
    for group in ['CONTROL','RGB-B']:
        version=copy.deepcopy(parent);version.update(id='R044-'+group,label='R044 · '+('原色基準' if group=='CONTROL' else '袖座99點RGB候選')+'／三格診斷',artifact_kind='DIAGNOSTIC_TEMPORAL_SEQUENCE',status='LOCAL_EDGE_COLOUR_IMPROVEMENT_MOTION_UNKNOWN',record=rel(BASE/'WORKFLOW.md'),models={'orchestrator':'root deterministicprocessing; existing Luna parentart','image_model':None,'note':'本輪0call，未新增模型來源；底層原影像模型UNKNOWN。'})
        direction=version['directions']['SE'];direction.update(status='局部色邊改善／live閃色未知',playback_mode='once',playback_allowed=True,sequence_label='三格一次 · 90／140／65ms／非完整atk01',note='相同F02／F04，只換F03袖座99點RGB；末格停止，重播回跳不當動作。')
        sequence=read(BASE/'sequences'/(group+'.json'));frames=[]
        for row in sequence['frames']:
            f=copy.deepcopy(next(f for f in parent['directions']['SE']['frames'] if f['id']==row['id']))
            recipepath=BASE/'composites'/(group+'.json') if row['id']=='F03' else BASE/'inputs'/(row['id']+'-common.json')
            recipe=read(recipepath)
            f.update(image='../'+row['source'],composition_record=rel(recipepath),duration_ms=row['duration_ms'],primary_label='透明2D診斷候選／非正式採用',diagnostic_only=True,source_only=False,verdict='REVIEW_LOCAL_EDGE_REMAINDER_MOTION_UNKNOWN',note='99點RGB局部改善，alpha與mask外不變；高alpha紫色也可能造成可見色邊。仍有短灰紫帶，未經使用者接受。' if row['id']=='F03' else '共用原鄰格，未修色，原有缺陷與未知保留。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'R044-'+key,'label':label,'image':rel(BASE/name)} for key,label,name in [('source','來源歸層／移開頂層仍有紫帶','diagnostics/source-attribution-8x.png'),('edge','99點RGB三底比較／8倍同窗','previews/edge-pair-8x-teal.png'),('light','淺底殘留灰紫／8倍同窗','previews/edge-pair-8x-light.png'),('sequence','原位三格／兩組同鄰格','previews/ordered-512-teal.png')]],sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/trial-v1.json','contracts/donor-map.json','checks/composition.json','reviews/astra-art.json','sequences/'+group+'.json']])
            frames.append(f)
        direction['frames']=frames;catalog['versions'].append(version)
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    print('R044_TWO_DIAGNOSTIC_VARIANTS_REGISTERED_ON_EXISTING_VIEWER')

if __name__=='__main__':main()
