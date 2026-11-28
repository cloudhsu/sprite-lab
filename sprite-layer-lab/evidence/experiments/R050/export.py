"""Export the one reviewed NW policy, with one frozen local-order exception."""
import copy,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked

def main():
    trial=read(BASE/'contracts/trial-v1.json');assert sha(BASE/'contracts/trial-v1.json')=='2492ae532f1c28f9b16671d14f4eb690048aed6c5c1920c106a9211115f918cf'
    assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ONE_NW8_POLICY_WITH_F07_E'
    assert sha(BASE/'inputs/source-index.json')==trial['source_index_sha256']
    for row in trial['inputs']:assert sha(APP/row['path'])==row['sha256'],row['path']
    for group in ['CONTROL','POLICY']:(BASE/'composites'/group).mkdir()
    groups={g:[] for g in ['CONTROL','POLICY']};seq={g:[] for g in groups};rows=[];logs=[];font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18)
    colors=[('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')];boards={n:[Image.new('RGBA',(1440,880),color) for _ in range(2)] for n,color in colors};whole=[Image.new('RGBA',(2048,1100),'#007f7f') for _ in range(2)]
    for i,frame in enumerate(trial['frames']):
        key=frame['id'];parent=read(APP/frame['recipe']);top=frame['retained_omitted_top'];top_a=np.asarray(Image.open(APP/top['source']).convert('RGBA'))[:,:,3]>0;support=top_a.copy();coreextra=np.zeros_like(support)
        if key=='F07':
            core=np.asarray(Image.open(APP/'evidence/experiments/R049/layers/OLD-CAP-core1254.png').convert('RGBA'))[:,:,3]>0
            socket=np.asarray(Image.open(APP/next(v['source'] for v in parent['layers'] if v['id']=='SHOULDER-SOCKET-below-sleeve')).convert('RGBA'))[:,:,3]>0;front=np.asarray(Image.open(APP/next(v['source'] for v in parent['layers'] if v['id']=='RIGHT-front')).convert('RGBA'))[:,:,3]>0;coreextra=core&(socket|front);support|=coreextra
        for group in groups:
            layers=parent['layers'] if group=='CONTROL' else frame['candidate_layers']
            recipe={'id':'R050-NW-'+group+'-'+key,'canvas':parent['canvas'],'pivot':parent['pivot'],'layers':copy.deepcopy(layers),'diagnostic_only':True,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','forbidden_guide_raster_sha256':parent['forbidden_guide_raster_sha256'],'parent_recipe':frame['recipe'],'parent_original_layers':parent['layers'],'complete_RIGHT_source_preserved':parent.get('complete_RIGHT_source_preserved'),'scene_mesh':parent.get('scene_mesh'),'source_policy':frame['policy'] if group=='POLICY' else 'OriginalR016exactreplay','F07_frozen_exception':'evidence/experiments/R049/composites/E.json' if key=='F07' and group=='POLICY' else None,'source_RGBA_value_edits':0,'new_source_raster_layers':0,'reused_derived_R049_layers':2 if key=='F07' and group=='POLICY' else 0}
            image,log=compose_locked(recipe,APP);out=BASE/'composites'/group/(key+'.png')
            if i==7:assert np.array_equal(np.asarray(image),np.asarray(groups[group][0]));shutil.copyfile(out.parent/'F01.png',out)
            else:image.save(out)
            recipe['final_sha256']=sha(out);recipe['raster_reads']=log['raster_reads'];save(out.with_suffix('.json'),recipe);groups[group].append(image);seq[group].append({'id':key,'phase':frame['phase'],'duration_ms':frame['duration_ms'],'source':out.relative_to(APP).as_posix(),'sha256':sha(out),'recipe':out.with_suffix('.json').relative_to(APP).as_posix()});logs.append({'group':group,'frame':key,'reads':log})
        a=np.asarray(groups['CONTROL'][-1]);b=np.asarray(groups['POLICY'][-1]);assert np.array_equal(a,np.asarray(Image.open(APP/frame['image']).convert('RGBA')))
        if key=='F07':assert sha(BASE/'composites/POLICY/F07.png')==sha(APP/frame['candidate_expected_png'])
        else:
            prefix=Image.new('RGBA',(1254,1254))
            for layer in parent['layers']:
                if layer['id']!='NEW-PAULDRON-above-sleeve':prefix.alpha_composite(Image.open(APP/layer['source']).convert('RGBA'),tuple(layer['paste_xy']))
            assert np.array_equal(b,np.asarray(prefix))
        diff=np.any(a!=b,axis=2);assert not np.any(diff&~support);assert np.array_equal(a[850:,:,:],b[850:,:,:]);retreat=(a[:,:,3]>=192)&(b[:,:,3]<=16)
        for name,mask in [('difference',diff),('allowed-support',support),('alpha-retreat',retreat)]:Image.fromarray(mask.astype('uint8')*255).save(BASE/'checks'/(key+'-'+name+'.png'))
        rows.append({'id':key,'control_layers':len(parent['layers']),'candidate_layers':len(frame['candidate_layers']),'RGBA_changes':int(diff.sum()),'alpha_changes':int(np.count_nonzero(a[:,:,3]!=b[:,:,3])),'high192_to_low16_flags':int(retreat.sum()),'outside_allowed_support_RGBA_changes':0,'outside_top_support_RGBA_changes':int((diff&~top_a).sum()),'F07_core_additional_allowed_support':int(coreextra.sum()),'lowerbody_rows850_to1254_equal':True,'source_RGBA_value_edits':0,'surviving_xy_edits':0,'pivot':parent['pivot']})
        box=tuple(frame['display_native_window'])
        for name,color in colors:
            board=boards[name][i//4];draw=ImageDraw.Draw(board)
            for j,group in enumerate(groups):
                bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(groups[group][-1]);crop=bg.crop(box);scale=min(360/crop.width,380/crop.height);crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.NEAREST);x=(i%4)*360+(360-crop.width)//2;y=j*440+50+(380-crop.height)//2;board.alpha_composite(crop,(x,y));draw.text(((i%4)*360+6,j*440+8),key+' '+('原新甲' if j==0 else ('舊甲政策／F07沿E' if key=='F07' else '舊甲政策')),font=font,fill='#223344' if name=='light' else 'white')
        board=whole[i//4];draw=ImageDraw.Draw(board)
        for j,group in enumerate(groups):
            x=(i%4)*512;y=j*550+35;board.alpha_composite(groups[group][-1].resize((512,512),Image.Resampling.NEAREST),(x,y));draw.text((x+6,y-28),key+' '+group+' '+str(frame['duration_ms'])+'ms',font=font,fill='white');ground=y+parent['pivot'][1]*512/1254;draw.line((x,ground,x+511,ground),fill='#d68a37')
    durations=[v['duration_ms'] for v in trial['frames']];assert sum(durations)==745;animations=[]
    for group,images in groups.items():
        assert sha(BASE/'composites'/group/'F01.png')==sha(BASE/'composites'/group/'F08.png');assert len({v['sha256'] for v in seq[group]})==7
        save(BASE/'sequences'/(group+'.json'),{'id':'R050-NW-'+group,'action':'atk01','direction':'NW','canvas':[1254,1254],'pivot':rows[0]['pivot'],'frames':seq[group],'playback_mode':'loop','total_duration_ms':745,'logical_exposures':8,'unique_PNG_contents':7,'F08_byte_reuses_F01':True,'F08_F01_samepose_configured_ms':180,'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED','image_calls':0,'source_policy':'Perphase retainedBODYarmor; onlyF07frozenE, nofixedlayercount' if group=='POLICY' else 'Originalreplay'})
        for size in [1254,512]:
            frames=[im.resize((size,size),Image.Resampling.NEAREST) for im in images];p=BASE/'previews'/(group+'-'+str(size)+'-loop.apng');assert not p.exists();frames[0].save(p,format='PNG',save_all=True,append_images=frames[1:],duration=durations,loop=0,disposal=0,blend=0);ap=Image.open(p);assert ap.n_frames==8 and ap.info['loop']==0
            for i,im in enumerate(frames):ap.seek(i);assert ap.info['duration']==durations[i] and np.array_equal(np.asarray(ap.convert('RGBA')),np.asarray(im))
            animations.append({'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'decoded_equal_exposures':8,'durations_ms':durations,'total_ms':745})
    for name,bs in boards.items():
        for i,b in enumerate(bs):b.save(BASE/'previews'/('shoulders-'+name+('-F01-F04.png' if i==0 else '-F05-F08.png')))
    for i,b in enumerate(whole):b.save(BASE/'previews'/('wholebody512'+('-F01-F04.png' if i==0 else '-F05-F08.png')))
    save(BASE/'checks/composition.json',{'status':'PASS_PER_PHASE_SOURCE_POLICY_EXACT_REPLAY','policy_candidates':1,'control_compositions':8,'candidate_exposure_compositions':8,'unique_PNG_contents_per_group':7,'control_layer_placements':44,'candidate_layer_placements':37,'new_raster_source_layers':0,'reused_R049_derived_layers':2,'image_calls':0,'rows':rows,'F07_exact_frozen_R049E':True,'source_RGBA_values_edited':0,'source_or_guide_shifting':0})
    save(BASE/'checks/raster-reads.json',{'groups':logs});save(BASE/'checks/animation-export.json',{'status':'PASS_EXACT_DECODE_AND_TIMING_ONLY','APNG_files':4,'exact_decoded_exposures':32,'exports':animations,'live1x':'UNKNOWN','owner_acceptance':'NOT_REVIEWED'})
    seqrow=read(BASE/'sequences/POLICY.json');save(BASE/'checks/sequence-stage-manifest.json',{'action':'atk01','direction':'NW','canvas':seqrow['canvas'],'pivot':seqrow['pivot'],'frames':[{'id':v['id'],'image':v['source'],'sha256':v['sha256'],'duration_ms':v['duration_ms']} for v in seqrow['frames']],'playback':[{'id':v['id'],'duration_ms':v['duration_ms']} for v in seqrow['frames']],'scope':'Completeeight-exposure diagnosticcandidate, notowneracceptedclip'})
    assert sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')
    print(__import__('json').dumps({'status':'NW8_POLICY_EXPORTED','layers':[v['candidate_layers'] for v in rows],'RGBA_changes':[v['RGBA_changes'] for v in rows],'alpha_flags':[v['high192_to_low16_flags'] for v in rows]}))

if __name__=='__main__':main()
