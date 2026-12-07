"""Check user's whole-layer translation option without modifying any image."""
from pathlib import Path
import json
import numpy as np
BASE=Path(__file__).resolve().parent
def main():
    review=json.loads((BASE/'reviews/astra-source.json').read_text('utf-8-sig'));points=review['raw_canonical_points'];base=np.array(points['base']['xy'],float);tip=np.array(points['tip']['xy'],float)
    ub=np.array([559,533])-base;ut=np.array([574,337])-tip;gap=float(np.linalg.norm(ub-ut));uncertainty=4+5+points['base']['radius']+points['tip']['radius'];lower=max(0,gap-uncertainty);budget=8+10
    result={'status':'WHOLE_LAYER_TRANSLATION_CANNOT_MEET_BOTH_ENDPOINT_LIMITS','source':'Fixedoldobservations plus independentrawAstrapoints','root_alignment_translation':ub.tolist(),'tip_alignment_translation':ut.tolist(),'required_translation_disagreement_norm_px':gap,'sum_allowed_endpoint_distances_px':budget,'equal_weight_nominal_best_translation_not_applied':((ub+ut)/2).tolist(),'equal_weight_nominal_residual_each_px':gap/2,'conditional_radius_sum_px':uncertainty,'conditional_lower_bound_translation_disagreement_px':lower,'conditional_impossibility_even_with_declared_radii':lower>budget,'reason':'A single translation t would need ||t-ub||<=8 and ||t-ut||<=10, requiring||ub-ut||<=18 bytriangleinequality. Bothnominal andconditional lowerbound exceed18.','scope':'Only declared2Dpointdiscs andlocationlimits; notconfidenceinterval or3Dphysicalbladeproof','images_modified':0,'new_image_calls':0}
    with (BASE/'checks/translation-invariance.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))
if __name__=='__main__':main()
