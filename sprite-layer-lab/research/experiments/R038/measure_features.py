"""Lock actual native observations first; derive descriptive projected extents."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,math
BASE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write('\n')


def main():
    values={'F02-common':([559,533],4,[574,337],5),'F03-CONTROL':([579,412],4,[525,198],3),
        'F03-CANDIDATE':([579,411],4,[525,198],3),'F04-common':([676,494],5,[733,335],5)}
    obs={'id':'R038-NATIVE-UNMARKED-OBSERVATIONS','source':'Actual existing /root/astra_art_review response;root transcription',
        'canvas':[1254,1254],'coordinate_origin':'Top-left','blind':False,'measurement_grade':'DESCRIPTIVE_ONLY','frames':{}}
    for name,(root,r1,tip,r2) in values.items():
        obs['frames'][name]={'raw_sha256':sha(BASE/'inputs'/(name+'.png')),
            'blade_root':{'xy':root,'uncertainty_radius_px':r1,'feature_kind':'VISIBLE_BLADE_ROOT_CENTER_AT_GUARD'},
            'tip':{'xy':tip,'uncertainty_radius_px':r2,'feature_kind':'VISIBLE_BLADE_TIP'}}
    p=BASE/'reviews/astra-unmarked-observations.json';save(p,obs)
    save(BASE/'checks/observation-lock.json',{'status':'LOCKED_BEFORE_FEATURE_METRICS','observations_sha256':sha(p),
        'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'source_png_hashes':{k:v['raw_sha256'] for k,v in obs['frames'].items()},
        'later_point_tuning':False,'pixel_statistics_computed_earlier':'Only common-window temporalL1 isolation; no featurepositions or featuregrades werecomputed'})
    report={'id':'R038-DESCRIPTIVE-BLADE-PROJECTION','observations_sha256':sha(p),'frames':{},'anatomical_length_verdict':'NOT_INFERRED',
        'motion_or_source_adoption_verdict':'NOT_FROM_THESE_LENGTHS','no_fit':True}
    for name,row in obs['frames'].items():
        a,b=row['blade_root'],row['tip'];length=math.dist(a['xy'],b['xy']);radius=a['uncertainty_radius_px']+b['uncertainty_radius_px']
        phase=name[:3];guide=read(BASE/'inputs'/(phase+'-guide-landmarks.snapshot.json'))['projected_joints'];nominal=math.dist(guide['guard'],guide['tip'])*1254/512
        report['frames'][name]={'visible_blade_root_to_tip_px':length,'uncertainty_interval_px':[max(0,length-radius),length+radius],
            'guide_guard_to_tip_projection_px':nominal,'comparison':'Different landmark semantics:visibleblade-root versus3Dguardanchor; values not directly graded or divided into a proportionpass',
            'feature_extent_can_change_due_to_view_and_pose':True,'blade_surface_width_or_style':'Not measured by endpointlength'}
    report['candidate_vs_control_F03']={'tip_observation_equal':True,'tip_pixels_outside_changed_window':True,
        'blade_root_observation_center_delta_px':1,'combined_root_annotation_radius_px':8,'decision':'Cannot infer a real1pxmotion from overlapping uncertainestimates; oldsourcealignment UNKNOWN unchanged'}
    save(BASE/'checks/visible-feature-report.json',report)
    save(BASE/'reviews/astra-sequential-review.json',{'source':'Actual existing /root/astra_art_review response;root transcription',
        'evidence_actually_viewed':'Four unmarkednative1254PNGs,light/navy/teal orderedfullframes andfixedupperbodycrop',
        'direct_realtime_motion_viewed':False,'subjective_1x_stutter':'UNKNOWN',
        'candidate_only_detached_grip_broken_blade_or_wrist_shift':'NOT_OBSERVED_IN_REVIEWED_ORDERED_STILLS',
        'shared_F03_difference':'Narrowerbladeappearance, straighterlightboundary, sharperhand/bracerink thanF02/F04; more apparent inupperbodycropthan512wholecanvas',
        'F02_to_F03':'Bothlift fromshoulderbesidehead to overhead andtipmovesupperleft; guard becomes thinner/sharper. Bfingerscovermorelowerguardbutstayjoined.',
        'F03_to_F04':'Bothmovegripforehead andbladeupperright, torso lowers andleadfootsteps. F04 heavieroutline/highlightreturns; no B-only oppositetip or wristseparationobserved.',
        'shared_ground':'Sole-to-fixedline samebetween groups;3poses insufficient forloadbearing/slip','matte':'No B-only continuoushand/bladehalo in reviewed3backgrounds',
        'unknowns':['R036guardright/cuffalignment','fullarmlength','internalgraspaxis','direct1xmotionfeeling','freehand/boots'],
        'production_composite_allowed':False,'owner_acceptance':'NOT_REVIEWED'})
    print(json.dumps({'status':'NATIVE_OBSERVATIONS_LOCKED_AND_DESCRIPTIVE_FEATURES_DERIVED','points':8,'art_quality_grades':0}))


if __name__=='__main__':main()
