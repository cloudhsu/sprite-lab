"""Add the two complete NE sequences to the existing viewer, without replacing originals."""
import copy,json
from prepare import BASE,APP,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';cat=read(p);assert not any(v['id'].startswith('R047-') for v in cat['versions'])
    save(BASE/'checks/catalog-before.json',{'path':'viewer/catalog.json','sha256':sha(p),'source_commit':'04c84ee8335db2716ebb23c68cd85e4855b0ab3f','preserved_in_git':True})
    parent=next(v for v in cat['versions'] if v['id']=='R016-V002')
    for group in ['CONTROL','SINGLE-SOURCE']:
        seq=read(BASE/'sequences'/(group+'.json'));frames=[]
        for row in seq['frames']:
            key=row['id'];f=copy.deepcopy(next(f for f in parent['directions']['NE']['frames'] if f['id']==key));rp=APP/row['recipe'];recipe=read(rp)
            f.update(image='../'+row['source'],composition_record=rel(rp),duration_ms=row['duration_ms'],diagnostic_only=True,source_only=False,primary_label='NE完整八格／原版診斷' if group=='CONTROL' else 'NE完整八格／單來源候選，未接受',verdict='REVIEW_NE_CAP_SOURCE_POLICY_WITH_LIMITS',note='各相位自己的原BODY甲；原來源RGBA和座標不動，撤層後成品alpha可以改變。原紫邊、掌足等限制保留，live一倍速感知與作者接受未知。F08逐byte重用F01；745ms原節奏。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'R047-shoulders','label':'F01–F04三底來源政策對照／局部3倍','image':rel(BASE/'previews/shoulders-teal-F01-F04.png')},{'id':'R047-late','label':'F05–F08：窄甲與回收／局部3倍','image':rel(BASE/'previews/shoulders-teal-F05-F08.png')},{'id':'R047-whole','label':'原畫布512全身與固定地面線','image':rel(BASE/'previews'/('wholebody-512-F01-F04.png' if int(key[1:])<=4 else 'wholebody-512-F05-F08.png'))},{'id':'R047-diff','label':key+' 實際RGBA差分／非人眼缺陷數','image':rel(BASE/'checks'/('difference-'+key+'.png'))}],sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/trial-v1.json','checks/composition.json','checks/animation-export.json','reviews/astra-art.json','sequences/'+group+'.json']]);frames.append(f)
        cat['versions'].append({'id':'R047-'+group,'label':'R047 · NE八格原雙來源對照' if group=='CONTROL' else 'R047 · NE八格單來源肩甲候選','artifact_kind':'COMPLETE_DIRECTION_DIAGNOSTIC','status':'NE_CAP_SOURCE_CONSISTENCY_SUPPORTED_OWNER_NOT_REVIEWED','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'orchestrator':'root exactsource export; existing Luna art','image_model':None,'note':'本輪0imagecalls；原底層模型未公開。'},'directions':{'NE':{'status':'八格甲緣與可見接合有支持／共同缺陷保留','playback_allowed':True,'playback_mode':'loop','sequence_label':'完整8曝光 · 745ms · F08回用F01／非正式採用','note':'首尾同姿勢合計180ms為原時長；只支援NE本政策，其他方向未套用。','frames':frames}}})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R047_TWO_COMPLETE_NE_DIAGNOSTICS_REGISTERED')

if __name__=='__main__':main()
