"""Source diagnostics in the one existing viewer; nonadjacent frames never play."""
import copy,json
from prepare import BASE,APP,DIRS,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';cat=read(p);assert not any(v['id'].startswith('R048-') for v in cat['versions'])
    save(BASE/'checks/catalog-before.json',{'sha256':sha(p),'source_commit':'7b2986a13850eba297eec99e0e2cb774ca4852a2','preserved_in_git':True})
    parent=next(v for v in cat['versions'] if v['id']=='R016-V002');rep=read(BASE/'checks/representative.json')
    def frame(d,key,image,recipe_path,diagnostics):
        f=copy.deepcopy(next(v for v in parent['directions'][d]['frames'] if v['id']==key));recipe=read(recipe_path)
        f.update(image=rel(image),composition_record=rel(recipe_path),diagnostic_only=True,source_only=False,primary_label='來源診斷／未採用的人物成果',verdict='REVIEW_SOURCE_DEPENDENCE_NOT_ART_ACCEPTANCE',note='只看部件來源與完整疊序；原像素、位置及存留層順序保留。作者尚未驗收。一倍速品質未知；非連續格位禁止連播。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=diagnostics,sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','checks/representative.json','reviews/astra-final.json']]);return f
    for group in ['CONTROL','OMIT']:
        directions={}
        for d in DIRS:
            frames=[]
            for row in [v for v in rep['rows'] if v['direction']==d]:
                if group=='OMIT' and not row['applicable']:continue
                key=d+'-'+row['frame'];output=BASE/'composites/REPRESENTATIVE'/(key+'-'+group+'.png');rp=output.with_suffix('.json')
                diag=[{'id':'R048-sources','label':d+' 兩相位／原圖、撤甲、BODY、新甲','image':rel(BASE/'diagnostics'/(d+'-F03-F05-source-dependence.png'))}]
                frames.append(frame(d,row['frame'],output,rp,diag))
            directions[d]={'status':'四格代表之一：無指定新甲，不適用撤層；保留持劍臂' if not frames else '來源對照，尚非美術候選','playback_allowed':False,'playback_mode':'once','sequence_label':'F03與F05非連續：禁止連播','note':'W/SW沒有獨立新甲，撤層版本保留空清單，並非生成失敗。','frames':frames}
        cat['versions'].append({'id':'R048-'+group,'label':'R048 · 八向代表格原合成' if group=='CONTROL' else 'R048 · 指定撤甲診斷／W-SW不適用','artifact_kind':'SOURCE_DEPENDENCE_DIAGNOSTIC','status':'DIAGNOSTIC_ONLY_OWNER_NOT_REVIEWED','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'image_model':None,'note':'0新產圖；沿用既有原始人物層，底層模型未公開。'},'directions':directions})
    folder=BASE/'composites/FAILED-PREFLIGHT';im=folder/'NW-F07-OMIT.png'
    diagnostics=[{'id':'original','label':'原完整合成：頂甲遮住問題','image':rel(folder/'NW-F07-CONTROL.png')}]+[{'id':'prefix-'+n,'label':'F07完整疊序／'+n+'底','image':rel(BASE/'diagnostics'/('NW-F07-failed-prefix-'+n+'.png'))} for n in ['light','navy','teal']]
    f=frame('NW','F07',im,im.with_suffix('.json'),diagnostics);f['primary_label']='NW/F07撤甲失敗診斷／不是新候選';f['verdict']='FAIL_FULL_NW_SOURCE_POLICY_PREFLIGHT';f['note']='前側手臂分片切入舊甲，原新甲將它蓋住；NW八格候選停止。來源沒有編輯。作者尚未驗收。'
    cat['versions'].append({'id':'R048-NW-PREFLIGHT','label':'R048 · NW第7格預審失敗：右臂前景片切甲','artifact_kind':'FAILED_SOURCE_POLICY_PREFLIGHT','status':'HOLD_NW8_SOURCE_POLICY','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'image_model':None,'note':'0新產圖；不是已完成NW動畫。'},'directions':{'NW':{'status':'預審失敗：整向候選未輸出','playback_allowed':False,'playback_mode':'once','sequence_label':'單格失敗診斷，禁止連播','frames':[f]}}})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R048_THREE_DIAGNOSTIC_VERSIONS_REGISTERED_NO_ANIMATION')

if __name__=='__main__':main()
