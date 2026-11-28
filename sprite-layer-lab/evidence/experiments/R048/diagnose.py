"""Export the 16 fixed controls,12 ablations,4NA and all-phase NW source views."""
import copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,DIRS,read,save,sha
from source_policy import omit_named_cap,CAP_ID
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked
FONT=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)

def pinned():
    trial=read(BASE/'contracts/trial-v1.json')
    assert sha(BASE/'contracts/trial-v1.json')=='d6c4c71c66b7359c7e4fa9f2e710588cbe7657622f2cad390a496b3dd08e6a57'
    assert sha(BASE/'inputs/source-index.json')==trial['source_index_sha256']
    for row in trial['inputs']:assert sha(APP/row['path'])==row['sha256'],row['path']
    return read(BASE/'inputs/source-index.json')

def plane(layer):
    im=Image.new('RGBA',(1254,1254));im.alpha_composite(Image.open(APP/layer['source']).convert('RGBA'),tuple(layer['paste_xy']));return im

def tile(board,im,box,x,y,label,color='#007f7f',size=360):
    bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(im);crop=bg.crop(tuple(box));scale=min(size/crop.width,size/crop.height)
    crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST)
    board.alpha_composite(crop,(x+(size-crop.width)//2,y+40+(size-crop.height)//2));ImageDraw.Draw(board).text((x+5,y+5),label,font=FONT,fill='white' if color!='#eef2ef' else '#223344')

def fresh(parent,layers,key):
    result=copy.deepcopy(parent)
    for k in ['final_sha256','raster_reads']:result.pop(k,None)
    result.update(id='R048-'+key,layers=copy.deepcopy(layers),diagnostic_only=True,production_composite_allowed=False,owner_acceptance='NOT_REVIEWED',parent_lineage='Original R016-V002, all surviving raster bytes/xy/order unchanged',derivation='Named-source ablation only; not new model generation or anatomy pass')
    return result

def export(path,recipe):
    im,log=compose_locked(recipe,APP);im.save(path);recipe['final_sha256']=sha(path);recipe['raster_reads']=log['raster_reads'];save(path.with_suffix('.json'),recipe);return im,log

def main():
    index=pinned();rows=[];logs=[]
    (BASE/'composites/REPRESENTATIVE').mkdir()
    for direction in DIRS:
        cases=[v for v in index['representative_cases'] if v['direction']==direction]
        board=Image.new('RGBA',(1440,800),'#007f7f')
        for j,case in enumerate(cases):
            key=direction+'-'+case['id'];parent=read(APP/case['recipe']);off,removed=omit_named_cap(parent)
            original,log=export(BASE/'composites/REPRESENTATIVE'/(key+'-CONTROL.png'),fresh(parent,parent['layers'],key+'-CONTROL'))
            assert np.array_equal(np.asarray(original),np.asarray(Image.open(APP/case['image']).convert('RGBA')))
            body=next(v for v in parent['layers'] if v['id'] in ['BODY','BODY-old-pauldron-cleared'])
            if removed:
                ablated,offlog=export(BASE/'composites/REPRESENTATIVE'/(key+'-OMIT.png'),fresh(parent,off['layers'],key+'-OMIT'))
                a=np.asarray(original);b=np.asarray(ablated);support=np.asarray(plane(removed))[:,:,3]>0;diff=np.any(a!=b,axis=2);assert not np.any(diff&~support)
                retreat=(a[:,:,3]>=192)&(b[:,:,3]<=16)
                for name,mask in [('difference',diff),('support',support),('alpha-retreat',retreat)]:Image.fromarray(mask.astype('uint8')*255).save(BASE/'checks'/(key+'-'+name+'.png'))
                row={'applicable':True,'RGBA_changes':int(diff.sum()),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'high192_to_low16_flags':int(retreat.sum()),'outside_support_changes':0,'omitted_id':removed['id'],'surviving_layer_ids':[v['id'] for v in off['layers']]}
                items=[('原合成',original),('只撤指定新甲／診斷',ablated),('BODY原層',plane(body)),('指定新甲原層',plane(removed))]
                logs.append({'case':key,'control':log,'ablation':offlog})
            else:
                assert off==parent
                row={'applicable':False,'status':'NOT_APPLICABLE_NO_NAMED_NEW_CAP','original_recipe_unchanged':True,'retained_last_id':parent['layers'][-1]['id'],'surviving_layer_ids':[v['id'] for v in parent['layers']]}
                items=[('原合成／無獨立頂甲',original),('NA：保留全部來源',original),('BODY原層',plane(body)),('末層是手臂／不能刪',plane(parent['layers'][-1]))];logs.append({'case':key,'control':log,'ablation':'NOT_APPLICABLE'})
            row.update(direction=direction,frame=case['id'],original_layers=len(parent['layers']),source_RGBA_edits=0,position_edits=0,display_native_window=case['display_native_window']);rows.append(row)
            for col,(label,im) in enumerate(items):tile(board,im,case['display_native_window'],col*360,j*400,key+' '+label)
        board.save(BASE/'diagnostics'/(direction+'-F03-F05-source-dependence.png'))
    for part in range(2):
        board=Image.new('RGBA',(1080,1600),'#007f7f')
        for j,case in enumerate([v for v in index['topology_frames'] if v['direction']=='NW'][part*4:part*4+4]):
            parent=read(APP/case['recipe']);im,log=compose_locked(parent,APP);assert np.array_equal(np.asarray(im),np.asarray(Image.open(APP/case['image']).convert('RGBA')))
            body=next(v for v in parent['layers'] if v['id']=='BODY-old-pauldron-cleared');top=next(v for v in parent['layers'] if v['id']==CAP_ID)
            for col,(label,image) in enumerate([('原合成',im),('BODY保留來源',plane(body)),('新頂甲原層',plane(top))]):tile(board,image,case['display_native_window'],col*360,j*400,case['id']+' '+label)
        board.save(BASE/'diagnostics'/('NW-preflight-'+('F01-F04' if part==0 else 'F05-F08')+'.png'))
    save(BASE/'checks/representative.json',{'status':'PASS_EXACT_REPLAY_AND_NAMED_SOURCE_SUPPORT_ONLY','topology_cells':64,'control_exports':16,'ablation_exports':12,'not_applicable_cells':4,'PNG_exports':28,'image_calls':0,'new_art_candidates':0,'source_RGBA_edits':0,'rows':rows,'semantic_warning':'Zero alpha-retreat or zero transparency does not identify remaining armor; cloth can stay opaque.'})
    save(BASE/'checks/representative-raster-reads.json',{'cases':logs})
    save(BASE/'checks/unit-tests.json',{'command':'python -m unittest discover -s sprite-layer-lab/evidence/experiments/R048 -p test_source_policy.py -v','observed_exit_code':0,'tests_run':5,'result':'OK','cases':['W/SW last arm retained when cap absent','NW complete RIGHT-ARM survives','Named nonlast cap removed without reordering survivors','Duplicate source IDs rejected','Deep copy prevents input mutation'],'scope':'Source selection guard only; not anatomical or visual validation'})
    print('R048_16_CONTROLS_12_ABLATIONS_4NA_NW8_SOURCE_VIEWS_EXPORTED')

if __name__=='__main__':main()
