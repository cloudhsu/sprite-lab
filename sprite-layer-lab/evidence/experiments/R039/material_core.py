"""Round-specific RGB replacement; actual final export reuses compose_locked."""
import copy
import numpy as np
from PIL import Image


def fixed_canvas(raw,side=1254):
    if raw.width!=raw.height or raw.width<=0:raise ValueError('Nonsquare returned canvas; no fitting')
    return raw.convert('RGBA').resize((side,side),Image.Resampling.NEAREST)


def candidate_recipe(parent,parent_path,parent_sha256):
    # Export receipts are per artifact; do not inherit the parent's final hash,
    # raster-read report or repair conclusions as facts about the new output.
    recipe={k:copy.deepcopy(parent[k]) for k in ['action','direction','frame','canvas','pivot','layers','forbidden_guide_raster_sha256'] if k in parent}
    recipe.update(id='R039-CANDIDATE-F02',version='R039-CANDIDATE',diagnostic_only=True,production_composite_allowed=False,owner_acceptance='NOT_REVIEWED')
    recipe['historical_parent_recipe']={'path':parent_path,'sha256':parent_sha256,'scope':'HISTORICAL_INPUT_LINEAGE_ONLY; parent export hashes/readlogs/repairs are not candidatefacts'}
    return recipe


def replace_material(source_final,original_base,raw,mask,other_layers,min_alpha=180):
    final=np.asarray(source_final.convert('RGBA'));base=np.asarray(original_base.convert('RGBA'))
    region=np.asarray(mask.convert('L'))
    if final.shape!=base.shape or region.shape!=base.shape[:2] or final.shape[0]!=final.shape[1]:raise ValueError('Fixed source canvas mismatch')
    if not set(np.unique(region)).issubset({0,255}) or not np.any(region):raise ValueError('Nonempty binary predeclared mask required')
    inside=region==255
    if np.any(base[inside,3]<min_alpha):raise ValueError('Source interior unsupported; retain mask and stop')
    if not np.array_equal(base[inside],final[inside]):raise ValueError('Original visible base does not equal final in mask')
    for im in other_layers:
        a=np.asarray(im.convert('RGBA'))
        if a.shape!=base.shape or np.any(a[inside,3]):raise ValueError('Another layer contributes inside material mask')
    sampled=np.asarray(fixed_canvas(raw,source_final.width))
    if np.any(sampled[inside,3]<min_alpha):raise ValueError('Candidate interior alpha support insufficient; no mask shrinking')
    edited=base.copy();edited[inside,:3]=sampled[inside,:3]
    assert np.array_equal(edited[:,:,3],base[:,:,3])
    assert np.array_equal(edited[~inside],base[~inside])
    patch=np.zeros_like(base);patch[inside,:3]=sampled[inside,:3];patch[inside,3]=base[inside,3]
    return Image.fromarray(edited),Image.fromarray(patch),{'mask_pixels':int(inside.sum()),'source_mask_min_alpha':int(base[inside,3].min()),
        'candidate_mask_min_alpha':int(sampled[inside,3].min()),'operation':'Replace RGB in original base only; retain original alpha; patch PNG is viewing plane, not normal alpha-over recipe',
        'raw_to_source':'Whole-square NEAREST fixed mapping, no bboxfit','source_alpha_changed_pixels':0,'outside_mask_RGBA_changed_pixels':0}
