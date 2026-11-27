"""Lock source identities and planned support before measuring source widths."""
from pathlib import Path
import hashlib,json,itertools
import numpy as np
from PIL import Image,ImageDraw
from width_core import axis,endpoint_offsets
BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(path,value):
    with path.open('x',encoding='utf-8') as out:json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')

def main():
    old=read(BASE/'inputs/native-axis-observations.snapshot.json')['frames'];frames={}
    rectangles={'F02':[500,380,630,500],'F03':[480,240,630,365],'F04':[630,350,780,475]}
    for frame,key in [('F02','F02-common'),('F03','F03-CANDIDATE'),('F04','F04-common')]:
        ob=old[key];root=np.array(ob['blade_root']['xy'],float);tip=np.array(ob['tip']['xy'],float);rect=rectangles[frame]
        points=[];im=Image.open(BASE/'inputs'/(frame+'-component1254.png')).convert('RGBA');board=Image.new('RGBA',im.size,(42,47,58,255));board.alpha_composite(im);draw=ImageDraw.Draw(board)
        for fraction in [.35,.5,.65]:
            for da,db in itertools.product(endpoint_offsets(ob['blade_root']['uncertainty_radius_px']),endpoint_offsets(ob['tip']['uncertainty_radius_px'])):
                a,b,u,n,_=axis(root+da,tip+db);center=a+fraction*(b-a);points.extend([center-48*n,center+48*n])
            a,b,u,n,_=axis(root,tip);center=a+fraction*(b-a);ends=[tuple(center-48*n),tuple(center+48*n)];draw.line(ends,fill=(55,235,210,255),width=1);draw.text(tuple(center+49*n),str(fraction),fill='white')
        pts=np.asarray(points);within=bool((pts[:,0]>=rect[0]).all() and (pts[:,0]<rect[2]).all() and (pts[:,1]>=rect[1]).all() and (pts[:,1]<rect[3]).all())
        draw.rectangle([rect[0],rect[1],rect[2]-1,rect[3]-1],outline=(255,185,65,255),width=1);draw.line([tuple(root),tuple(tip)],fill=(245,100,120,255),width=1)
        board.convert('RGB').save(BASE/'previews'/(frame+'-planned-support1254.png'))
        board.crop(rect).resize(((rect[2]-rect[0])*4,(rect[3]-rect[1])*4),Image.Resampling.NEAREST).convert('RGB').save(BASE/'previews'/(frame+'-planned-support-crop.png'))
        frames[frame]={'observation_key':key,'root':root.tolist(),'tip':tip.tolist(),'root_radius':ob['blade_root']['uncertainty_radius_px'],'tip_radius':ob['tip']['uncertainty_radius_px'],'search_rect_half_open':rect,'planned_endpoints_bbox':[pts.min(axis=0).tolist(),pts.max(axis=0).tolist()],'all_81x3_profiles_inside_rectangle':within,'final_sha256':sha(BASE/'inputs'/(frame+'-final1254.png')),'component_sha256':sha(BASE/'inputs'/(frame+'-component1254.png'))}
        assert within
    contract={'id':'R040-TRANSVERSE-WIDTH-v1','status':'PREREGISTERED_PENDING_SOURCE_REGION_REVIEW','lab':'layer','method_used':'0.28','action':'atk01','direction':'SE','frames':frames,
      'hypothesis':'The F02/F03/F04 apparent blade-width change may be explained by unchanged 3D blade projection. Compare projected geometry and pre-occlusion source alpha without fitting either source.',
      'changed_factor':'Measurement lane: projected mesh triangle union versus source component alpha; same source frames, fixed camera and native canvas. No artistic edit or fresh generation.',
      'scope':'Layer geometry and cross-frame consistency diagnostic; not independent anatomy or whole-pose experiment.',
      'fractions':[.35,.5,.65],'alpha_thresholds':[64,128,192],'nominal_alpha':128,'search_span_native_px':48,'sampling_step_native_px':.125,'edge_compatibility_tolerance_px':1,
      'component_rule':'Only unique run within entire preconfirmed blade-only search rectangle, both edges strictly inside finite window; origin may be outside. Multiple runs, window truncation or unconfirmed region UNKNOWN.',
      'composite_rule':'Run containing origin; component also contains origin; each edge compared with component at same threshold. Delta>1px UNKNOWN on that side, whole width UNKNOWN if either unknown. Compatible alpha does not exclude coincident other layers.',
      'endpoint_sensitivity':'9 offsets (zero+8 radius-circle points) each endpoint, 81 pairs per frame/fraction/threshold. Recompute axes and finite windows. Report finite tested ranges and all unknown counts, not confidence interval or continuous bound.',
      'geometry_rule':'Original camera_project on all blade triangles, 3D base center = mean(vertices[0:4]), tip=vertices[8]. Triangle union authoritative; convex hull only cross-check. Disconnected union UNKNOWN. Blade thickness retained.',
      'coordinate_caveat':'Image samples are integer pixel centers; old geometric projection uses continuous canvas coordinates and renderer samples x+.5. No fit/half-pixel shift applied; width is translation-invariant but edge sampling retains this convention limitation.',
      'semantic_caveat':'Visible blade-root center at guard is not exactly mesh base-center. Corresponding fractional sections are diagnostic proxies, not proven same material slice. Alpha includes ink and AA; mesh has no ink.',
      'decision_rule':'Describe per-frame widths/ranges and trend ordering. No prespecified physical-width artistic acceptance tolerance, so no pass/fail claim. Projection alone insufficient only within measured sources/policies, not unique diagnosis of blade roll, physical width, or style.',
      'controls':['rotated known rectangle','edge-on thickness','gapped triangle union versus hull','fractional alpha','origin outside unique run','finite window truncation','one-sided attached hair','unconfirmed region'],
      'budget':{'image_calls':0,'new_generated_candidates':0,'retries':0},'stop_conditions':['No new generation','Unconfirmed identity or clipping stays UNKNOWN','Stop and append amendment if coordinate/source assumptions change'],
      'role_models':{'Luna_requested':'gpt-6-luna','Luna_called':False,'backing_image_model':'UNKNOWN','Astra':'Existing /root/astra_art_review only'},
      'input_provenance_sha256':sha(BASE/'checks/input-provenance.json'),'source_code_sha256':sha(BASE/'width_core.py')}
    save(BASE/'contracts/trial-v1.json',contract)
    save(BASE/'reviews/astra-method-before-data.json',{'status':'PRE_DATA_POLICY_APPROVED','source':'Existing /root/astra_art_review delivered response; root transcription','blind':False,'source_images_seen':6,'width_results_seen':False,'observations':['F02 .35 composite near hair; component blade-only midslices can avoid whole-character alpha contamination','F03 all midslices blade-only, include outer ink','F04 midslices blade-only, soft alpha requires 64/128/192 sensitivity'], 'approved_rules':['unique component run with both ends inside preconfirmed search region even if origin outside','final run containing origin and per-side 1px consistency only','81 pairs recompute axes; finite tested ranges not confidence bounds','triangle union checks hull gap'], 'still_pending':'Review complete search rectangles, not just nominal lines'})
    print(json.dumps({'status':'PLAN_LOCKED_PENDING_REGIONS','frames':frames,'trial_sha256':sha(BASE/'contracts/trial-v1.json')},ensure_ascii=True))
if __name__=='__main__':main()
