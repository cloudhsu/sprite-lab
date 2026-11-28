"""Full-canvas blade source composition; never infer a cleanplate from alpha."""
import numpy as np
from PIL import Image

def rgba(value):
    value=np.asarray(value)
    if value.ndim!=3 or value.shape[2]!=4 or value.dtype!=np.uint8:raise ValueError('Native uint8 RGBA required')
    return value

def split_slot(control,body,blade,mask,protected=None):
    control,body,blade=map(rgba,(control,body,blade));mask=np.asarray(mask,dtype=bool)
    if control.shape!=body.shape or blade.shape!=control.shape or mask.shape!=control.shape[:2]:raise ValueError('Canvas mismatch')
    if protected is not None and np.any(mask & np.asarray(protected,dtype=bool)):raise ValueError('Protected pixel inside replacement slot')
    outside=control.copy();outside[mask]=0
    body_slot=body.copy();body_slot[~mask]=0
    blade_slot=blade.copy();blade_slot[~mask]=0
    out=Image.new('RGBA',(control.shape[1],control.shape[0]))
    for part in (outside,body_slot,blade_slot):out.alpha_composite(Image.fromarray(part))
    final=np.asarray(out).copy()
    # A normal layer recipe cannot retain hidden RGB at alpha0; refuse instead of a silent post-fix.
    if not np.array_equal(final[~mask],control[~mask]):raise ValueError('Outside RGBA not exactly representable by standard alpha-over recipe')
    return {'outside':outside,'body_slot':body_slot,'blade_slot':blade_slot,'final':final}

def canonical_source(image,size=1254):
    if 'A' not in image.getbands():raise ValueError('Native alpha absent')
    width,height=image.size
    if width!=height:raise ValueError('Non-square full canvas; no object fitting')
    native=image.convert('RGBA')
    return native if native.size==(size,size) else native.resize((size,size),Image.Resampling.NEAREST)

def candidate_support_report(blade,slot,root_occlusion,threshold=40):
    blade=rgba(blade);slot=np.asarray(slot,dtype=bool);root_occlusion=np.asarray(root_occlusion,dtype=bool)
    if slot.shape!=blade.shape[:2] or root_occlusion.shape!=slot.shape:raise ValueError('Support mask canvas mismatch')
    alpha=blade[:,:,3];outside=~slot;blocked=outside & ~root_occlusion & (alpha>=threshold)
    return {'threshold':threshold,'significant_outside_slot_not_root':int(blocked.sum()),'significant_inside_deliberate_root_occlusion':int((outside&root_occlusion&(alpha>=threshold)).sum()),'low_alpha_outside_slot':int((outside&(alpha>0)&(alpha<threshold)).sum()),'support_gate_passed':not bool(blocked.any()),'scope':'Sourceextentonly; sourceidentity,AAclipping andgripentry still requirevisualreview'}

def native_support_report(image,slot,root_occlusion,threshold=40):
    if 'A' not in image.getbands():raise ValueError('Native alpha absent')
    if image.width!=image.height:raise ValueError('Non-square full canvas; no object fitting')
    slot=np.asarray(slot,dtype=bool);root_occlusion=np.asarray(root_occlusion,dtype=bool)
    if slot.shape!=root_occlusion.shape or slot.ndim!=2:raise ValueError('Mask canvas mismatch')
    def native_mask(mask):return np.asarray(Image.fromarray(mask.astype('uint8')*255).resize(image.size,Image.Resampling.NEAREST))>0
    # Every native alpha sample is tested. Only masks are mapped, never raw pixels downsampled first.
    result=candidate_support_report(np.asarray(image.convert('RGBA')),native_mask(slot),native_mask(root_occlusion),threshold)
    result.update(native_canvas=list(image.size),canonical_mask_canvas=[slot.shape[1],slot.shape[0]],mapping='MaskNN atnativepixelcenters:canonicalindex=floor((nativeindex+.5)*canonicalsize/nativesize). Allnativepixelschecked beforecanonicalimage mapping.')
    return result
