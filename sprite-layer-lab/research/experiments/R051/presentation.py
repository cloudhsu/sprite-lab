"""One viewer: original once, integrated once, and explicitly diagnostic loop."""
import copy,json
from prepare import BASE,APP,DIRS,read,save,sha
rel=lambda p:'../'+p.relative_to(APP).as_posix()

def main():
    p=APP/'viewer/catalog.json';cat=read(p);assert not any(v['id'].startswith('R051-') for v in cat['versions']);parent=next(v for v in cat['versions'] if v['id']=='R016-V002');index=read(BASE/'inputs/source-index.json');reference_files={}
    def ref(path,role):
        file=(APP/'viewer'/path).resolve();key=file.relative_to(APP).as_posix();reference_files.setdefault(key,{'path':key,'sha256':sha(file),'role':role});return path
    camera=ref(parent['scene_camera'],'Existing eightview3Dcamera metadata, never finalRGBA');camera_data=read((APP/'viewer'/camera).resolve());assert set(DIRS).issubset(camera_data['views'])
    for direction in DIRS:
        ref(parent['directions'][direction]['contact_sheet'],'Originalcontrolcontactsheet')
        for frame in parent['directions'][direction]['frames']:
            for item in frame.get('diagnostics',[]):
                if item['id'] in ['guide','lineart','right-guide','body-source','right-source','right-front-mask']:ref(item['image'],'Historicalreference '+item['id'])
    save(BASE/'contracts/AD003-viewer-reference-links.json',{'status':'APPENDED_REFERENCE_CONSUMER_BINDINGS_ONLY','parent_trial_sha256':sha(BASE/'contracts/trial-v1.json'),'reason':'Retain originalcamera andcolor/lineart/source links inintegratedviewer; earlierselecteddirectioncatalogs lackedcamera/overwrotediagnostics. No pixel/orderselectionchange.','files':list(reference_files.values()),'scope':'View-only metadata/rasterreferences, excluded fromcomposite layerreads; currentlayers andrecipes remain sourceauthority'})
    save(BASE/'checks/catalog-before.json',{'sha256':sha(p),'source_commit':'849f35a0588ca96ae2d9585c63e58909baed4f03','original_R016_preserved':True})
    for group,vid,loop in [('CONTROL','R051-CONTROL',False),('INTEGRATED','R051-INTEGRATED-LOOP',True),('INTEGRATED','R051-INTEGRATED',False)]:
        directions={}
        for direction in DIRS:
            sequence=read(BASE/'sequences'/group/(direction+'.json'));frames=[]
            for row in sequence['frames']:
                key=row['id'];f=copy.deepcopy(next(v for v in parent['directions'][direction]['frames'] if v['id']==key));rp=APP/row['recipe'];recipe=read(rp);decl=next(v for v in index['frames'] if v['direction']==direction and v['id']==key);changed=group=='INTEGRATED' and direction in ['NE','NW'];mode='循環診斷' if loop else '依atk01契約播一次'
                historical=[{'id':'history-'+v['id'],'label':('原版導引／' if v['id'] in ['guide','lineart','right-guide'] else '歷史完整來源／')+v['label'],'image':v['image']} for v in f.get('diagnostics',[]) if v['id'] in ['guide','lineart','right-guide','body-source','right-source','right-front-mask']]
                f.update(image='../'+row['source'],composition_record=rel(rp),duration_ms=row['duration_ms'],motion_reference=copy.deepcopy(decl['motion_reference']),diagnostic_only=True,source_only=False,primary_label=direction+' '+('整合肩甲候選' if changed else '原版保留')+'／作者尚未驗收',verdict='SOURCE_REPLAY_PASS_ART_REVIEW_REQUIRED',note=mode+'；'+('沿既有'+decl['selected_version']+'肩甲政策，其他已知限制保留。' if changed else '人物與原R016逐byte相同，不當新方向改善。')+'固定地面與世界位移責任分開，不能當承重或人體通過。一倍速品質未知，作者尚未驗收。',layers=[{'id':v['id'],'label':v['id'],'image':'../'+v['source'],'sha256':v['sha256']} for v in recipe['layers']],diagnostics=[{'id':'r051-whole','label':'本輪原版／整合有序全身與地面線','image':rel(BASE/'previews'/(direction+'-wholebody512'+('-F01-F04.png' if int(key[1:])<=4 else '-F05-F08.png')))},{'id':'r051-shoulder','label':'本輪原版／整合肩部三底之一','image':rel(BASE/'previews'/(direction+'-shoulders-teal'+('-F01-F04.png' if int(key[1:])<=4 else '-F05-F08.png')))},{'id':'r051-cross','label':'同一相位的八方向／來源狀態分列','image':rel(BASE/'previews'/('eight-directions-'+key+'.png'))},{'id':'r051-diff','label':'對原版RGBA差分／非人眼缺陷數','image':rel(BASE/'checks'/(direction+'-'+key+'-difference.png'))}]+historical,sources=[{'label':n,'path':rel(BASE/n)} for n in ['WORKFLOW.md','STATISTICS.md','ASSESSMENT.md','outcome.json','contracts/trial-v1.json','checks/composition.json','checks/animation-export.json','reviews/art-matrix.json','sequences/'+group+'/'+direction+'.json']]+[{'label':'512 APNG／'+('循環診斷' if loop else '只播一次'),'path':rel(BASE/'previews'/(group+'-'+direction+'-512-'+('diagnostic-loop' if loop else 'once')+'.apng'))}]);frames.append(f)
            directions[direction]={'status':('沿已驗肩甲政策／原其他限制仍在' if group=='INTEGRATED' and direction in ['NE','NW'] else '原版保留／原限制仍待查')+'；作者尚未驗收','playback_allowed':True,'playback_mode':'loop' if loop else 'once','sequence_label':'8曝光／745ms／'+('循環僅供診斷' if loop else '播一次停F08'),'note':'主atk01依動作契約不循環；診斷循環首尾同姿勢180ms。世界位移由引擎管理。作者尚未驗收。','contact_sheet':rel(BASE/'atlases'/(direction+'-native-4x2.png')) if group=='INTEGRATED' else parent['directions'][direction]['contact_sheet'],'frames':frames}
        label='R051 · 八方向原版對照／播一次' if group=='CONTROL' else 'R051 · 八方向條件整合／'+('循環診斷' if loop else '播一次停末格')
        cat['versions'].append({'id':vid,'label':label,'artifact_kind':'EIGHT_DIRECTION_SOURCE_INTEGRATION_DIAGNOSTIC','status':'SOURCE_INTEGRATION_NOT_OWNER_ACCEPTED','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'scene_camera':camera,'models':{'orchestrator':'root deterministic source selection; originalLuna art','tool':'image_gen__imagegen (historical sources only, zero R051 calls)','image_model':None,'note':'NE沿R047、NW沿R050，其餘六向保留R016；來源產圖的工具回傳未提供底層影像模型名稱；R051沒有新產圖呼叫。'},'directions':directions})
    p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print(__import__('json').dumps({'status':'R051_THREE_EIGHT_DIRECTION_VIEW_MODES','composed_groups':2,'loop_view_reuses_same64':True,'reference_files':len(reference_files)}))

if __name__=='__main__':main()
