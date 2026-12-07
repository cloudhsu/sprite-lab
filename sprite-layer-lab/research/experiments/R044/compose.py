"""Run the one registered local RGB contrast and preserve both complete recipes."""
import copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha
from edge_core import transfer
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    contract=read(BASE/'contracts/trial-v1.json')
    assert sha(BASE/'contracts/trial-v1.json')=='1aa504f5bd558f0dd5538373aaf68caa735fb3cf4e4b5d43f1ae326330e03b3d'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_SINGLE_DIAGNOSTIC_CANDIDATE'
    assert read(BASE/'checks/unit-tests.json')['exit_code']==0
    for v in contract['fixed_inputs']:assert sha(APP/v['source'])==sha(APP/v['copy'])==v['sha256'],v['source']
    for v in contract['frozen_operands']:assert sha(BASE/v['path'])==v['sha256'],v['path']
    target=np.asarray(Image.open(BASE/'contracts/target-mask1254.png'))==255
    mapping=np.asarray(read(BASE/'contracts/donor-map.json')['rows'],dtype=np.int32)
    a=np.asarray(Image.open(BASE/'inputs/SOCKET-below-sleeve1254.png').convert('RGBA'))
    b=transfer(a,mapping);diff=np.any(a!=b,axis=2)
    assert np.array_equal(diff,target) and np.array_equal(a[:,:,3],b[:,:,3])
    for x,y in contract['protected_points']:assert not diff[y,x]
    out=BASE/'layers/SOCKET-RGB-B1254.png';assert not out.exists();Image.fromarray(b).save(out)
    old=read(BASE/'inputs/PARENT-recipe.json');images={};recipes={};proof=[]
    for group in ['CONTROL','RGB-B']:
        recipe=copy.deepcopy(old);recipe['id']='R044-'+group
        for layer in recipe['layers']:
            path=BASE/'inputs'/(layer['id']+'1254.png')
            if group=='RGB-B' and layer['id']=='SOCKET-below-sleeve':path=out
            layer.update(source=path.relative_to(APP).as_posix(),sha256=sha(path))
        if group=='RGB-B':recipe['layers'][2]['derivation']='Exact same-cloth RGB transfer, original alpha; R044/contracts/donor-map.json. FORMAL_AI_ART is exporter raster-origin enum, not art acceptance.'
        image,log=compose_locked(recipe,APP);image.save(BASE/'composites'/(group+'.png'));save(BASE/'composites'/(group+'.json'),recipe);save(BASE/'checks'/(group+'-raster-reads.json'),log)
        replay,_=compose_locked(recipe,APP);assert np.array_equal(np.asarray(replay),np.asarray(image))
        images[group]=image;recipes[group]=recipe;proof.append({'group':group,'fresh_canvas':True,'guide_RGB_reads':log['guide_raster_reads'],'replay_pixel_difference':0,'sha256':sha(BASE/'composites'/(group+'.png'))})
    control=np.asarray(images['CONTROL']);candidate=np.asarray(images['RGB-B']);parent=np.asarray(Image.open(BASE/'inputs/PARENT-composite1254.png'))
    assert np.array_equal(parent,control)
    fd=np.any(control!=candidate,axis=2);assert not np.any(fd&~target);assert np.array_equal(control[:,:,3],candidate[:,:,3])
    assert all(recipes['CONTROL']['layers'][i]==recipes['RGB-B']['layers'][i] for i in [0,1,3,4])
    Image.fromarray((fd*255).astype('uint8')).save(BASE/'checks/final-rgb-difference1254.png')
    save(BASE/'checks/composition.json',{'status':'PASS_MECHANICAL_ONLY','case_count':1,'image_calls':0,'control_count':1,'derived_candidate_count':1,'changed_socket_RGB_pixels':int(diff.sum()),'changed_socket_alpha_pixels':0,'changed_final_RGB_pixels':int(fd.sum()),'changed_final_alpha_pixels':0,'outside_mask_layer_or_final_change':0,'other_layers_unchanged':4,'control_parent_RGBA_difference':0,'recipes':proof,'canvas':[1254,1254],'pivot':old['pivot'],'owner_acceptance':'NOT_REVIEWED','geometry_or_anatomy_improvement':'NOT_TESTED_UNCHANGED'})
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18);box=(514,580,574,614)
    for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        cropboard=Image.new('RGB',(1000,340),color);fullboard=Image.new('RGB',(1040,570),color)
        for i,group in enumerate(['CONTROL','RGB-B']):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[group]);bg.save(BASE/'previews'/(group+'-native-'+label+'.png'))
            small=bg.resize((512,512),Image.Resampling.NEAREST);small.save(BASE/'previews'/(group+'-512-'+label+'.png'))
            fullboard.paste(small,(i*520,35));cropboard.paste(bg.crop(box).resize((480,272),Image.Resampling.NEAREST),(i*500,35))
            for board in [fullboard,cropboard]:ImageDraw.Draw(board).text((i*(520 if board is fullboard else 500)+8,8),group+'：只改袖座99像素RGB' if i else 'CONTROL：原圖層',font=font,fill='#223344' if label=='light' else 'white')
        cropboard.save(BASE/'previews'/('edge-pair-8x-'+label+'.png'));fullboard.save(BASE/'previews'/('fullbody-pair-512-'+label+'.png'))
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print('R044_ONE_CANDIDATE_CREATED; alpha0diff; finalchanged='+str(int(fd.sum())))

if __name__=='__main__':main()
