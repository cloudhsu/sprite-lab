"""Export one NE policy, preserving every surviving source raster and phase."""
import copy,sys,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def apng(path,frames,durations,loop):
    assert not path.exists();frames[0].save(path,format='PNG',save_all=True,append_images=frames[1:],duration=durations,loop=loop,disposal=0,blend=0)
    decoded=Image.open(path);assert decoded.n_frames==8 and decoded.info['loop']==loop
    for i,frame in enumerate(frames):decoded.seek(i);assert decoded.info['duration']==durations[i] and np.array_equal(np.asarray(decoded.convert('RGBA')),np.asarray(frame.convert('RGBA')))
    return {'path':path.relative_to(BASE).as_posix(),'sha256':sha(path),'decoded_frames_equal':8,'durations_ms':durations,'total_ms':sum(durations),'loop':loop}

def main():
    trial=read(BASE/'contracts/trial-v1.json');assert sha(BASE/'contracts/trial-v1.json')=='6de8b27be800f57702f54b1813d34c8f196e58010667d272719769d9ee31d38b'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_NE_8PHASE_POLICY'
    assert sha(BASE/'inputs/source-index.json')==trial['inputs_index_sha256']
    for row in trial['inputs']:assert sha(APP/row['path'])==row['sha256'],row['path']
    for group in ['CONTROL','SINGLE-SOURCE']:(BASE/'composites'/group).mkdir()
    rows=[];images={g:[] for g in ['CONTROL','SINGLE-SOURCE']};frames={g:[] for g in images};all_reads=[]
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    shoulderboards={name:[Image.new('RGBA',(1560,900),color) for _ in range(2)] for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]}
    fullboards=[Image.new('RGBA',(2048,1100),'#007f7f') for _ in range(2)]
    for index,frame in enumerate(trial['fixed_frames']):
        key=frame['id'];parent=read(APP/frame['recipe']);top=parent['layers'][-1];toparray=np.asarray(Image.open(APP/top['source']).convert('RGBA'));support=toparray[:,:,3]>0
        original=np.asarray(Image.open(APP/frame['image']).convert('RGBA'));prefix=Image.new('RGBA',(1254,1254))
        for layer in parent['layers'][:-1]:prefix.alpha_composite(Image.open(APP/layer['source']).convert('RGBA'),tuple(layer['paste_xy']))
        for group in images:
            layers=copy.deepcopy(parent['layers'] if group=='CONTROL' else parent['layers'][:-1])
            recipe={'id':'R047-'+group+'-'+key,'canvas':parent['canvas'],'pivot':parent['pivot'],'layers':layers,'diagnostic_only':True,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','forbidden_guide_raster_sha256':parent['forbidden_guide_raster_sha256'],'parent_source_cells':parent['source_cells'],'scene_mesh':parent.get('scene_mesh'),'parent_visibility':parent.get('visibility'),'parent_registration':parent.get('registration'),'parent_BODY_source_phase':parent.get('F06_BODY_source_phase'),'derivation':'Remove only thisphase verifiedredundant topcap source; surviving originalRGBA andcoordinates/order unchanged.' if group!='CONTROL' else 'Exact parentcontrol replay','source_role_scope':'FORMAL_AI_ART is existing rasterorigin enum, not artacceptance','retained_omitted_source':top if group!='CONTROL' else None}
            image,log=compose_locked(recipe,APP);a=np.asarray(image)
            assert np.array_equal(a,original if group=='CONTROL' else np.asarray(prefix)),(group,key)
            output=BASE/'composites'/group/(key+'.png')
            if key=='F08':assert np.array_equal(a,np.asarray(images[group][0]));shutil.copyfile(BASE/'composites'/group/'F01.png',output)
            else:image.save(output)
            recipe['final_sha256']=sha(output);recipe['raster_reads']=log['raster_reads'];save(output.with_suffix('.json'),recipe)
            images[group].append(image);frames[group].append({'id':key,'phase':frame['phase'],'duration_ms':frame['duration_ms'],'source':output.relative_to(APP).as_posix(),'sha256':sha(output),'recipe':output.with_suffix('.json').relative_to(APP).as_posix()});all_reads.append({'group':group,'frame':key,'reads':log})
        a=np.asarray(images['CONTROL'][-1]);b=np.asarray(images['SINGLE-SOURCE'][-1]);diff=np.any(a!=b,axis=2);assert not np.any(diff&~support)
        retreat=(a[:,:,3]>=192)&(b[:,:,3]<=16);yy,xx=np.where(support)
        Image.fromarray(diff.astype('uint8')*255).save(BASE/'checks'/('difference-'+key+'.png'));Image.fromarray(retreat.astype('uint8')*255).save(BASE/'checks'/('alpha-retreat-'+key+'.png'));Image.fromarray(support.astype('uint8')*255).save(BASE/'checks'/('omitted-top-support-'+key+'.png'))
        rows.append({'frame':key,'RGBA_changed':int(diff.sum()),'RGB_changed':int(np.any(a[:,:,:3]!=b[:,:,:3],axis=2).sum()),'alpha_changed':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'high192_to_low16_alpha_pixels':int(retreat.sum()),'outside_top_support_RGBA_changed':0,'omitted_top_support_bbox':[int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1],'source_RGBA_edits':0,'pivot':parent['pivot'],'BODY_source_phase':frame['BODY_source_phase']})
        box=tuple(frame['display_native_window'])
        for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
            board=shoulderboards[name][index//4];draw=ImageDraw.Draw(board)
            for j,group in enumerate(images):
                bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(images[group][-1]);tile=bg.crop(box).resize((390,390),Image.Resampling.NEAREST);x=(index%4)*390;y=j*450+50;board.alpha_composite(tile,(x,y));draw.text((x+6,y-39),key+' '+('原雙來源' if j==0 else '單來源候選'),font=font,fill='#223344' if name=='light' else 'white')
        board=fullboards[index//4];draw=ImageDraw.Draw(board)
        for j,group in enumerate(images):
            x=(index%4)*512;y=j*550+35;board.alpha_composite(images[group][-1].resize((512,512),Image.Resampling.NEAREST),(x,y));draw.text((x+8,y-28),key+' '+group+' '+str(frame['duration_ms'])+'ms',font=font,fill='white');ground=y+parent['pivot'][1]*512/1254;draw.line((x,ground,x+511,ground),fill='#d68a37')
    durations=[f['duration_ms'] for f in trial['fixed_frames']];assert sum(durations)==745
    exports=[]
    for group in images:
        assert sha(BASE/'composites'/group/'F01.png')==sha(BASE/'composites'/group/'F08.png')
        assert len({f['sha256'] for f in frames[group]})==7
        for scale in [1254,512]:exports.append(apng(BASE/'previews'/(group+'-'+str(scale)+'-loop.apng'),[im.resize((scale,scale),Image.Resampling.NEAREST) for im in images[group]],durations,0))
        save(BASE/'sequences'/(group+'.json'),{'id':'R047-'+group,'action':'atk01','direction':'NE','kind':'COMPLETE_EIGHT_EXPOSURE_DIAGNOSTIC','canvas':[1254,1254],'pivot':rows[0]['pivot'],'frames':frames[group],'playback_mode':'loop','total_duration_ms':745,'logical_exposures':8,'unique_PNG_contents':7,'F08_byte_reuses_F01':True,'F08_F01_boundary_samepose_exposure_ms':180,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','new_image_calls':0,'new_source_layers':0})
    for name,boards in shoulderboards.items():
        for index,im in enumerate(boards):im.save(BASE/'previews'/('shoulders-'+name+('-F01-F04.png' if index==0 else '-F05-F08.png')))
    for index,im in enumerate(fullboards):im.save(BASE/'previews'/('wholebody-512'+('-F01-F04.png' if index==0 else '-F05-F08.png')))
    save(BASE/'checks/composition.json',{'status':'PASS_EXACT_SOURCE_REPLAY_AND_SUPPORT_ONLY','direction':'NE','logical_exposures_per_group':8,'unique_PNG_contents_per_group':7,'source_layer_RGBA_edits':0,'source_position_edits':0,'image_calls':0,'direction_policy_candidates':1,'control_compositions':8,'candidate_exposure_compositions':8,'candidate_distinct_frame_contents':7,'layer_placements_CONTROL':48,'layer_placements_candidate':40,'frames':rows,'guide_RGB_reads':0,'owner_acceptance':'NOT_REVIEWED'})
    save(BASE/'checks/raster-reads.json',{'groups':all_reads})
    save(BASE/'checks/animation-export.json',{'status':'PASS_EXACT_DECODE_AND_TIMING_ONLY','APNG_files':4,'exact_decoded_exposures':32,'exports':exports,'full_eight_exposure_diagnostic_sequences':2,'direction_candidates':1,'image_calls':0,'formal_direction_animations':0,'live1x_subjective_motion':'UNKNOWN','boundary_pose_hold_ms':180})
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print('R047_NE8_ONE_POLICY_EXPORTED',str({r['frame']:r['RGBA_changed'] for r in rows}))

if __name__=='__main__':main()
