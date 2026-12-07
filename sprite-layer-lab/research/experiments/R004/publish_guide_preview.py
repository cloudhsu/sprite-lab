from pathlib import Path
import json,hashlib
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent;project=root.parents[2]
def put(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
url=lambda p:'../'+p.relative_to(project).as_posix()
path=project/'viewer/catalog.json';catalog=json.loads(path.read_text(encoding='utf-8'))
assert not any(x['id'].startswith('R004-') for x in catalog['versions'])
put(root/'checks/catalog-before-G3D.json',catalog)
for version in catalog['versions']:
    if version['id'] in ['R002-FP01','R002-FP02']:
        version['status']='OWNER_REJECTED_MOTION';version['note']='使用者否定動作：原上臂未真正抬高，身體固定。圖層、來源、尺度與重組證據保留，不能當揮砍通過。'
        for direction in version['directions'].values():direction['status']='OWNER_REJECTED_MOTION';direction['note']=version['note']
round3=root.parent/'R003';contact=Image.new('RGB',(512*4,560),'#eef2ee');details=[];font=ImageFont.truetype(r'C:\Windows\Fonts\msjh.ttc',20)
for index,key in enumerate(['RAISE','STEP','LUNGE','RECOVER']):
    p=round3/f'attempts/R003-NW-{key}-BODY-A01/raw.png';im=Image.open(p).convert('RGBA');bg=Image.new('RGBA',im.size,'#eef2ee');bg.alpha_composite(im);contact.paste(bg.convert('RGB').resize((512,512),Image.Resampling.LANCZOS),(512*index,0));ImageDraw.Draw(contact).text((512*index+14,526),key+' /2D探索',font=font,fill='#23453b')
    details.append({'image':url(p),'label':key+' 原始身體圖','note':'手工2D姿勢導引生成；沒有共用3D控制，不作3D透視已驗證的證據。'})
contact_path=round3/'body-exploration-contact.png';contact.save(contact_path)
catalog['versions'].append({'id':'R003-2D-EXPLORE','label':'R003 · NW全身姿態／2D探索原圖','status':'REVIEW_REQUIRED','record':url(round3/'00_README.md'),'note':'四張身體原圖保留。方法轉向共同3D姿勢，這批未組成八格完成動作；先比較線稿／色塊基準，勿當3D控制成果。','reference':{'image':url(contact_path),'note':'四個新身體姿態，均保留完整原始圖與提示詞。','details':details},'models':{'orchestrator':'gpt-6-luna（請求值；沿用原session）','tool':'image_gen__imagegen','image_model':None,'note':'底層模型未公開。'},'directions':{'NW':{'status':'REVIEW_REQUIRED','frames':[],'note':'2D身體探索原圖；未完成合成，不填補假動作格。'}}})
labels={'01-RIGHT-BACK':'遠側右臂／劍片段','02-BODY':'身體／空左臂／雙腿','03-RIGHT-FRONT':'近側右臂／劍片段','04-LINES':'幾何輪廓線'}
for base in [root,root/'variants/V02']:
    entry=json.loads((base/'catalog-entry.json').read_text(encoding='utf-8'))
    entry['scene_camera']=url(base/'projection/camera.json')
    for direction in entry['directions'].values():
        for frame in direction['frames']:
            frame['scene_mesh']=url(base/f'model/{frame["id"]}-mesh.json')
            for mode in frame['diagnostics']:
                if mode['id']=='xray':mode['id']='unoccluded'
            for layer in frame['layers']:layer['label']=labels[layer['id']]
    catalog['versions'].append(entry)
path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'versions':len(catalog['versions']),'latest':catalog['versions'][-1]['id'],'views':8,'frames_per_view':8}))
