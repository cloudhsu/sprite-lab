"""Export exact one-pass APNGs and descriptive common-neighbor diagnostics."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def apng(path,images,durations):
    assert not path.exists()
    images[0].save(path,format='PNG',save_all=True,append_images=images[1:],duration=durations,loop=1,disposal=0,blend=0)
    decoded=Image.open(path);assert decoded.n_frames==3 and decoded.info['loop']==1
    actual=[]
    for i,source in enumerate(images):
        decoded.seek(i);assert np.array_equal(np.array(decoded.convert('RGBA')),np.array(source.convert('RGBA')))
        actual.append(decoded.info['duration'])
    assert actual==durations
    return {'path':path.relative_to(BASE).as_posix(),'sha256':sha(path),'decoded_frames_RGBA_equal':3,'durations_ms':actual,'loop':1,'canvas':list(images[0].size)}


def main():
    contract=read(BASE/'contracts/trial-v1.json');proof=read(BASE/'contracts/execution-addendum-v1.json')
    assert sha(BASE/'contracts/trial-v1.json')==proof['base_contract_sha256']
    for row in contract['fixed_inputs']:
        assert sha(APP/row['copy'])==row['sha256']
        if row['source']=='viewer/app.js':assert sha(APP/row['source'])==proof['viewer_after_sha256']
        else:assert sha(APP/row['source'])==row['sha256'],row['source']
    for row in proof['implementation_files']:assert sha(APP.parent/row['path'])==row['sha256'],row['path']
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',20);durations=contract['durations_ms'];pivot=contract['pivot']
    frames={g:[Image.open(BASE/'inputs'/n).convert('RGBA') for n in ['F02-common.png','F03-'+g+'.png','F04-common.png']] for g in ['CONTROL','CANDIDATE']}
    mask=np.array(Image.open(BASE/'inputs/mapped-window1254.png').convert('L'))==255
    for i in [0,2]:assert np.array_equal(np.array(frames['CONTROL'][i]),np.array(frames['CANDIDATE'][i]))
    a,b=np.array(frames['CONTROL'][1]),np.array(frames['CANDIDATE'][1]);diff=np.any(a!=b,axis=2)
    assert not np.any(diff&~mask) and int(diff.sum())==4078
    exports=[];sequences=[]
    for group,images in frames.items():
        exports.append(apng(BASE/'previews'/(group+'-native-once.apng'),images,durations))
        previews=[im.resize((512,512),Image.Resampling.NEAREST) for im in images]
        exports.append(apng(BASE/'previews'/(group+'-512-once.apng'),previews,durations))
        names=['F02-common.png','F03-'+group+'.png','F04-common.png']
        record={'id':'R038-'+group,'kind':'THREE_EXPOSURE_DIAGNOSTIC_NOT_FULL_ATTACK','canvas':[1254,1254],'pivot':pivot,
            'frames':[{'id':f,'source':(BASE/'inputs'/n).relative_to(APP).as_posix(),'sha256':sha(BASE/'inputs'/n),'duration_ms':d} for f,n,d in zip(contract['frame_ids'],names,durations)],
            'playback_mode':'once','total_duration_ms':295,'end':'HoldF04 after65ms exposure; no wrap transition scored','new_image_calls':0,
            'new_formal_frames':0,'new_eightframe_direction_animation':False,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED'}
        save(BASE/'sequences'/(group+'.json'),record);sequences.append(record)
    for background,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        fg='#183e44' if background=='light' else '#edf2ef';paired=[]
        for i,phase in enumerate(['抬肘／90ms','舉劍過頭／140ms','前踏啟斬／65ms']):
            board=Image.new('RGBA',(1064,620),color);draw=ImageDraw.Draw(board)
            for j,group in enumerate(['CONTROL','CANDIDATE']):
                tile=Image.new('RGBA',(512,512),color);tile.alpha_composite(frames[group][i].resize((512,512),Image.Resampling.NEAREST))
                board.alpha_composite(tile,(j*532,55));draw.text((j*532+12,15),('原握持／' if j==0 else 'B握持窗／')+phase,font=font,fill=fg)
                y=55+pivot[1]*512/1254;draw.line((j*532,y,j*532+511,y),fill='#d68a37',width=1)
            draw.text((12,580),'同一全畫布縮覽512；播一次停末格，重播回跳不當動作。',font=font,fill=fg);paired.append(board)
        exports.append(apng(BASE/'previews'/('paired-'+background+'-once.apng'),paired,durations))
        contact=Image.new('RGBA',(1560,1180),color);draw=ImageDraw.Draw(contact)
        for j,group in enumerate(['CONTROL','CANDIDATE']):
            draw.text((12,j*590+12),'原握持基準' if j==0 else '僅中間格換B握持窗',font=font,fill=fg)
            for i,phase in enumerate(['抬肘／90ms','舉劍過頭／140ms','前踏啟斬／65ms']):
                tile=Image.new('RGBA',(512,512),color);tile.alpha_composite(frames[group][i].resize((512,512),Image.Resampling.NEAREST));contact.alpha_composite(tile,(i*520,j*590+70))
                draw.text((i*520+12,j*590+42),phase,font=font,fill=fg)
                y=j*590+70+pivot[1]*512/1254;draw.line((i*520,y,i*520+511,y),fill='#d68a37',width=1)
        contact.save(BASE/'previews'/('ordered-fullframes-'+background+'.png'))
    crop=(420,150,850,700);w,h=crop[2]-crop[0],crop[3]-crop[1]
    contact=Image.new('RGBA',(w*3,h*2+100),'#007f7f');draw=ImageDraw.Draw(contact)
    for j,group in enumerate(['CONTROL','CANDIDATE']):
        draw.text((12,j*(h+50)+12),'原握持／同一固定裁窗' if j==0 else 'B握持／同一固定裁窗',font=font,fill='white')
        for i,im in enumerate(frames[group]):
            bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);contact.alpha_composite(bg.crop(crop),(i*w,j*(h+50)+50))
    contact.save(BASE/'previews/ordered-upperbody-fixed-crop.png')
    # These are descriptive changes, never a motion/anatomy acceptance score.
    metrics=[]
    for left,right in [(0,1),(1,2)]:
        values={}
        for group,images in frames.items():
            x,y=[np.array(images[i]).astype('float64') for i in [left,right]]
            for a in [x,y]:a[:,:,:3]*=a[:,:,3:4]/255
            delta=np.abs(y-x);values[group]=delta
        assert np.array_equal(values['CONTROL'][~mask],values['CANDIDATE'][~mask])
        metrics.append({'transition':contract['frame_ids'][left]+'to'+contract['frame_ids'][right],
            'premultiplied_RGBA_L1_CONTROL':float(values['CONTROL'].sum()),'premultiplied_RGBA_L1_CANDIDATE':float(values['CANDIDATE'].sum()),
            'outside_mapped_window_temporal_delta_equal':True,'quality_verdict':'NOT_A_QUALITY_SCORE'})
    save(BASE/'checks/clip-export.json',{'status':'PASS_EXACT_DECODE_AND_TIMING','APNG_files':exports,'APNG_file_count':len(exports),
        'source_poses':3,'unique_input_PNGs':4,'logical_exposures':6,'same_neighbors_byte_equal':True,'middle_changed_pixels':4078,'outside_mapped_window_changed_pixels':0,
        'source_art_changed':False,'guide_RGB_reads':0,'new_image_calls':0,'formal_direction_animations':0,'new_diagnostic_sequences':2,
        'fixed_upperbody_display_crop':list(crop),'spatial_bbox_fit':False,'descriptive_temporal_changes':metrics,
        'scope':'Exacttime metadata/decodedframes and commonwindow isolation only; no anatomy or perceivedmotion PASS'})
    assert len(exports)==7 and sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print(json.dumps({'status':'R038_CLIPS_EXPORTED','APNG_files':len(exports),'decoded_frames_exact':21,'durations_ms':durations,'formal_animations':0}))


if __name__=='__main__':main()
