"""Separate source choice, ownership split and order effects in one fixed frame."""
import copy,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from register import BASE,APP,read,save,sha
from partition_core import partition
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    contract=read(BASE/'contracts/trial-v1.json');assert sha(BASE/'contracts/trial-v1.json')=='67b2fb651f7d1e1718e097b7567f30244aed152149379608456f184a6ad7faae'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_D_AFTER_EXACT_C_REPLAY'
    assert read(BASE/'checks/unit-tests.json')['exit_code']==0
    for v in contract['inputs']:assert sha(APP/v['path'])==v['sha256']
    assert sha(BASE/'partition_core.py')==contract['operator_sha256']
    assert sha(BASE/contract['mask']['path'])==contract['mask']['sha256']
    (BASE/'layers').mkdir();parent=APP/'evidence/experiments/R045';old=read(APP/contract['baseline_recipe']);body=old['layers'][2]
    original=np.asarray(Image.open(APP/body['source']).convert('RGBA'));mask=np.asarray(Image.open(BASE/contract['mask']['path']).convert('L'))
    remaining,core=partition(original,mask)
    Image.fromarray(remaining).save(BASE/'layers/BODY-minus-verified-cap-core1254.png');Image.fromarray(core).save(BASE/'layers/CAP-verified-original-core1254.png')
    prefix={'canvas':old['canvas'],'pivot':old['pivot'],'diagnostic_only':True,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','forbidden_guide_raster_sha256':old['forbidden_guide_raster_sha256'],'parent_source_cells':old['source_cells'],'lineage':{'full_six_layer_parent':'evidence/experiments/R045/composites/CONTROL.json','single_cap_parent':contract['baseline_recipe'],'operation':'OriginalRGBA ownership split; no RGB repaint or alpha multiply. Mixed edge remains BODY.'}}
    active={}
    for key,path in [('A',parent/'composites/CONTROL.json'),('B',parent/'composites/OMIT-TOP-DIAGNOSTIC.json')]:
        rec=read(path);active[key]={**copy.deepcopy(prefix),'id':'R046-'+key,'layers':copy.deepcopy(rec['layers'])}
    newbody=copy.deepcopy(body);p=BASE/'layers/BODY-minus-verified-cap-core1254.png';newbody.update(id='BODY-with-cap-core-extracted',source=p.relative_to(APP).as_posix(),sha256=sha(p))
    p=BASE/'layers/CAP-verified-original-core1254.png';newcap={'id':'CAP-verified-original-metal-core','role':'FORMAL_AI_ART','source':p.relative_to(APP).as_posix(),'sha256':sha(p),'paste_xy':[0,0],'derivation':'Original BODY RGBA at fixed binarymask; not fullcap perimeter. FORMAL_AI_ART is rasterorigin enum, not acceptedart.'}
    shared=copy.deepcopy(old['layers']);shared[2]=newbody
    active['C']={**copy.deepcopy(prefix),'id':'R046-C','layers':shared[:3]+[copy.deepcopy(newcap)]+shared[3:]}
    active['D']={**copy.deepcopy(prefix),'id':'R046-D','layers':shared+[copy.deepcopy(newcap)]}
    images={};reads={};outputs=[]
    for key in ['A','B','C','D']:
        if key=='D':assert np.array_equal(np.asarray(images['B']),np.asarray(images['C'])),'Stop before D: split failed originalposition replay'
        image,log=compose_locked(active[key],APP);images[key]=image;reads[key]=log
        if key=='A':assert np.array_equal(np.asarray(image),np.asarray(Image.open(parent/'composites/CONTROL.png')))
        if key=='B':assert np.array_equal(np.asarray(image),np.asarray(Image.open(parent/'composites/OMIT-TOP-DIAGNOSTIC.png')))
        image.save(BASE/'composites'/(key+'.png'));active[key]['final_sha256']=sha(BASE/'composites'/(key+'.png'));active[key]['raster_reads']=log['raster_reads']
        save(BASE/'composites'/(key+'.json'),active[key]);outputs.append({'group':key,'layers':len(active[key]['layers']),'image_sha256':active[key]['final_sha256'],'guide_RGB_reads':log['guide_raster_reads']})
    arrays={k:np.asarray(v) for k,v in images.items()};bc=np.any(arrays['B']!=arrays['C'],axis=2);cd=np.any(arrays['C']!=arrays['D'],axis=2)
    socket=np.asarray(Image.open(APP/old['layers'][3]['source']).convert('RGBA'))[:,:,3]>0;front=np.asarray(Image.open(APP/old['layers'][4]['source']).convert('RGBA'))[:,:,3]>0;take=mask==255
    assert not bc.any();assert not np.any(cd&~(take&(socket|front)))
    categories={}
    for name,region in [('socket_only',socket&~front),('front_only',front&~socket),('both',socket&front),('neither',~socket&~front)]:categories[name]={'core_pixels_overlapping':int((take&region).sum()),'actual_order_changed_pixels':int((cd&region).sum())}
    Image.fromarray(cd.astype('uint8')*255).save(BASE/'checks/order-difference1254.png')
    save(BASE/'checks/composition.json',{'status':'PASS_SOURCE_PARTITION_AND_ORDER_SUPPORT_ONLY','original_BODY_reconstructed_sum_uint16':True,'source_RGBA_value_edits':0,'source_pixels_reassigned':int(take.sum()),'A_B_source_choice_changed_RGBA':int(np.any(arrays['A']!=arrays['B'],axis=2).sum()),'B_C_ownership_changed_RGBA':int(bc.sum()),'C_D_layer_order_changed_RGBA':int(cd.sum()),'C_D_alpha_changed':int(np.count_nonzero(arrays['C'][:,:,3]!=arrays['D'][:,:,3])),'order_difference_outside_actual_overlap':0,'overlap_categories':categories,'exports':outputs,'new_art_candidates':1,'control_compositions':3,'image_calls':0,'full_cap_perimeter_extracted':False,'owner_acceptance':'NOT_REVIEWED'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20);box=(625,558,725,646)
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        board=Image.new('RGBA',(1200,1156),color);draw=ImageDraw.Draw(board)
        for i,(k,label) in enumerate([('A','A 原六層／雙來源甲'),('B','B 關冗餘新甲／單甲基準'),('C','C 抽原甲核心／仍原層位'),('D','D 同核心移到袖根前／唯一候選')]):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[k]);x=(i%2)*600;y=(i//2)*578;board.alpha_composite(bg.crop(box).resize((600,528),Image.Resampling.NEAREST),(x,y+50));draw.text((x+8,y+8),label,font=font,fill='#223344' if name=='light' else 'white')
        board.save(BASE/'previews'/('four-stage-shoulder6x-'+name+'.png'))
        pair=Image.new('RGBA',(1040,570),color);draw=ImageDraw.Draw(pair)
        for i,k in enumerate(['A','D']):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[k]);pair.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(i*520,35));draw.text((i*520+8,8),'A 原雙甲' if i==0 else 'D 單來源甲核心／未接受',font=font,fill='#223344' if name=='light' else 'white')
        pair.save(BASE/'previews'/('wholebody-A-D512-'+name+'.png'))
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print('R046_CANDIDATE_D_CREATED',str({'A_B':int(np.any(arrays['A']!=arrays['B'],axis=2).sum()),'B_C':int(bc.sum()),'C_D':int(cd.sum()),'overlaps':categories}))

if __name__=='__main__':main()
