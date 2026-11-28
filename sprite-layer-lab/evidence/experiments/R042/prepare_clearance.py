"""Make a pre-call cleanplate and original-blade round-trip diagnostic."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt
from blade_core import split_slot
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    a=lambda name:np.array(Image.open(BASE/name).convert('RGBA'))
    control=a('inputs/F02-original1254.png');body=a('layers/F02-original-BODY-cleanplate1254.png');front=a('inputs/OLD-RIGHT-front1254.png');back=a('inputs/OLD-RIGHT-back1254.png');old=a('inputs/F02-complete-RIGHT1254.png')
    h,w=old.shape[:2];y,x=np.mgrid[:h,:w];guard=np.array([[549,535],[557,534],[561,532],[565,532],[568,530]],float)
    cut=np.interp(np.arange(w),guard[:,0],guard[:,1]);left=np.arange(w)<549;right=np.arange(w)>568
    cut[left]=535+(np.arange(w)[left]-549)*(-1/8);cut[right]=530+(np.arange(w)[right]-568)*(-2/3)
    cut=cut-3
    upper=(x>=532)&(x<594)&(y>=326)&(y<510)
    root=(x>=534)&(x<579)&(y>=510)&(y<537)&(y<cut[None,:])
    removal=(upper|root)&(old[:,:,3]>0)
    # Outer margin 6px; shrink to no margin in last12px approaching protected guard band.
    distance=distance_transform_edt(~removal);margin=6*np.clip((cut[None,:]-y)/12,0,1)
    search=(x>=528)&(x<599)&(y>=325)&(y<537)&(y<cut[None,:]);protection=(body[:,:,3]>0)&(front[:,:,3]==0)
    slot=((distance<=margin)|removal)&search&~protection
    assert np.all(~removal|slot)
    assert not np.any(back[slot,3])
    assert np.array_equal(a('inputs/F02-old-three-layer-final1254.png')[slot],control[slot])
    current=read(BASE/'inputs/F02-current-recipe.snapshot.json');other=[]
    for layer in current['layers'][1:]:
        pixels=np.array(Image.open(APP/layer['source']).convert('RGBA'));assert not np.any(pixels[slot,3]);other.append({'id':layer['id'],'alpha_max_in_slot':0})
    assert np.array_equal(a('inputs/CURRENT-ORIGINAL-outside-repair1254.png')[slot],control[slot])
    Image.fromarray((removal*255).astype('uint8')).save(BASE/'inputs/old-blade-removal-mask1254.png');Image.fromarray((slot*255).astype('uint8')).save(BASE/'inputs/replacement-slot1254.png');Image.fromarray((protection*255).astype('uint8')).save(BASE/'inputs/visible-body-protection1254.png')
    empty=np.zeros_like(control);cleared=split_slot(control,body,empty,slot,protection);restored=split_slot(control,body,front,slot,protection)
    assert np.array_equal(restored['final'],control)
    for name,value in [('F02-no-blade-diagnostic1254.png',cleared['final']),('F02-original-blade-reinserted1254.png',restored['final'])]:Image.fromarray(value).save(BASE/'composites'/name)
    guide=Image.fromarray(control);d=ImageDraw.Draw(guide);d.line([tuple(v) for v in guard],fill=(255,195,40,255),width=1)
    for yy in range(326,537):
        xs=np.flatnonzero(slot[yy])
        if len(xs):d.point((int(xs[0]),yy),fill=(55,235,210,255));d.point((int(xs[-1]),yy),fill=(55,235,210,255))
    guide.save(BASE/'previews/F02-planned-slot1254.png')
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21);crop=(515,315,615,575)
    for label,pixels in [('CONTROL',control),('CLEARED',cleared['final']),('REINSERTED',restored['final']),('SLOT',np.array(guide))]:
        bg=Image.new('RGBA',(w,h),'#007f7f');bg.alpha_composite(Image.fromarray(pixels));panel=Image.new('RGB',(400,1090),'#202934');panel.paste(bg.crop(crop).resize((400,1040),Image.Resampling.NEAREST),(0,50));ImageDraw.Draw(panel).text((12,12),label+' same window4x',font=font,fill='white');panel.save(BASE/'previews'/(label+'-clearance-reading.png'))
    save(BASE/'contracts/clearance-proposal-v1.json',{'id':'R042-CLEARANCE-PROPOSAL-v1','status':'PRE_CALL_DIAGNOSTIC_PENDING_ASTRA','guard_dark_line':guard.tolist(),'cut_rule':'piecewise linear interpolation, endsegments linearly extrapolated, 3nativepx up; keep original seam below','upper_old_support_ROI':[532,326,594,510],'root_support_ROI':[534,510,579,537],'actual_old_support':'alpha>0 of fullRIGHT within allowedabove-cutregion; no alpha clamping','new_search_bounds':[528,325,599,537],'margin':'6pxEuclidean aroundoldsupport, taperto0inlast12px beforecut','protect_visible_BODY':'BODYalpha>0 and originalRIGHTfrontalpha==0 excluded fromslot','background_source':'OriginalBODY layer, not inpainted or alphainverted','unobservable':'Root/guard mixed AA pixel attribution UNKNOWN; keep original3px band and allbelowcut','candidate_source':'Complete visible blade raw retained; active segment above originalguard seam. No hardcut if source exits allowed region away from deliberate rootocclusion: reject orUNKNOWN.','not_approved_for_generation':True})
    save(BASE/'checks/clearance-proof.json',{'status':'EXACT_ROUNDTRIP_PENDING_VISUAL_IDENTITY','removal_pixels':int(removal.sum()),'replacement_slot_pixels':int(slot.sum()),'original_back_alpha_in_slot':0,'other_current_layers':other,'old_blade_reinserted_RGBA_changed_pixels':0,'old_baseline_equals_current_in_slot':True,'body_plane_unchanged':True,'outside_slot_changed_pixels_when_cleared':int(np.any(cleared['final'][~slot]!=control[~slot],axis=1).sum()),'guard_line_pixel_ownership':'UNKNOWN_3pxBAND_RETAINED','image_calls':0})
    print(json.dumps({'status':'CLEARANCE_DIAGNOSTICS_READY','removal_pixels':int(removal.sum()),'slot_pixels':int(slot.sum()),'roundtrip_changed_pixels':0,'generation_calls':0}))
if __name__=='__main__':main()
