"""Freeze mask, donor map and limits before creating the candidate."""
from pathlib import Path
import hashlib,json
import numpy as np
from PIL import Image
from prepare import BASE,APP,read,save,sha
from edge_core import select

def main():
    assert not (BASE/'layers/SOCKET-RGB-B1254.png').exists()
    source=np.asarray(Image.open(BASE/'inputs/SOCKET-below-sleeve1254.png').convert('RGBA'))
    target,donors,mapping=select(source)
    Image.fromarray(target.astype('uint8')*255).save(BASE/'contracts/target-mask1254.png')
    Image.fromarray(donors.astype('uint8')*255).save(BASE/'contracts/donor-pool1254.png')
    save(BASE/'contracts/donor-map.json',{'columns':['target_x','target_y','donor_x','donor_y'],'rows':mapping.tolist(),'tie_break':'min squared Euclidean distance; row-major y,x order','no_interpolation':True})
    files=[{'path':p.relative_to(BASE).as_posix(),'sha256':sha(p)} for p in [BASE/'edge_core.py',BASE/'contracts/target-mask1254.png',BASE/'contracts/donor-pool1254.png',BASE/'contracts/donor-map.json',BASE/'inputs/source-manifest.json']]
    save(BASE/'contracts/trial-v1.json',{'id':'R044-SE-F03-SOCKET-RGB','status':'FROZEN_TRIAL','method_used':'0.30','hypothesis':'Locally transfer same-cloth RGB on the independently localized SOCKET lower arc; visible purple band should weaken without a new contour break.','case':'atk01 SE/F03; original1254 canvas/pivot/order unchanged','control':'Exact R037 CANDIDATE, five copied layers','single_factor':'SOCKET RGB at predeclared mask only, replaced by exact nearest same-plane donor RGB. No alpha edit, no crop/move/scale, no output colour global filter.','preregistered_targets':int(target.sum()),'donor_pool_pixels':int(donors.sum()),'target_alpha_range':[int(source[target,3].min()),int(source[target,3].max())],'frozen_operands':files,'fixed_inputs':read(BASE/'inputs/source-manifest.json')['files'],'generation_budget':0,'candidate_budget':1,'no_prompt_or_model_call':'NOT_APPLICABLE; no retry or alteration of blockedR043 request','program_criteria':['Control bit-exact to original full composite','Alpha equal at target layer and full composite','No changed layer or final pixels outside frozen mask','Other four layers unchanged','Full arm/weapon parent retained; guide RGB reads0; fresh transparent canvas','Exact from-scratch replay'],'art_criteria':['Native light/navy/teal and512 fullbody: local purple reduced','No new visible dark-outline gap, colour step or shoulder break','Normal cloth and metal protection points unchanged'],'protected_points':[[548,596],[560,597]],'stop':['Any source/hash/alpha/coordinate/mask violation','No donor or unrecognized source','Candidatebudget1 reached; do not optimize masks after seeing candidate'],'statistics':'One fixed case, one control and one derived candidate; image calls0. Pixel counts not sample success rate. AI review separate from owner art acceptance.','unknowns':['Origin of original purple','Unseen internal arm/hand axis','Other frames/directions and currentmethod full8x8 validation','Owner acceptance'],'source_diagnosis_correction':'R037 visual label capfringe did not identify raster ownership; main visible band is SOCKET, not top PAULDRON; high alpha included.'})
    print(json.dumps({'status':'PREREGISTERED_BEFORE_CANDIDATE','mask_pixels':int(target.sum()),'donors':int(donors.sum()),'target_alpha_range':[int(source[target,3].min()),int(source[target,3].max())],'max_donor_distance_px':float(np.sqrt(((mapping[:,:2]-mapping[:,2:])**2).sum(axis=1)).max()),'trial_sha256':sha(BASE/'contracts/trial-v1.json')}))

if __name__=='__main__':main()
