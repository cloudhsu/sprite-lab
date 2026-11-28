"""Pin all64 cells and the exact two-direction selection before integration."""
from pathlib import Path
import hashlib,json,copy,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
DIRS=['N','NE','E','SE','S','SW','W','NW']
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    assert not (BASE/'contracts/trial-v1.json').exists()
    for name in ['inputs','contracts','checks','reviews','composites','sequences','previews','atlases']:(BASE/name).mkdir(exist_ok=True)
    cat=read(APP/'viewer/catalog.json');versions={v['id']:v for v in cat['versions']};original=versions['R016-V002'];timeline=read(APP/'action-timeline.json');catalog=read(APP/'action-catalog.json');action=next(v for v in catalog['actions'] if v['id']=='atk01');assert action['frame_count']==8 and action['loop'] is False
    topology=read(APP/'evidence/experiments/R048/inputs/source-index.json')['topology_frames'];files={};frames=[];pivots=[]
    def pin(p,role):
        key=p.relative_to(APP).as_posix();files.setdefault(key,{'path':key,'sha256':sha(p),'bytes':p.stat().st_size,'role':role});return files[key]
    parents=[]
    for name,count,expected in [('R047',124,'79fdeaa104028880889e9a6bb9cd324f56e4a974254532083137278eb62fbf45'),('R049',73,'5f3c3462c776b63ee148cced4838969bf446a4f1b68acdf4dc6f7b51519a74d7'),('R050',122,'6c10ed8ae0c19d354b7b66e018dcffbd7b805531bac08d0be9aac68e0fbf4afe')]:
        folder=BASE.parent/name;p=folder/'checkpoints/C001/inventory.json';assert sha(p)==expected;iv=read(p);assert len(iv['files'])==count
        for row in iv['files']:assert sha(folder/row['path'])==row['sha256']
        pin(p,'Frozen selected-policy lineage');parents.append({'round':name,'files':count,'inventory_sha256':expected})
    for direction in DIRS:
        selected_id='R047-SINGLE-SOURCE' if direction=='NE' else 'R050-POLICY' if direction=='NW' else 'R016-V002';selection=versions[selected_id]['directions'][direction]
        for i,control in enumerate(original['directions'][direction]['frames']):
            selected=selection['frames'][i];key=f'F{i+1:02}';assert control['id']==selected['id']==key;assert control['duration_ms']==selected['duration_ms']==timeline['frames'][i]['duration_ms']
            entries={}
            for group,frame in [('CONTROL',control),('INTEGRATED',selected)]:
                rp=(APP/'viewer'/frame['composition_record']).resolve();ip=(APP/'viewer'/frame['image']).resolve();recipe=read(rp);assert recipe['canvas']==[1254,1254]
                pin(rp,'Locked '+group+' recipe');pin(ip,'Expected '+group+' PNG')
                for layer in recipe['layers']:assert pin(APP/layer['source'],'Unmodified formal art source or frozen derivedsource')['sha256']==layer['sha256']
                for cells in [recipe.get('source_cells',{}),recipe.get('parent_source_cells',{})]:
                    for role,cell in cells.items():
                        if isinstance(cell,dict):
                            for field in ['path','raw']:
                                if field in cell:pin(APP/cell[field],'Complete historical parent '+role+' '+field)
                if recipe.get('complete_RIGHT_source_preserved'):pin(APP/recipe['complete_RIGHT_source_preserved'],'Complete unoccluded RIGHT parent')
                for layer in recipe.get('unscoped_source_layers',[]):pin(APP/layer['source'],'Historical unscoped parent')
                entries[group]={'recipe':rp.relative_to(APP).as_posix(),'image':ip.relative_to(APP).as_posix(),'sha256':sha(ip),'layers':copy.deepcopy(recipe['layers']),'layer_count':len(recipe['layers']),'forbidden_guide_raster_sha256':recipe.get('forbidden_guide_raster_sha256',[]),'canvas':recipe['canvas'],'pivot':recipe['pivot']};pivots.append(tuple(recipe['pivot']))
            motion=control['motion_reference'];assert motion['root_motion_owner']=='RUNTIME' and motion['canvas']==[1254,1254] and motion['pivot']==entries['CONTROL']['pivot'] and motion['ground_y']==motion['pivot'][1]
            assert entries['INTEGRATED']['pivot']==entries['CONTROL']['pivot']
            scene=(APP/'viewer'/control['scene_mesh']).resolve();pin(scene,'Retained3Dcomparison metadata, notRGBA');t=next(v for v in topology if v['direction']==direction and v['id']==key)
            frames.append({'direction':direction,'id':key,'phase':timeline['frames'][i]['phase'],'focal':timeline['frames'][i]['focal'],'duration_ms':timeline['frames'][i]['duration_ms'],'selected_version':selected_id,'selection_status':'EXISTING_VALIDATED_SHOULDER_POLICY' if direction in ['NE','NW'] else 'ORIGINAL_ART_RETAINED_NOT_NEW_IMPROVEMENT','groups':entries,'motion_reference':copy.deepcopy(motion),'scene_mesh':scene.relative_to(APP).as_posix(),'display_native_window':t['display_native_window'],'historical_direction_note':original['directions'][direction].get('note'),'historical_frame_note':control.get('note')})
    assert len(frames)==64 and len(set(pivots))==1 and pivots[0]==(627.0,959.7679596858778)
    totals={g:sum(v['groups'][g]['layer_count'] for v in frames) for g in ['CONTROL','INTEGRATED']};unique={g:len({v['groups'][g]['sha256'] for v in frames}) for g in totals};assert totals=={'CONTROL':327,'INTEGRATED':312} and unique=={'CONTROL':56,'INTEGRATED':56}
    for d in DIRS:
        rows=[v for v in frames if v['direction']==d]
        for g in totals:assert rows[0]['groups'][g]['sha256']==rows[-1]['groups'][g]['sha256'] and len({v['groups'][g]['sha256'] for v in rows})==7
        if d not in ['NE','NW']:assert all(v['groups']['CONTROL']==v['groups']['INTEGRATED'] for v in rows)
    for name,path in [('METHOD-used.md','METHOD.md'),('hold-before.json','runtime/generation-hold.json'),('action-catalog-used.json','action-catalog.json')]:shutil.copyfile(APP/path,BASE/'inputs'/name);pin(APP/path,'Current authority snapshot')['copy']='inputs/'+name
    for path in ['action-timeline.json','actors.json','viewer/motion-reference.js','evidence/decisions/FB-056-motion-ground-reference.md']:pin(APP/path,'Role/motion/phase reference authority')
    save(BASE/'inputs/source-index.json',{'source_commit':'849f35a0588ca96ae2d9585c63e58909baed4f03','frames':frames,'files':list(files.values()),'parent_checkpoints':parents,'layer_placements':totals,'unique_contents_per_group':unique,'unique_contents_union':len({v['groups'][g]['sha256'] for v in frames for g in totals}),'pivot':list(pivots[0]),'selection':'NE R047, NW R050, other6 unchangedR016','new_raster_sources':0})
    save(BASE/'contracts/trial-v1.json',{'id':'R051-EIGHT-DIRECTION-CONDITIONAL-INTEGRATION','status':'FROZEN_TRIAL','method_used':'0.36','previous_goal_turn':'PROGRESS: R049localrepair,R050fullNWcandidate,L053,remote849f35a verified','hypothesis':'The two verified direction policies can coexist with six explicitly retained originaldirections, preservingperphase source/occlusion/timing while exposing remainingcrossdirection artissues inone reproducible64cell bundle.','inputs_index_sha256':sha(BASE/'inputs/source-index.json'),'inputs':list(files.values()),'fixed':'Exact selectedsourceRGBA/xy/order,1254canvas,pivot,groundreference,completeparents,phaseauthority. No newmask/order/art/position changes inthisround.','factor':'Only which alreadyfrozen direction version feeds thebundle; original64control vs NE R047/NW R050/other6original. Not2newdirectionexperiments or64newartattempts.','budgets':{'image_calls':0,'new_raws':0,'new_raster_source_layers':0,'new_art_frame_candidates':0,'integration_bundles':1,'control_exposures':64,'integrated_exposures':64,'retunes':0},'counts_expected':{'layer_placements_CONTROL':327,'layer_placements_INTEGRATED':312,'logical_exposures_per_group':64,'unique_contents_per_group':56,'unique_contents_union':70,'unchanged_direction_exposures':48,'changed_direction_exposures':16},'playback':{'action':'atk01','product_loop':False,'main_viewer_mode':'once','durations_ms':[90,90,140,65,65,95,110,90],'total_ms':745,'F08_byte_reuses_F01':True,'diagnostic_loop_separate':True,'diagnostic_boundary_samepose_ms':180,'once_software_stop':'StopafterF08configured exposure; extraF01mustnotbe displayed','world_displacement':'RUNTIME_OWNED_NOT_BAKED','ground_reference':'Fixedpivoty, notsole-contact truth'},'exports_expected':{'native_composition_PNGs':128,'integrated_native_4x2_atlases':8,'APNG_512_files':32,'APNG_modes':['once_num_plays1','diagnostic_loop_num_plays0'],'decoded_APNG_exposures':256},'program_criteria':['All128freshtransparent compositions wholeRGBA equal selectedsource PNGs','Six retaineddirections integrated/control wholeRGBA/bytes identical;NE/NWexactfrozen selectedPNG','F08actualfilecopyF01all16group/directions;56contents each,70union fromactualhashes','All64pergroup preservephaseorder,each745ms andfixedpivot/ground;noextra bakedworldmotion','Allreadsource roles/hashes valid,guideRGBAreads0;reportguardlimitsforproxyalreadyinsideart','Eightatlas64tiles equalnativeintegratedframes','Onceanddiagnosticloop APNGnumplays,durations,8RGBAframes decodeexact','Viewerall8directions64framespergroup,actual1xoncephaseorder/terminalstateandseparateloopmode','OriginalR01664files/catalogentry, selectedparents andhold unchanged'], 'AI_review_scope':{'cells':'56uniqueorderedposes,8F08reuses; reviewbothperdirectionandcrossdirectionsamephase','fields':['shouldercap/sleevejoin/design','weaponarmshoulderelbowwrist','grip/hilt/blade visibleaxis','freehand/thumborpalmevidence','boots/groundline visibleplacement','wholebodymotionphase'], 'statuses':['VISIBLE_SUPPORT','VISIBLE_DEFECT','UNKNOWN_OCCLUDED','UNKNOWN_INSUFFICIENT_DETAIL'],'not_infer':'Do notassignhandednesswithoutvisiblethumb/palm/fingersequence. Occludedblade/limbs unknown;fixedgroundnotweightbearingproof.'},'quality_handling':'Inheriteddefectsandunknowns remainvisible inreviewmatrix; donotomitweakdirections orlabelall64accepted. Newselection/replayregression stopsintegrationpromotion; diagnosticfailure retained.','stop':['Any input/replay/timing/pivot/sourceviolation','Unexpectednewpixelchangevs selectedfrozenversion','Onlyonebundle; no selectionretuning aftervisualresults'],'not_claimed':['Six retaineddirections improved','All56anatomy orphysicalperspectivecorrect','Live1x perceptualquality fromsoftwaretrace','Owneracceptance'], 'owner_review':{'status':'NOT_REVIEWED'},'generation_hold':'Activeunchanged, noLunacall orR043retry','journal':'Assessnewtopicafterall-directionreview. Integrationcoverageseparatefromartacceptance; onlywriteifactualevidenceaddsnewlesson.'})
    print(json.dumps({'status':'R051_PREREGISTERED','source_files':len(files),'cells':64,'unique':unique,'layer_placements':totals,'union_unique':len({v['groups'][g]['sha256'] for v in frames for g in totals}),'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))

if __name__=='__main__':main()
