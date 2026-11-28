"""Register the five one-cell states in the existing viewer, without animation."""
import copy,json
from prestudy import BASE,APP,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';cat=read(p);assert not any(v['id'].startswith('R049-') for v in cat['versions']);parent=next(v for v in cat['versions'] if v['id']=='R016-V002');original=next(v for v in parent['directions']['NW']['frames'] if v['id']=='F07')
    save(BASE/'checks/catalog-before.json',{'sha256':sha(p),'source_commit':'f7fed927d49937305f68b0363c17cc5e7ee9346d','preserved_in_git':True})
    labels={'A':'原新甲合成','B':'撤新甲基準','C':'原位抽層重播','D':'核心只越袖座','E':'核心再越右臂前景片'}
    for key,label in labels.items():
        rp=BASE/'composites'/(key+'.json');recipe=read(rp);f=copy.deepcopy(original);f.update(image=rel(rp.with_suffix('.png')),composition_record=rel(rp),diagnostic_only=True,source_only=False,primary_label='R049 '+key+'／'+label,verdict='REVIEW_SINGLE_CELL_ORDER_ONLY',note='856點原值核心；來源RGBA、位置不改。C→D袖座、D→E右臂前景片分開。這是單格對照，作者尚未驗收，沒有NW完整動畫。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'five-'+name,'label':'五組對照／'+name+'底','image':rel(BASE/'previews'/('five-stage4x-'+name+'.png'))} for name in ['light','navy','teal']]+[{'id':'whole','label':'A/B/E原畫布512全身','image':rel(BASE/'previews/wholebody-A-B-E512-teal.png')},{'id':'core','label':'原BODY、二值遮罩、原值核心','image':rel(BASE/'previews/verified-core4x.png')}],sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/trial-v1.json','prestudy/source-trace.json','checks/composition.json','reviews/astra-art.json']])
        cat['versions'].append({'id':'R049-'+key,'label':'R049 · NW/F07 '+key+' '+label,'artifact_kind':'SINGLE_CELL_SOURCE_ORDER_DIAGNOSTIC','status':'LOCAL_CORE_ORDER_CANDIDATE' if key=='E' else 'CONTROL_NOT_EXTRA_ART_CANDIDATE','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'image_model':None,'note':'0新模型呼叫；原來源模型資訊未公開。'},'directions':{'NW':{'status':'單格層序對照／非完整方向採用','playback_allowed':False,'playback_mode':'once','sequence_label':'單格，禁止連播；作者尚未驗收','frames':[f]}}})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R049_FIVE_SINGLE_CELL_STATES_REGISTERED')

if __name__=='__main__':main()
