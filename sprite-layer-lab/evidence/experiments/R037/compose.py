"""One source-controlled full-body pair; no new pixels from procedural art."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    contract=read(BASE/'contracts/trial-v1.json')
    assert sha(BASE/'contracts/trial-v1.json')=='e5f8f4fb14264118c036b2882d68154ba58481f48a094d58b99cf29db5722fb8'
    assert not (BASE/'composites/CONTROL.png').exists()
    for row in contract['fixed_inputs']:assert sha(APP/row['source'])==sha(APP/row['copy'])==row['sha256'],row['source']
    save(BASE/'reviews/astra-preflight.json',{'source':'Actual existing /root/astra_art_review response;root transcription',
        'status':'DIAGNOSTIC_ALLOWED','trial_sha256':sha(BASE/'contracts/trial-v1.json'),'source_pairs_verified':19,
        'max_shared_point_difference_px':max(v['max_abs_rounding_error'] for v in read(BASE/'checks/input-coordinate-proof.json')['guide_point_crosscheck']),
        'grip_window_old_front_policy':'All255 in512ROI[216,152,264,200)','new_cap_alpha_in_contact_window':'All0',
        'limits':'Commonshoulder gap would locate sharedassembly, not uniquely prove sleeve/cap/mask cause. No formal source adoption.'})
    policy=Image.open(BASE/'inputs/front-policy512.png').convert('L');assert set(np.unique(policy))<={0,255}
    policy1254=policy.resize((1254,1254),Image.Resampling.NEAREST);policy1254.save(BASE/'layers/common-front-policy1254.png')
    classes=np.array(policy1254)==255
    cap=np.array(Image.open(BASE/'inputs/PAULDRON1254.png').convert('RGBA'))
    support1024=Image.new('L',(1024,1024));support1024.paste(255,(432,304,528,400))
    support=np.array(support1024.resize((1254,1254),Image.Resampling.NEAREST))==255
    assert np.all(classes[support]) and not np.any(cap[support,3])
    Image.fromarray((support*255).astype('uint8')).save(BASE/'layers/mapped-contact-window1254.png')
    outputs={};replays=[];recipes={}
    for group,inputname in [('CONTROL','control-right-scene1024.png'),('CANDIDATE','candidate-right-scene1024.png')]:
        groupdir=BASE/'layers'/group;groupdir.mkdir()
        complete=Image.open(BASE/'inputs'/inputname).convert('RGBA').resize((1254,1254),Image.Resampling.NEAREST)
        complete.save(groupdir/'RIGHT-complete1254.png');a=np.array(complete)
        back=a.copy();back[classes]=0;front=a.copy();front[~classes]=0
        assert np.array_equal(back.astype('uint16')+front.astype('uint16'),a.astype('uint16'))
        Image.fromarray(back).save(groupdir/'RIGHT-back1254.png');Image.fromarray(front).save(groupdir/'RIGHT-front1254.png')
        layers=[]
        for name,path in [('RIGHT-back',groupdir/'RIGHT-back1254.png'),('BODY-cleared',BASE/'inputs/BODY-cleared1254.png'),
            ('SOCKET-below-sleeve',BASE/'inputs/SOCKET1254.png'),('RIGHT-front',groupdir/'RIGHT-front1254.png'),('PAULDRON-above-sleeve',BASE/'inputs/PAULDRON1254.png')]:
            layers.append({'id':name,'role':'FORMAL_AI_ART','source':path.relative_to(APP).as_posix(),'sha256':sha(path),'paste_xy':[0,0]})
        recipe={'id':'R037-'+group,'canvas':[1254,1254],'pivot':contract['pivot'],'layers':layers,
            'diagnostic_only':True,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED',
            'role_enum_scope':'Existing exporter raster-origin enum; does not mean draft accepted or runtimeapproved',
            'forbidden_guide_raster_sha256':read(BASE/'inputs/old-export-recipe.snapshot.json')['forbidden_guide_raster_sha256']}
        image,log=compose_locked(recipe,APP);out=BASE/'composites'/(group+'.png');image.save(out)
        replay,_=compose_locked(recipe,APP);assert np.array_equal(np.array(image),np.array(replay))
        save(BASE/'composites'/(group+'.json'),recipe);save(BASE/'checks'/(group+'-raster-reads.json'),log)
        outputs[group]=np.array(image);recipes[group]=recipe
        replays.append({'group':group,'replay_changed_pixels':0,'output_sha256':sha(out),'whole_right_split_exact':True})
        for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(image);bg.save(BASE/'previews'/(group+'-native-'+label+'.png'))
            bg.resize((512,512),Image.Resampling.NEAREST).save(BASE/'previews'/(group+'-gameplay512-'+label+'.png'))
    diff=np.any(outputs['CONTROL']!=outputs['CANDIDATE'],axis=2)
    assert not np.any(diff&~support),'Stop: actual final difference leaked outside mapped fixed window'
    assert diff.any()
    for index in [1,2,4]:assert recipes['CONTROL']['layers'][index]==recipes['CANDIDATE']['layers'][index]
    Image.fromarray((diff*255).astype('uint8')).save(BASE/'checks/actual-final-difference1254.png')
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20)
    for label,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        board=Image.new('RGBA',(1064,620),color);draw=ImageDraw.Draw(board);fg='#183e44' if label=='light' else '#edf2ef'
        for i,group in enumerate(['CONTROL','CANDIDATE']):
            im=Image.open(BASE/'previews'/(group+'-gameplay512-'+label+'.png')).convert('RGBA');board.alpha_composite(im,(i*532,55))
            draw.text((i*532+12,15),'原握持／共用肩臂' if i==0 else 'B握持窗／同一肩臂',font=font,fill=fg)
            y=55+contract['pivot'][1]*512/1254;draw.line((i*532,y,i*532+511,y),fill='#d68a37',width=1)
        draw.text((12,580),'同一全畫布縮覽512；橘線只顯示固定地面錨點，不畫入輸出。',font=font,fill=fg)
        board.save(BASE/'previews'/('fullbody-pair-'+label+'.png'))
    crops=[('shoulder',(420,400,650,670)),('grip',(500,350,680,550))]
    for label,box in crops:
        board=Image.new('RGBA',(box[2]-box[0],box[3]-box[1]))
        pair=Image.new('RGBA',((box[2]-box[0])*4,(box[3]-box[1])*2+45),'#007f7f');draw=ImageDraw.Draw(pair)
        for i,group in enumerate(['CONTROL','CANDIDATE']):
            im=Image.open(BASE/'previews'/(group+'-native-teal.png')).crop(box).resize(((box[2]-box[0])*2,(box[3]-box[1])*2),Image.Resampling.NEAREST)
            pair.alpha_composite(im,(i*im.width,45));draw.text((i*im.width+10,10),group,font=font,fill='white')
        pair.save(BASE/'previews'/(label+'-pair-fixed-crop.png'))
    report={'status':'PASS_MECHANICAL_ONLY','groups':replays,'canvas':[1254,1254],'pivot':contract['pivot'],'image_calls':0,
        'shared_layers_equal':3,'right_policy_same':True,'actual_final_changed_pixels':int(diff.sum()),
        'mapped_window_pixels':int(support.sum()),'outside_mapped_window_changed_pixels':int(np.count_nonzero(diff&~support)),
        'mapped_window_all_front':True,'mapped_window_cap_alpha_all0':True,'guide_RGB_reads':0,'fresh_canvas':True,
        'new_final_formal_frames':0,'AI_art_review':'PENDING','owner_acceptance':'NOT_REVIEWED','parent_proportion':'UNKNOWN_UNCHANGED'}
    save(BASE/'checks/composition.json',report)
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print(json.dumps(report))


if __name__=='__main__':main()
