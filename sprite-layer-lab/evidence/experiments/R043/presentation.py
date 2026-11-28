"""Show real source or applied candidate without pretending unmade animation exists."""
from pathlib import Path
import copy,hashlib,importlib.util,json
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:'../'+p.relative_to(APP).as_posix()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    raw=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01/raw.png';assert read(BASE/'checks/CANDIDATE-full-artifact-path.json')['raw_sha256']==sha(raw)
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20);native=Image.open(raw).convert('RGBA')
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        bg=Image.new('RGBA',native.size,color);bg.alpha_composite(native);bg.save(BASE/'previews'/('raw-native-'+name+'.png'))
    p=APP/'viewer/catalog.json';before=p.read_bytes();catalog=json.loads(before);assert not any(v['id'].startswith('R043-') for v in catalog['versions']);save(BASE/'checks/catalog-before-R043.json',catalog)
    candidate=BASE/'composites/F02-CANDIDATE.png';applied=candidate.exists()
    if applied:
        (BASE/'sequences').mkdir();spec=importlib.util.spec_from_file_location('r038_apng_r042',BASE.parent/'R038/build_clips.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.BASE=BASE
        originals=[Image.open(BASE/'inputs'/n).convert('RGBA') for n in ['F02-original1254.png','F03-current-final1254.png','F04-original1254.png']];clips=[]
        images={'CONTROL':originals,'CANDIDATE':[Image.open(candidate).convert('RGBA'),*originals[1:]]}
        for group,frames in images.items():clips.append(m.apng(BASE/'previews'/(group+'-three-once.apng'),frames,[90,140,65]))
        save(BASE/'checks/diagnostic-clips.json',{'status':'PASS_EXACT_DECODE_AND_TIMING','files':clips,'groups':2,'logical_exposures':6,'durations_ms':[90,140,65],'new_eightframe_animations':0,'review_modality':'Orderedstills separate fromdirect1xperception'})
        for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
            board=Image.new('RGBA',(1560,1180),color);d=ImageDraw.Draw(board)
            for j,(group,frames) in enumerate(images.items()):
                d.text((12,j*590+12),group+'／共同F03B和F04',font=font,fill='#173e44' if label=='light' else 'white')
                for i,im in enumerate(frames):board.alpha_composite(im.resize((512,512),Image.Resampling.NEAREST),(i*520,j*590+60))
            board.save(BASE/'previews'/('ordered-three-'+label+'.png'));bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images['CANDIDATE'][0]);bg.save(BASE/'previews'/('candidate-native-'+label+'.png'))
        crop=(510,315,625,555);pair=Image.new('RGBA',(760,840),'#007f7f');d=ImageDraw.Draw(pair)
        for i,(title,im) in enumerate([('原刀身',originals[0]),('完整可見刀刃候選',images['CANDIDATE'][0])]):
            bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);pair.alpha_composite(bg.crop(crop).resize((345,720),Image.Resampling.NEAREST),(20+i*380,70));d.text((20+i*380,20),title,font=font,fill='white')
        pair.save(BASE/'previews/blade-full-replacement-pair.png')
        original=next(v for v in catalog['versions'] if v['id']=='R016-V002')
        for group in ['CONTROL','CANDIDATE']:
            imagepaths=[BASE/'inputs/F02-original1254.png' if group=='CONTROL' else candidate,BASE/'inputs/F03-current-final1254.png',BASE/'inputs/F04-original1254.png'];recipepaths=[BASE/'inputs/F02-current-recipe.snapshot.json' if group=='CONTROL' else BASE/'composites/F02-CANDIDATE.json',BASE.parent/'R038/inputs/F03-CANDIDATE.json',BASE.parent/'R038/inputs/F04-common.json'];frames=[];exposures=[]
            for index,(fid,duration,image,recipepath) in enumerate(zip(['F02','F03','F04'],[90,140,65],imagepaths,recipepaths)):
                f=copy.deepcopy(next(v for v in original['directions']['SE']['frames'] if v['id']==fid));recipe=read(recipepath);f.update(image=rel(image),duration_ms=duration,composition_record=rel(recipepath),diagnostic_only=True,source_only=False,verdict='BLADE_REVIEW_PENDING' if group=='CANDIDATE' and fid=='F02' else 'SHARED_ORIGINAL_SOURCE_UNKNOWN',primary_label='整刃三格診斷／非正式成果',note='F02可見刀刃外緣及材質共同替換；原護手3px接縫保留，未知不當美術通過。',layers=[{'id':x['id'],'label':x['id']+'／實際合成層','image':'../'+x['source'],'sha256':x['sha256']} for x in recipe['layers']],diagnostics=[{'id':'R043-'+key,'label':title,'image':rel(BASE/'previews'/name)} for key,title,name in [('pair','原刀身／整刃回貼對照','blade-full-replacement-pair.png'),('cleared','清除舊刀／原BODY還原','CLEARED-clearance-reading.png'),('slot','事前允許區／原接縫保留','SLOT-clearance-reading.png'),('strip','共同後格三格對照','ordered-three-light.png'),('dark','三格對照／深底','ordered-three-navy.png')]],sources=[{'label':n,'path':rel(BASE/n)} for n in ['contracts/trial-v1.json','contracts/interpretation-v2.json','checks/raw-source-report.json','checks/application.json','inputs/F02-complete-RIGHT1254.png','layers/CANDIDATE-full-blade-canonical1254.png','previews/'+group+'-three-once.apng','WORKFLOW.md','STATISTICS.md']]);frames.append(f);exposures.append({'id':fid,'source':image.relative_to(APP).as_posix(),'sha256':sha(image),'duration_ms':duration})
            save(BASE/'sequences'/(group+'.json'),{'id':'R043-'+group,'kind':'FULL_VISIBLE_BLADE_THREE_EXPOSURE_DIAGNOSTIC','frames':exposures,'canvas':[1254,1254],'pivot':[627.,959.7679596858778],'playback_mode':'once','total_duration_ms':295,'new_formal_frames':0,'owner_acceptance':'NOT_REVIEWED'})
            catalog['versions'].append({'id':'R043-'+group,'label':'R043 · '+group+'整刃替換／三格診斷','artifact_kind':'DIAGNOSTIC_TEMPORAL_SEQUENCE','status':'BLADE_REVIEW_PENDING','review_ready':False,'owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'models':{'orchestrator':'Existing Luna observed gpt-6-luna','tool':'image_gen__imagegen','image_model':None,'note':'本輪1call，精確影像模型未暴露。'},'directions':{'SE':{'status':'整刃診斷待審／非正式採用','playback_mode':'once','playback_allowed':True,'sequence_label':'三格90/140/65ms單次／只改F02刀刃','frames':frames}}})
    else:
        f={'id':'F02','image':rel(raw),'duration_ms':90,'source_only':True,'diagnostic_only':True,'primary_label':'未採用完整刀刃原圖／尚未合成','phase':'來源格式／範圍或位置未通過','verdict':'SOURCE_NOT_APPLIED','note':'原圖完整保留；沒有用遮罩剪掉越界部位強行合成。','layers':[{'id':'RAW-BLADE','label':'完整模型原圖／未套用','image':rel(raw),'sha256':sha(raw)}],'diagnostics':[{'id':'R043-'+key,'label':title,'image':rel(BASE/'previews'/name)} for key,title,name in [('cleared','清底診斷／原BODY還原','CLEARED-clearance-reading.png'),('slot','事前允許區','SLOT-clearance-reading.png')]],'sources':[{'label':n,'path':rel(BASE/n)} for n in ['contracts/trial-v1.json','checks/raw-source-report.json','WORKFLOW.md','STATISTICS.md']]}
        catalog['versions'].append({'id':'R043-SOURCE','label':'R043 · 整刃來源未採用／原圖保留','artifact_kind':'DIAGNOSTIC_SOURCE_ONLY','status':'SOURCE_NOT_APPLIED','owner_acceptance':'NOT_REVIEWED','record':rel(BASE/'WORKFLOW.md'),'directions':{'SE':{'status':'來源未通過／無新合成','playback_allowed':False,'frames':[f]}}})
    p.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+'\n').replace('\n','\r\n').encode());print(json.dumps({'status':'R043_ACTUAL_ARTIFACTS_REGISTERED','applied':applied,'new_eightframe_animations':0}))
if __name__=='__main__':main()
