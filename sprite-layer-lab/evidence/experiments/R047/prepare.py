"""Pin every NE phase independently before testing one full-direction source policy."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    for name in ['inputs','contracts','checks','reviews','prestudy','previews','composites','sequences']:(BASE/name).mkdir(exist_ok=True)
    cat=read(APP/'viewer/catalog.json');v=next(v for v in cat['versions'] if v['id']=='R016-V002');timeline=read(APP/'action-timeline.json');assert len(timeline['frames'])==8
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    rows=[];inputs={};font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',17);boards=[Image.new('RGBA',(1200,1680),'#007f7f') for _ in range(2)]
    def pin(p,role):
        key=p.relative_to(APP).as_posix();row={'path':key,'sha256':sha(p),'bytes':p.stat().st_size,'role':role};inputs.setdefault(key,row);return row
    for index,f in enumerate(v['directions']['NE']['frames']):
        assert f['id']==f'F{index+1:02}';assert f['duration_ms']==timeline['frames'][index]['duration_ms']
        rp=(APP/'viewer'/f['composition_record']).resolve();ip=(APP/'viewer'/f['image']).resolve();recipe=read(rp);image,log=compose_locked(recipe,APP);assert np.array_equal(np.asarray(image),np.asarray(Image.open(ip).convert('RGBA')))
        assert len(recipe['layers'])==6 and recipe['layers'][-1]['id']=='NEW-PAULDRON-above-sleeve'
        folder=(APP/recipe['layers'][-1]['source']).parent;meta=read(folder/'actual-BODY-shoulder-registration.json');assert meta['old_BODY_and_metal_underlay_retained']
        # This legacy key is misleading: compose_caps.register(aa,expanded) passed
        # actual BODY-derived metal as target. Used only for this display crop.
        cx,cy=meta['expected_guide_metal_centroid'];cx*=1254/512;cy*=1254/512;box=[int(cx)-65,int(cy)-60,int(cx)+65,int(cy)+70]
        native=[image,Image.open(APP/recipe['layers'][2]['source']).convert('RGBA'),Image.open(APP/recipe['layers'][-1]['source']).convert('RGBA')]
        board=boards[index//4];y=(index%4)*420;draw=ImageDraw.Draw(board)
        for col,(label,im) in enumerate(zip(['原六層','BODY原層','新頂層原層'],native)):
            bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);board.alpha_composite(bg.crop(box).resize((390,390),Image.Resampling.NEAREST),(col*400+5,y+30));draw.text((col*400+6,y+6),f['id']+' '+label+' ROI'+str(box),font=font,fill='white')
        pin(ip,'Originalcontrolframe');pin(rp,'Originalsixlayerrecipe');pin(folder/'actual-BODY-shoulder-registration.json','HistoricalactualBODYretentionmetadata')
        for layer in recipe['layers']:
            row=pin(APP/layer['source'],'UnmodifiedformalAIraster');assert row['sha256']==layer['sha256']
        for role,cell in recipe['source_cells'].items():
            for key in ['path','raw']:
                if key in cell:pin(APP/cell[key],'Retainedcompleteparent '+role+' '+key)
        rows.append({'id':f['id'],'phase':timeline['frames'][index]['phase'],'duration_ms':f['duration_ms'],'image':ip.relative_to(APP).as_posix(),'recipe':rp.relative_to(APP).as_posix(),'layer_order':[l['id'] for l in recipe['layers']],'control_replay_RGBA_changes':0,'old_BODY_retained':True,'BODY_source_phase':recipe.get('F06_BODY_source_phase'),'display_native_window':box,'display_registration':'Viewingonly, not sprite recentering or coordinate proof','historical_centroid_label':'expected_guide_metal_centroid','actual_centroid_basis':'R016 compose_caps.py actualBODY expandedmetal passedto register target, not3D point'})
    for i,im in enumerate(boards):im.save(BASE/'prestudy'/('NE-original-BODY-top-F0'+('1-F04' if i==0 else '5-F08')+'-3x.png'))
    pin(APP/'evidence/experiments/R016/compose_caps.py','Historicalcentroidsemanticsource');pin(APP/'action-timeline.json','Unchangedphase/timingauthority')
    for name,path in [('METHOD-used.md','METHOD.md'),('hold-before.json','runtime/generation-hold.json')]:shutil.copyfile(APP/path,BASE/'inputs'/name);row=pin(APP/path,'Currentworkingcontextsnapshot');row['copy']='inputs/'+name
    parent=APP/'evidence/experiments/R046/checkpoints/C001/inventory.json';assert sha(parent)=='85daf5bb55f797d2c6463e347042784397de41b2dded7a01dda5e04bb66a2f63';pin(parent,'Frozenprecedingtrial')
    f1=(APP/rows[0]['image']).read_bytes();assert f1==(APP/rows[7]['image']).read_bytes()
    save(BASE/'inputs/source-index.json',{'status':'PRE_CANDIDATE_PINNED','source_commit':'04c84ee8335db2716ebb23c68cd85e4855b0ab3f','version':'R016-V002','direction':'NE','frames':rows,'files':list(inputs.values()),'display':'Eachphase nativeROI displayed3x for sourceidentification only; wholeframe exports stay1254 withsamepivot','F08_F01_original_byte_equal':True,'total_duration_ms':sum(f['duration_ms'] for f in rows)})
    save(BASE/'contracts/trial-v1.json',{'id':'R047-NE-ALL8-SINGLE-CAP-SOURCE','status':'FROZEN_TRIAL','method_used':'0.32','prior_goal_turn':'PROGRESS: R045sourceattribution,R046corepartition/sequencehold andL050frozen/remote04c84eeverified','hypothesis':'Selecting eachphase retained originalBODYcap and omitting only its redundant NEW-PAULDRON source can remove the middle-only ornament discontinuity across the completeNE8phase direction while retaining sleeve joins.','case':'NEatk01 F01..F08; original745ms,1254canvas,pivot unchanged','inputs_index_sha256':sha(BASE/'inputs/source-index.json'),'inputs':list(inputs.values()),'fixed_frames':rows,'control':'Each original R016-V002sixlayer recipe','treatment':'For each verifiedphase, remove only final NEW-PAULDRON-above-sleeve layer; all other source bytes,positions andorder exact. NoR046coremask copied, no RGBedit, noalphaedit, nomove/scale.','source_identity_gate':'ExistingAstra must verify actualBODYoldcap andsleeve relationship in ALL7uniquephases before export; F08 exactreuseF01. Metadata flag alone is insufficient.','budgets':{'image_tool_calls':0,'new_raster_source_layers':0,'direction_policy_candidates':1,'logical_exposures':8,'unique_phase_images_expected':7},'program_criteria':['EverycontrolRGBA equals frozenparent','Candidate equals eachoriginalfive-layer prefix','FullRGBA difference only within thatphase top nonzeroalpha support','Pose/ground/pivot/rawfullarm/weapon sources unchanged','F08candidatefile exactF01; preserve originalnonuniformdurations','Complete8phase APNG decode exact,745ms; separate once/loop andsoftware timing','Exportrecord finalhash/readlog refers actualnewPNG, no old receipt copied'], 'art_criteria':['One coherent capsource/edge family across allphases, no innercircle absent-then-return from isolatedreplacement','No new sleeve/body gap, floatingcap, or swallowedcloth in actualthreebackgrounds','CompareF01→F08 and wrap explicitly, keep sharedpose/foot/handissues distinct','Orderedframe review andlive1xsubjective observer remain separate'],'stop':['Any unverifiedphaseidentity or replay/hash violation','Any new shoulder gap or motif discontinuity; save failedcandidate and stop instead of silently selectivephase fallback','Onepolicyexported; no perphase tune afterresult'],'statistics':'One directionpolicy candidate,8exposures withF08reuse,not8independentgenerationattempts. Calls0. Program/AI/owner accepted separate.','not_claimed':['Physicalanatomycorrectness','Fullother7direction acceptance','Humanowner artacceptance','Live1x motionperception from staticimages'],'next':'If allphase sourcepolicy useful, validate otherdirection source/topology perphase rather than blanket6to5layer rule.'})
    print('R047_NE8_PREPARED',len(inputs),sha(BASE/'contracts/trial-v1.json'))

if __name__=='__main__':main()
