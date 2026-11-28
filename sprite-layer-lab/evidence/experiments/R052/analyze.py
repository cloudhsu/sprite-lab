"""Native attribution and historical split replay; deliberately no repair candidate."""
import copy,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from prepare import BASE,APP,read,save,sha
sys.path.insert(0,str(APP/'tools'))
from export_locked_frame import compose_locked
def main():
    trial=read(BASE/'contracts/trial-v1.json');assert read(BASE/'reviews/astra-preflight.json')['status']=='APPROVED_ATTRIBUTION_ONLY'
    assert sha(BASE/'inputs/source-index.json')==trial['input_index_sha256'] and sha(BASE/'reviews/astra-prestudy.json')==trial['prestudy_sha256'];index=read(BASE/'inputs/source-index.json');extra=read(BASE/'contracts/AD001-historical-baseline-lineage.json');assert extra['parent_trial_sha256']==sha(BASE/'contracts/trial-v1.json')
    for row in index['files']+extra['files']:assert sha(APP/row['path'])==row['sha256'],row['path']
    recipe=read(APP/index['recipe']);images=[Image.open(APP/v['source']).convert('RGBA') for v in recipe['layers']];arrays=[np.asarray(v) for v in images];control,control_log=compose_locked(recipe,APP);original=Image.open(APP/index['expected_PNG']).convert('RGBA');assert np.array_equal(np.asarray(control),np.asarray(original));alloutputs=[];groups={}
    for group in ['single','prefix','omit']:
        folder=BASE/'diagnostics'/group;folder.mkdir();groups[group]=[]
        for i,layer in enumerate(recipe['layers']):
            r=copy.deepcopy(recipe);r['layers']=[layer] if group=='single' else recipe['layers'][:i+1] if group=='prefix' else [v for j,v in enumerate(recipe['layers']) if j!=i];r.update(id='R052-'+group+'-'+str(i+1),diagnostic_only=True,production_composite_allowed=False,derivation='Source attribution only, no edited art or new candidate');im,log=compose_locked(r,APP);p=folder/f'{i+1:02}.png';im.save(p);groups[group].append(im);r.update(final_sha256=sha(p),raster_reads=log['raster_reads']);save(p.with_suffix('.json'),r);alloutputs.append({'group':group,'source_layer':layer['id'],'path':p.relative_to(BASE).as_posix(),'sha256':sha(p),'changes_vs_control':int(np.any(np.asarray(im)!=np.asarray(control),axis=2).sum())})
    assert len(alloutputs)==18 and sha(BASE/'diagnostics/prefix/06.png')==sha(APP/index['expected_PNG'])
    q=trial['queries'];points=[('tip',p) for p in q['tip']['points']]+[('line',p) for p in q['line']['points']]+[('gap',q['gap']['point'])]+[(v['role'],v['point']) for v in q['protect']];samples=[]
    parent=read(APP/read(APP/index['recipe'])['parent_recipe']);scope=np.asarray(Image.open(APP/parent['local_replacement']['mask']))>0;historical=Image.open(APP/parent['local_replacement']['baseline']).convert('RGBA');ha=np.asarray(historical);outside=ha.copy();outside[scope]=0;assert np.array_equal(outside,arrays[0]);assert np.array_equal(np.asarray(control)[~scope],ha[~scope])
    uns=[(v,Image.open(APP/v['source']).convert('RGBA')) for v in index['unscoped_source_layers']]
    right512=Image.open(APP/index['RIGHT512']).convert('RGBA');a=np.asarray(right512);classes=np.asarray(Image.open(APP/index['class512']))>0;back=a.copy();front=a.copy();back[classes]=0;front[~classes]=0;assert np.array_equal(back.astype('uint16')+front.astype('uint16'),a.astype('uint16'))
    back1254=Image.fromarray(back).resize((1254,1254),Image.Resampling.LANCZOS);front1254=Image.fromarray(front).resize((1254,1254),Image.Resampling.LANCZOS);stem='evidence/experiments/R015/formal-layers/R015-S-V006/F02/'
    assert np.array_equal(np.asarray(back1254),np.asarray(Image.open(APP/(stem+'RIGHT-back-export1254.png')).convert('RGBA')));assert np.array_equal(np.asarray(front1254),np.asarray(Image.open(APP/(stem+'RIGHT-front-export1254.png')).convert('RGBA')))
    complete=Image.open(APP/index['complete_RIGHT']).convert('RGBA');assert np.array_equal(np.asarray(right512.resize((1254,1254),Image.Resampling.LANCZOS)),np.asarray(complete));split=Image.new('RGBA',(1254,1254));split.alpha_composite(back1254);split.alpha_composite(front1254);ca=np.asarray(complete);sa=np.asarray(split);deficit=ca[:,:,3].astype('int16')-sa[:,:,3].astype('int16')
    Image.fromarray(np.clip(deficit,0,255).astype('uint8')).save(BASE/'checks/positive-split-alpha-deficit.png')
    for kind,(x,y) in points:
        alphas=[v[y,x,3]/255.0 for v in arrays];weights=[v*np.prod([1-w for w in alphas[i+1:]]) for i,v in enumerate(alphas)];row={'kind':kind,'xy':[x,y],'inside_R016_replacement_scope':bool(scope[y,x]),'final':np.asarray(control)[y,x].tolist(),'historical_R015':ha[y,x].tolist(),'source_RGBA':{v['id']:a[y,x].tolist() for v,a in zip(recipe['layers'],arrays)},'effective_unrounded_alpha_weights':{v['id']:float(w) for v,w in zip(recipe['layers'],weights)},'background_transmittance':float(np.prod([1-w for w in alphas])),'prefix_RGBA':[np.asarray(im)[y,x].tolist() for im in groups['prefix']],'omit_RGBA':{v['id']:np.asarray(im)[y,x].tolist() for v,im in zip(recipe['layers'],groups['omit'])},'unscoped_sources':{v['id']:np.asarray(im)[y,x].tolist() for v,im in uns},'complete_RIGHT':ca[y,x].tolist(),'original_split_back':np.asarray(back1254)[y,x].tolist(),'original_split_front':np.asarray(front1254)[y,x].tolist(),'split_over_no_BODY':sa[y,x].tolist(),'alpha_deficit_vs_complete':int(deficit[y,x])};samples.append(row)
    assert [r['final'][3] for r in samples if r['kind']=='tip']==q['tip']['alpha'];assert all(191<=r['final'][3]<=200 for r in samples if r['kind']=='line');assert next(r for r in samples if r['kind']=='gap')['final'][3]==0
    socket_index=next(i for i,v in enumerate(recipe['layers']) if v['id']=='SHOULDER-SOCKET-below-sleeve');labels=[('原合成',control),('只移開袖座／非候選',groups['omit'][socket_index]),('袖座單層',images[socket_index]),('完整右臂父來源',complete),('舊前後片獨立放大再疊',split),('修肩前歷史合成',historical)];font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',18);box=(495,540,620,630)
    for color,name in [('#eef2ef','light'),('#121b2a','navy'),('#007f7f','teal')]:
        board=Image.new('RGBA',(1500,820),color);draw=ImageDraw.Draw(board)
        for i,(label,im) in enumerate(labels):
            bg=Image.new('RGBA',(1254,1254),color);bg.alpha_composite(im);x=(i%3)*500;y=(i//3)*410;board.alpha_composite(bg.crop(box).resize((500,360),Image.Resampling.NEAREST),(x,y+45));draw.text((x+5,y+7),label,font=font,fill='#223344' if name=='light' else 'white')
        board.save(BASE/'previews'/('attribution4x-'+name+'.png'))
    for group in groups:
        board=Image.new('RGBA',(1500,820),'#007f7f');draw=ImageDraw.Draw(board)
        for i,im in enumerate(groups[group]):
            bg=Image.new('RGBA',(1254,1254),'#007f7f');bg.alpha_composite(im);x=(i%3)*500;y=(i//3)*410;board.alpha_composite(bg.crop(box).resize((500,360),Image.Resampling.NEAREST),(x,y+45));draw.text((x+5,y+7),group+' '+str(i+1)+' '+recipe['layers'][i]['id'],font=font,fill='white')
        board.save(BASE/'previews'/(group+'-six-sources4x.png'))
    save(BASE/'checks/source-attribution.json',{'status':'COMPLETE_NATIVE_ATTRIBUTION_NO_REPAIR','fixed_samples':samples,'sample_count':len(samples),'diagnostics':alloutputs,'baseline_exact_PNG_replay':True,'ORIGINAL_outside_equals_historical_baseline_masked':True,'outside_replacement_control_equals_historical':True,'original_512_partition_uint16_sum_exact':True,'original_two_independent_LANCZOS_exports_reproduced':True,'complete_RIGHT_LANCZOS_export_reproduced':True,'whole_RIGHT_split_vs_complete':{'RGBA_changed_pixels':int(np.any(sa!=ca,axis=2).sum()),'positive_alpha_deficit_pixels':int((deficit>0).sum()),'max_alpha_deficit':int(deficit.max()),'alpha_excess_pixels':int((deficit<0).sum()),'max_alpha_excess':int(-deficit.min())},'no_source_or_recipe_art_edits':True,'new_art_candidates':0,'new_image_calls':0,'limits':['Single-layer RGB/weights are compositing contributions, not anatomical ownership','ORIGINAL alreadybakedhistoricalcomposite traced throughparent','Historicalclass512 correctness notcertified byexact replay','No alternate partition orrepair applied inthisround']})
    from record_workflow_step import record_event
    prefix='evidence/experiments/R052/'
    for event_id,stage,operation,outputs in [('R052-S01-DESIGN','design','固定14原生點與42＋2來源，布角／斜線分開歸因',[prefix+'contracts/trial-v1.json',prefix+'contracts/AD001-historical-baseline-lineage.json']),('R052-S02-GENERATE-NA','generate','沿原角色，0產圖、0新美術候選，不改hold',[prefix+'inputs/hold-before.json']),('R052-S03-ATTRIBUTION','compose','六單層／六prefix／六omit，追完整父臂與歷史scope',[prefix+'checks/source-attribution.json',prefix+'previews/attribution4x-teal.png'])]:
        record_event(APP,{'event_id':event_id,'round_id':'R052','actor':'root','action':'atk01','direction':'S','frame':'F02','stage':stage,'execution':'NOT_APPLICABLE' if stage=='generate' else 'DONE','verdict':'NOT_RUN' if stage=='generate' else 'PASS','operation':operation,'reason':'來源身份先於修補；不得把診斷omit當候選接受','inputs':[prefix+'inputs/source-index.json'],'outputs':outputs,'checks':[],'owner_review':{'status':'NOT_REVIEWED','source':None}})
    from build_stage_board import build;build(APP)
    print(__import__('json').dumps({'status':'R052_ATTRIBUTION_COMPLETE','diagnostic_PNGs':18,'fixed_samples':len(samples),'split_deficit_points':[(r['xy'],r['alpha_deficit_vs_complete']) for r in samples if r['kind']=='line'],'tip_sources':[{k:v for k,v in r['source_RGBA'].items() if v[3]>0} for r in samples if r['kind']=='tip']}))
if __name__=='__main__':main()
