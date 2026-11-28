"""Bind the additional review correction without rewriting earlier amendments."""
import json
from prepare import BASE,APP,read,save,sha

def main():
    p=APP/'viewer/app.js';s=p.read_text('utf8');old='未公開／尚未確認';assert s.count(old)==1;p.write_bytes(s.replace(old,'工具回傳未提供／尚未確認').replace('\n','\r\n').encode())
    p=APP/'viewer/index.html';p.write_bytes(p.read_text('utf8').replace('\n','\r\n').encode())
    p=BASE/'presentation.py';s=p.read_text('utf8');old="('INTEGRATED','R051-INTEGRATED',False),('INTEGRATED','R051-INTEGRATED-LOOP',True)";new="('INTEGRATED','R051-INTEGRATED-LOOP',True),('INTEGRATED','R051-INTEGRATED',False)";assert old in s;s=s.replace(old,new).replace('底層影像模型未公開。','來源產圖的工具回傳未提供底層影像模型名稱；R051沒有新產圖呼叫。');p.write_bytes(s.encode())
    p=APP/'viewer/catalog.json';cat=read(p);selected=[v for v in cat['versions'] if v['id'].startswith('R051-')];assert len(selected)==3
    for v in selected:v['models']['note']='NE沿R047、NW沿R050，其餘六向保留R016；來源產圖的工具回傳未提供底層影像模型名稱，R051沒有新產圖呼叫。'
    cat['versions']=[v for v in cat['versions'] if not v['id'].startswith('R051-')]+sorted(selected,key=lambda v:['R051-CONTROL','R051-INTEGRATED-LOOP','R051-INTEGRATED'].index(v['id']));p.write_bytes((json.dumps(cat,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode())
    previous=read(BASE/'contracts/AD002-ground-current-frame.json');assert sha(BASE/'inputs/motion-reference-AD002.js')==previous['new_current_JS_sha256']
    save(BASE/'contracts/AD004-current-without-base.json',{'id':'R051-AD004-CURRENT-VALID-WITHOUT-BASE','status':'APPENDED_READSIDE_BOUNDARY_AND_LABEL_CLARIFICATION','parent_AD002_sha256':sha(BASE/'contracts/AD002-ground-current-frame.json'),'before_JS_copy':'inputs/motion-reference-AD002.js','before_JS_sha256':sha(BASE/'inputs/motion-reference-AD002.js'),'before_index_copy':'inputs/viewer-index-AD002.html','before_index_sha256':sha(BASE/'inputs/viewer-index-AD002.html'),'before_app_copy':'inputs/viewer-app-before.js','before_app_sha256':sha(BASE/'inputs/viewer-app-before.js'),'new_current_JS_sha256':sha(APP/'viewer/motion-reference.js'),'new_current_index_sha256':sha(APP/'viewer/index.html'),'new_current_app_sha256':sha(APP/'viewer/app.js'),'changes':['Validcurrentline/pivot survivesmissingor incompatiblefirstrecipe; firstcross/deltaomitted','JS/appURLvR051.2 andaccurate modelnotprovided wording','LatestnohashdefaultR051-INTEGRATEDonce; diagnosticloop distinct, metadataorderonly'],'source_art_changed':False,'required_checks':['Validcurrentwithmissingbaseline','Differentfirstcanvasnostretch','Missingcurrenthidesoverlay','Allpriorvalid/invalidgroundandcamera cases','CacheenabledR051.2/readback/once-loop/defaultmode']})
    save(BASE/'checks/AD004-command-quoting-error.json',{'status':'COMMAND_NOT_EXECUTED','cause':'PowerShell rejected a complex inline Python command before launching it; no sourcebinding or metadata mutations ran from that command.','already_applied_before_error':'Separate apply_patch JS/index edits remained forreview','correction':'Use this savedPython script for structured strings; no image/regeneration retry','image_calls':0})
    print(json.dumps({'status':'AD004_BOUND','new_JS_sha256':sha(APP/'viewer/motion-reference.js'),'default_version':cat['versions'][-1]['id']}))

if __name__=='__main__':main()
