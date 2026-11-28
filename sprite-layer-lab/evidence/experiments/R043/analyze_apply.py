"""Inspect exact raw first; apply only supported source through locked 2D layers."""
from pathlib import Path
import argparse,hashlib,json,sys
import numpy as np
from PIL import Image
from blade_core import canonical_source,candidate_support_report,native_support_report,split_slot
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];JOB=BASE/'attempts/R043-SE-F02-VISIBLE-BLADE-A01'
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def pixels(p):return np.array(Image.open(p).convert('RGBA'))
def inspect():
    exact=read(BASE/'checks/CANDIDATE-full-artifact-path.json');raw=JOB/'raw.png';assert exact['raw_sha256']==sha(raw) and exact['original_and_raw_bytes_equal']
    image=Image.open(raw);bands=list(image.getbands());report={'raw_sha256':sha(raw),'native_dimensions':list(image.size),'native_bands':bands,'requested_canvas_conformant':image.size==(1254,1254),'canonicalization':'WholecanvasNEAREST only; raw kept unchanged','image_calls':1}
    if 'A' in bands:
        alpha=np.asarray(image.getchannel('A'));report.update(native_alpha_min=int(alpha.min()),native_alpha_max=int(alpha.max()),native_zero_alpha_pixels=int((alpha==0).sum()),native_partial_alpha_pixels=int(((alpha>0)&(alpha<255)).sum()))
    try:
        m=np.asarray(Image.open(BASE/'inputs/replacement-slot1254.png'))>0;root=np.asarray(Image.open(BASE/'inputs/deliberate-root-occlusion1254.png'))>0
        native_support=native_support_report(image,m,root);report['native_source_support']=native_support
        canonical=canonical_source(image);a=np.array(canonical);support=candidate_support_report(a,m,root);report['source_support']=support;report['native_transparency_request_supported']=bool(report.get('native_zero_alpha_pixels',0)>0);report['format_and_extent_supported']=bool(native_support['support_gate_passed'] and support['support_gate_passed'] and report['native_transparency_request_supported']);canonical.save(BASE/'layers/CANDIDATE-full-blade-canonical1254.png');report['canonical_sha256']=sha(BASE/'layers/CANDIDATE-full-blade-canonical1254.png')
    except ValueError as error:report.update(format_and_extent_supported=False,format_error=str(error))
    save(BASE/'checks/raw-source-report.json',report);print(json.dumps(report,ensure_ascii=True))
def apply():
    report=read(BASE/'checks/raw-source-report.json');review=read(BASE/'reviews/astra-source.json');assert report['format_and_extent_supported'] and review['source_identity_supported'] and review['source_complete_supported']
    points=review['raw_canonical_points'];measurements={}
    for name,target,tol in [('base',[559,533],8),('tip',[574,337],10)]:
        point=points[name];assert point['status']=='OBSERVED' and len(point['xy'])==2
        distance=float(np.linalg.norm(np.array(point['xy'])-target));measurements[name]={'kind':point['kind'],'nominal_center_distance_px':distance,'nominal_limit_px':tol,'estimated_radius_px':point['radius'],'scope':'Nominal visiblelocation proxyonly; not exactgeometry or physical3D pass'};assert distance<=tol
    m=np.asarray(Image.open(BASE/'inputs/replacement-slot1254.png'))>0;p=np.asarray(Image.open(BASE/'inputs/visible-body-protection1254.png'))>0;control=pixels(BASE/'inputs/F02-original1254.png');body=pixels(BASE/'layers/F02-original-BODY-cleanplate1254.png');blade=pixels(BASE/'layers/CANDIDATE-full-blade-canonical1254.png');assert sha(BASE/'layers/CANDIDATE-full-blade-canonical1254.png')==report['canonical_sha256']
    assert candidate_support_report(blade,m,np.asarray(Image.open(BASE/'inputs/deliberate-root-occlusion1254.png'))>0)['support_gate_passed']
    parts=split_slot(control,body,blade,m,p);layers=[]
    for key,name in [('outside','ORIGINAL-outside-blade-slot'),('body_slot','ORIGINAL-BODY-revealed'),('blade_slot','NEW-BLADE-visible')]:
        path=BASE/'layers'/(name+'1254.png');Image.fromarray(parts[key]).save(path);layers.append({'id':name,'role':'FORMAL_AI_ART','source':path.relative_to(APP).as_posix(),'sha256':sha(path),'paste_xy':[0,0]})
    parent=read(BASE/'inputs/F02-current-recipe.snapshot.json');recipe={'id':'R043-CANDIDATE-SE-F02','canvas':[1254,1254],'pivot':parent['pivot'],'layers':layers,'forbidden_guide_raster_sha256':parent['forbidden_guide_raster_sha256'],'owner_acceptance':'NOT_REVIEWED','historical_parent_recipe':{'source':'evidence/experiments/R016/composites/R016-V002/SE-F02.json','sha256':sha(BASE/'inputs/F02-current-recipe.snapshot.json'),'scope':'HISTORICAL_INPUT_ONLY_NO_INHERITED_FINAL_HASH_OR_READLOG'},'derived_planes':{'outside':'Originalfinal zero inside slot','body_slot':'OriginalBODY zero outside slot','blade_slot':'ExactcandidateRGBA inside slot; deliberately hidden root kept in fullraw','slot_sha256':sha(BASE/'inputs/replacement-slot1254.png')},'source_raw_sha256':sha(JOB/'raw.png'),'diagnostic_only':True}
    recipe['forbidden_guide_raster_sha256']=sorted(set(recipe['forbidden_guide_raster_sha256'])|set(read(BASE/'checks/guide-support.json')['forbidden_final_raster_hashes']))
    sys.path.insert(0,str(APP/'tools'));from export_locked_frame import compose_locked
    final,log=compose_locked(recipe,APP);arr=np.asarray(final);assert np.array_equal(arr,parts['final']);assert np.array_equal(arr[~m],control[~m]);assert log['guide_raster_reads']==0
    out=BASE/'composites/F02-CANDIDATE.png';final.save(out);recipe.update(final_sha256=sha(out),raster_reads_in_local_export=log['raster_reads'],guide_raster_reads=0);save(BASE/'composites/F02-CANDIDATE.json',recipe)
    save(BASE/'checks/application.json',{'status':'PASS_MECHANICAL_ONLY','slot_pixels':int(m.sum()),'changed_RGBA_pixels':int(np.any(arr!=control,axis=2).sum()),'changed_alpha_pixels':int((arr[:,:,3]!=control[:,:,3]).sum()),'outside_slot_RGBA_changes':0,'original_BODY_source_unchanged':True,'guard_seam':'Original3pxband retained; mixedAAownershipUNKNOWN','complete_generated_raw_kept':True,'source_location_proxies':measurements,'recipe_replay_changed_pixels':0,'guide_raster_reads':0,'final_sha256':sha(out),'art_acceptance':'NOT_REVIEWED'})
    print(json.dumps({'status':'CANDIDATE_APPLIED_MECHANICAL_ONLY','final_sha256':sha(out),'outside_slot_RGBA_changes':0}))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('step',choices=['inspect','apply']);args=parser.parse_args();inspect() if args.step=='inspect' else apply()
