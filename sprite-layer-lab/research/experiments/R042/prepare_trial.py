"""One transparent full-blade source, preserving original seam and full parents."""
from pathlib import Path
import hashlib,json,shutil
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    assert read(BASE/'reviews/astra-clearance.json')['status']=='CLEARANCE_AND_SLOT_APPROVED_PENDING_EXACT_GENERATION_PREFLIGHT'
    shutil.copyfile(BASE/'inputs/F02-original1254.png',BASE/'inputs/01-F02-coordinate-master1254.png')
    Image.open(BASE/'inputs/replacement-slot1254.png').convert('RGBA').save(BASE/'inputs/02-visible-blade-allowed-slot1254.png')
    Image.open(BASE/'inputs/F03-steel-style8x13.png').resize((256,416),Image.Resampling.NEAREST).save(BASE/'inputs/03-steel-material-only32x.png')
    Image.open(BASE/'inputs/F02-original1254.png').crop((515,315,615,575)).resize((400,1040),Image.Resampling.NEAREST).save(BASE/'inputs/04-original-F02-blade-guard-context4x.png')
    y,x=np.mgrid[:1254,:1254];guard=np.array([[549,535],[557,534],[561,532],[565,532],[568,530]],float);xx=np.arange(1254);cut=np.interp(xx,guard[:,0],guard[:,1]);cut[xx<549]=535+(xx[xx<549]-549)*(-1/8);cut[xx>568]=530+(xx[xx>568]-568)*(-2/3);cut-=3
    root=(x>=534)&(x<579)&(y>=cut[None,:])&(y<542);Image.fromarray((root*255).astype('uint8')).save(BASE/'inputs/deliberate-root-occlusion1254.png')
    jobid='R042-SE-F02-VISIBLE-BLADE-A01';job=BASE/'attempts'/jobid;job.mkdir()
    prompt='''Generate ONE isolated replacement STEEL BLADE for an existing 2D game sprite. Output a real transparent RGBA PNG on the ENTIRE 1254x1254 canvas. The blade is a small part at its ORIGINAL ABSOLUTE POSITION, not an object centered or fitted to the canvas. Leave the rest genuinely transparent. Do not output a character, hand, crossguard, grip, pommel, ground, shadow, text, arrows, colors from masks, or a background.

Reference1 is the original F02 white-haired swordsman's pose and ABSOLUTE COORDINATE MASTER. Use only its blade orientation and size: the visible blade base enters the crossguard near pixel (559,533); the tip is near (574,337), with top-left canvas origin. The blade runs almost upward with a small rightward lean, about197 pixels from base to tip. Keep these two locations and this F02 orientation. Do not copy an adjacent frame's angle. Do not move, rotate, recenter, scale-to-fit, crop, or enlarge the blade. The emitted blade should be complete to its base, including the small lower part that will be hidden under the original guard seam.

Reference2 is a same-canvas INSTRUCTION MASK, not artwork. White indicates the allowed visible replacement region; black is protected. Root occlusion is intentional: the original guard and its narrow upper seam remain from the old sprite. Make a coherent blade whose base will join naturally behind that existing seam. Do not generate the guard or fingers to solve the join. Keep the tip and two outside edges complete; do not cut the blade against the mask. If a shape cannot fit, preserve the actual shape rather than inventing a straight mask boundary.

Reference3 is a nearest-neighbor32x enlargement of an actual8x13 steel sample from the adjacent frame, MATERIAL ONLY: clean light-silver and cool-gray two-face cel shading, clear value division and fine, coherent dark ink. It has no pose, width, anatomy or size authority. Redraw the TWO OUTER EDGES and the blade-face shading together, using slender straight-sword design, consistent neutral lighting, and simple readable two-tone faces. Do not merely recolor the old soft blade interior or preserve its wide blurred ink. Do not hard-copy another frame's measured width. Avoid painterly gradients, broken highlight streaks, extra outlines, glow, motion trails and textured metal.

Reference4 is a4x nearest-neighbor crop of the ORIGINAL F02 blade and protected guard for close reading of this pose's entry and outline. It is context, not a new output canvas. Return only the isolated blade in the full original1254x1254 coordinate system, with smooth natural alpha edges, no checkerboard or opaque fill. Exactly one image.'''
    (job/'prompt.txt').write_bytes(prompt.encode())
    roles=[('01-F02-coordinate-master1254.png','OriginalF02 poseandcanvas, notcharacteroutput'),('02-visible-blade-allowed-slot1254.png','Whitevisiblebladeslot, blackprotected, instructiononly'),('03-steel-material-only32x.png','Steelmaterialonly8x13 nearest32x; nooutlineorposeauthority'),('04-original-F02-blade-guard-context4x.png','OriginalF02sameposeguardentry, crop4xnotoutputcanvas')]
    refs=[{'path':str(BASE/'inputs'/n),'sha256':sha(BASE/'inputs'/n),'role':role} for n,role in roles]
    save(job/'tool-packet.json',{'prompt':prompt,'referenced_image_paths':[r['path'] for r in refs],'transparent_background':True})
    trial={'id':'R042-F02-VISIBLE-BLADE-v1','status':'FROZEN_TRIAL','method_used':'0.29','lab':'layer','action':'atk01','direction':'SE','frame':'F02','job_ids':{'CANDIDATE':jobid},
      'hypothesis':'Redrawing visibleblade outercontours andtwofacematerial together can reduce oldF02/newF03style discontinuity without partialinteriormask seams. Not isolating contour versusmaterial effects.',
      'control':'Unchanged originalF02 +sameF03B/F04','candidate':'One isolated transparentcompleteblade raw; active visiblepartabove preservedold3pxguardseam, fullraw andoldcompleteRIGHT retained',
      'budgets':{'total_image_calls':1,'per_job':1,'automatic_retry':0},'fixed':['Guard/grip/arm/body/boots/canvas/pivot from original','ObservedF02base[559,533]r4,tip[574,337]r5','OriginalBODYcleanplate, no newhairpaint','SameF03B/F04and90/140/65ms for laterthreeframecomparison'],
      'changed_factors':['Complete exposedbladecontour','BladefaceRGB/alpha fromnewsource'],'causal_scope':'A combined artintervention, not isolated width or shading effect',
      'requested_canvas_prompt_only':[1254,1254],'explicit_size_tool_parameter':False,'mapping':'Square wholecanvasNEAREST to1254 only; raw preserved, no objectfit/perpartscale; nonsquare orno nativeA refuse',
      'source_gate':{'significant_alpha_threshold':40,'nonroot_significant_pixels_outside_slot_required':0,'root_occlusion_mask':'inputs/deliberate-root-occlusion1254.png','low_alpha_outside':'Recordall1..39pixels, visualAAclipping stillrequired; notautopass','native_transparency':'Require nativeA and realzero-alpha background; noalpha normalization','identity':'Bladeonlysource, fulltip/twoedges; newhands/guard/extraobjects reject orUNKNOWN','location':'AIobserve rawbase/tipbeforecomparison; baseclearancewithin8px andtipwithin10px ofauthorednominalrequired fordiagnosticapplication; unknownpoints refuse','length':'Recordsourcebase-tipvsoldvisibleaxis, distinctrootsemantics; not physical3Dacceptance'},
      'composition':'Freshcanvas threeplanes: ORIGINALoutside-slot, originalBODYwithin-slot, candidateBLADEwithin-slot. Original3pxrootband/guardandalloutsideRGBAexact. No silentlycropping significant offslot source, noinversealpha, no guideRGB.',
      'mechanical':['Original3layerandcurrent6layerreplay0','Removal/restoration identityreviewapproved','Oldblade reinsert0','Otherfivecurrentlayersalpha0inslot','AllBODYsourcepixelsoriginal','OutsideRGBAexact','Freshrecipehash/readlogs andexactreplay'],
      'visual':['No silverstep/doubleink/notch atoldguardseam','No straightmaskcutnearwhitehair','No residualoldtip/oldlongink','Twofacematerialcontinuous','Originalpose/root/tipmaintained','SameF03B/F04threeframestillsandgame512comparison; actualtimingvsdirect1xfeel distinguished'],
      'unknowns':['Blade/guardmixedAAidentityinpreserved3pxband','Hiddenhandle/forearm anatomy andoldhand/bootacceptance unchanged','Networkimagebackingmodelunexposed'],
      'stop':['Preflight/role/hold/hash mismatch stopnocall','Onecall0retry','Sourceextent/identity/location fails -> retainraw, do not trim/fit to pass','AnyoutsideRGBAchange rejectimplementation','Anyseam orstyledefect retainfailure, no scopewidening'],
      'complete_parent_rule':'Keep originalcompleteRIGHT andallparents plusfullnewraw; activeocclusionmask isnotshortenedsourceanatomy','production_allowed':False,'owner_acceptance':'NOT_REVIEWED'}
    save(BASE/'contracts/trial-v1.json',trial)
    save(job/'inputs.json',{'job_id':jobid,'trial_sha256':sha(BASE/'contracts/trial-v1.json'),'references':refs,'raw_destination':str(job/'raw.png'),'requested_model':'gpt-6-luna','backing_image_model':None,'requested_canvas_prompt_only':[1254,1254],'one_call':True,'retry':False})
    print(json.dumps({'status':'R042_LITERAL_PACKET_READY_NO_DISPATCH','planned_calls':1,'actual_calls':0,'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))
if __name__=='__main__':main()
