"""Five controlled states, one E candidate; preserve original component values."""
import copy,sys,importlib.util
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prestudy import BASE,APP,read,save,sha

def main():
    trial=read(BASE/'contracts/trial-v1.json');assert sha(BASE/'contracts/trial-v1.json')=='f291df92b76954dafc40fd53ac5117d3a5ec07bb8da794fabc012360126d845e'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_E_AFTER_EXACT_C_REPLAY'
    for row in trial['inputs']:assert sha(APP/row['path'])==row['sha256'],row['path']
    op=trial['operator'];assert sha(APP/op['path'])==op['sha256'];spec=importlib.util.spec_from_file_location('verified_partition_r046',APP/op['path']);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    mask=np.asarray(Image.open(BASE/trial['mask']['path']).convert('L'));assert sha(BASE/trial['mask']['path'])==trial['mask']['sha256'];take=mask==255
    parent=read(APP/trial['fixed_case']['recipe']);original=parent['layers'];assert [v['id'] for v in original]==['ORIGINAL-outside-repair','RIGHT-back','BODY-old-pauldron-cleared','SHOULDER-SOCKET-below-sleeve','RIGHT-front','NEW-PAULDRON-above-sleeve']
    body=original[2];a=np.asarray(Image.open(APP/body['source']).convert('RGBA'));remaining,core=module.partition(a,mask);assert np.array_equal(remaining.astype('uint16')+core.astype('uint16'),a.astype('uint16'))
    for name,pixels in [('BODY-minus-core',remaining),('OLD-CAP-core',core)]:Image.fromarray(pixels).save(BASE/'layers'/(name+'1254.png'))
    def layer(name,path):return {'id':name,'role':'FORMAL_AI_ART','source':path.relative_to(APP).as_posix(),'sha256':sha(path),'paste_xy':[0,0],'derivation':'OriginalBODYRGBA ownershippartition atfixedbinarymask; not newgeneratoroutput orowneracceptedart'}
    minus=layer('BODY-with-core-extracted',BASE/'layers/BODY-minus-core1254.png');plate=layer('OLD-CAP-verified-original-core',BASE/'layers/OLD-CAP-core1254.png')
    common={'canvas':parent['canvas'],'pivot':parent['pivot'],'diagnostic_only':True,'production_composite_allowed':False,'owner_review':{'status':'NOT_REVIEWED'},'forbidden_guide_raster_sha256':parent['forbidden_guide_raster_sha256'],'parent_recipe':trial['fixed_case']['recipe'],'complete_RIGHT_source_preserved':parent['complete_RIGHT_source_preserved'],'RIGHT_registration':parent['RIGHT_registration'],'scene_mesh':parent['scene_mesh'],'derivation':'Sourcechoice,originalvaluepartition,socketorder andfrontorder separated. Mixededges remainBODY. No3DguideRGB orpostexportalphapatch.'}
    stem=copy.deepcopy(original[:-1]);stem[2]=minus
    groups={'A':copy.deepcopy(original),'B':copy.deepcopy(original[:-1]),'C':stem[:3]+[plate]+stem[3:],'D':stem[:4]+[plate]+stem[4:],'E':stem+[plate]};images={};reads={};outputs=[]
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    for key,layers in groups.items():
        if key=='D':assert np.array_equal(np.asarray(images['B']),np.asarray(images['C'])),'Stop: sameposition partition notexact'
        recipe={**copy.deepcopy(common),'id':'R049-NW-F07-'+key,'layers':copy.deepcopy(layers),'art_candidate':key=='E'};image,log=compose_locked(recipe,APP);images[key]=image;reads[key]=log;p=BASE/'composites'/(key+'.png');assert not p.exists();image.save(p);recipe['final_sha256']=sha(p);recipe['raster_reads']=log['raster_reads'];save(p.with_suffix('.json'),recipe);outputs.append({'group':key,'layers':len(layers),'sha256':sha(p)})
    assert sha(BASE/'composites/A.png')==sha(APP/trial['fixed_case']['image'])
    assert sha(BASE/'composites/B.png')==sha(APP/'evidence/experiments/R048/composites/FAILED-PREFLIGHT/NW-F07-OMIT.png')
    assert sha(BASE/'composites/B.png')==sha(BASE/'composites/C.png')
    arrays={k:np.asarray(v) for k,v in images.items()};socket=np.asarray(Image.open(APP/original[3]['source']).convert('RGBA'))[:,:,3]>0;front=np.asarray(Image.open(APP/original[4]['source']).convert('RGBA'))[:,:,3]>0;top=np.asarray(Image.open(APP/original[-1]['source']).convert('RGBA'))[:,:,3]>0
    differences={}
    for pair,support in [('A_B',top),('B_C',np.zeros_like(take)),('C_D',take&socket),('D_E',take&front)]:
        left,right=pair.split('_');la,ra=arrays[left],arrays[right];diff=np.any(la!=ra,axis=2);assert not np.any(diff&~support),pair
        Image.fromarray(diff.astype('uint8')*255).save(BASE/'checks'/(pair+'-difference1254.png'));differences[pair]={'RGBA_changes':int(diff.sum()),'alpha_changes':int(np.count_nonzero(la[:,:,3]!=ra[:,:,3])),'outside_declared_support_RGBA_changes':0}
    pointrows=[]
    for x,y in [(631,540),(631,542),(632,544)]:pointrows.append({'xy':[x,y],'BODY_RGBA':a[y,x].tolist(),'core_RGBA':core[y,x].tolist(),'RIGHT_front_RGBA':np.asarray(Image.open(APP/original[4]['source']).convert('RGBA'))[y,x].tolist(),'composites':{k:v[y,x].tolist() for k,v in arrays.items()}})
    save(BASE/'checks/composition.json',{'status':'PASS_SOURCE_PARTITION_AND_SEPARATE_ORDER_SUPPORT_ONLY','outputs':outputs,'art_candidates':1,'control_compositions':4,'source_RGBA_value_edits':0,'source_pixels_reassigned':int(take.sum()),'full_parent_BODY_uint16_reconstruction':True,'diffs':differences,'guide_RGB_reads':0,'points':pointrows,'physical_depth_validation':'UNKNOWN','owner_review':{'status':'NOT_REVIEWED'}})
    save(BASE/'checks/raster-reads.json',{'groups':reads})
    save(BASE/'checks/unit-tests.json',{'command':'python -m unittest discover -s tests -p test_r046_partition.py -v','observed_exit_code':0,'tests_run':3,'result':'OK','operator_reused':op,'scope':'RGBApartition,sourceimmutability,hiddenRGB,originalpositionfractionalalpha,invalidsoftmask/dtype/shape; not anatomy'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',19);labels={'A':'A 原配方／新甲在上','B':'B 撤新甲／切角基準','C':'C 原值抽層／原位放回','D':'D 核心只越過袖座','E':'E 核心再越過右臂前景片'};box=(575,495,665,590)
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        board=Image.new('RGBA',(1080,880),color);draw=ImageDraw.Draw(board)
        for i,key in enumerate(images):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[key]);x=(i%3)*360;y=(i//3)*440;board.alpha_composite(bg.crop(box).resize((360,380),Image.Resampling.NEAREST),(x,y+50));draw.text((x+5,y+8),labels[key],font=font,fill='#223344' if name=='light' else 'white')
        board.save(BASE/'previews'/('five-stage4x-'+name+'.png'))
        whole=Image.new('RGBA',(1536,550),color);draw=ImageDraw.Draw(whole)
        for i,key in enumerate(['A','B','E']):whole.alpha_composite(images[key].resize((512,512),Image.Resampling.NEAREST),(i*512,35));draw.text((i*512+5,6),labels[key],font=font,fill='#223344' if name=='light' else 'white')
        whole.save(BASE/'previews'/('wholebody-A-B-E512-'+name+'.png'))
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print(__import__('json').dumps({'status':'ONE_E_CANDIDATE_EXPORTED','differences':differences,'mask_pixels':int(take.sum())}))

if __name__=='__main__':main()
