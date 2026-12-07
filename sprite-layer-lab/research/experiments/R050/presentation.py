"""Two complete NW versions in the existing viewer; preserve original64."""
import copy,json
from prepare import BASE,APP,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';cat=read(p);assert not any(v['id'].startswith('R050-') for v in cat['versions']);parent=next(v for v in cat['versions'] if v['id']=='R016-V002')
    save(BASE/'checks/catalog-before.json',{'sha256':sha(p),'source_commit':'f7fed927d49937305f68b0363c17cc5e7ee9346d','includes_uncommitted_root_R049_registered_views':True})
    for group in ['CONTROL','POLICY']:
        sequence=read(BASE/'sequences'/(group+'.json'));frames=[]
        for row in sequence['frames']:
            key=row['id'];f=copy.deepcopy(next(v for v in parent['directions']['NW']['frames'] if v['id']==key));rp=APP/row['recipe'];recipe=read(rp)
            f.update(image='../'+row['source'],composition_record=rel(rp),duration_ms=row['duration_ms'],diagnostic_only=True,source_only=False,primary_label='NW八格原新甲對照' if group=='CONTROL' else 'NW八格條件來源政策／作者尚未驗收',verdict='REVIEW_NW_COMPLETE_SOURCE_POLICY_WITH_LIMITS',note='各相位保留原BODY甲；只有F07沿R049E的原值核心疊序，並非全方向固定層數。原紫邊與掌足等未知保留；一倍速觀感待目視，作者尚未驗收。8曝光745ms，F08逐byte回用F01。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'shoulders-early','label':'F01–F04三底對照／原生局部等比顯示','image':rel(BASE/'previews/shoulders-teal-F01-F04.png')},{'id':'shoulders-late','label':'F05–F08／窄甲與F07例外','image':rel(BASE/'previews/shoulders-teal-F05-F08.png')},{'id':'whole','label':'512原畫布與固定地面線','image':rel(BASE/'previews'/('wholebody512-F01-F04.png' if int(key[1:])<=4 else 'wholebody512-F05-F08.png'))},{'id':'difference','label':key+' 實際RGBA差分／非缺陷數','image':rel(BASE/'checks'/(key+'-difference.png'))}],sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','outcome.json','contracts/trial-v1.json','checks/composition.json','checks/animation-export.json','reviews/astra-art.json','sequences/'+group+'.json']]);frames.append(f)
        cat['versions'].append({'id':'R050-'+group,'label':'R050 · NW八格原新甲對照' if group=='CONTROL' else 'R050 · NW八格舊甲政策／F07獨立疊序','artifact_kind':'COMPLETE_DIRECTION_DIAGNOSTIC','status':'NW_SOURCE_POLICY_SUPPORTED_OWNER_NOT_REVIEWED','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'image_model':None,'note':'本輪0模型產圖；沿既有Luna來源，底層圖像模型資訊未公開。'},'directions':{'NW':{'status':'完整八格診斷候選／共同缺陷保留','playback_allowed':True,'playback_mode':'loop','sequence_label':'8曝光 · 745ms · 7不同內容／作者尚未驗收','note':'F08→下輪F01同姿勢180ms為原配置；原有版本不替換。','frames':frames}}})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print('R050_TWO_FULL_NW_VERSIONS_REGISTERED')

if __name__=='__main__':main()
