"""The single contracted R007 review revision: grip ROI only, no new model call."""
from pathlib import Path
import json
import numpy as np
from PIL import Image
import pixel_paint
import reference_pixels
from front_workflow_comparison import ROOT,APP,sha,put


def main():
    b=APP/'research/experiments/R007';source=json.loads((b/'drawing-A01.json').read_bytes())
    layer=next(l for l in source['layers']if l['id']=='right-grip-and-empty-left')
    # Replace only the original three right-grip commands; keep free left untouched.
    layer['operations']=[
        {'tool':'polygon','color':'c02','points':[[48,74],[50,74],[51,75],[51,78],[50,79],[47,79],[46,78],[46,76],[47,75]],'stage':1,'outline':'c28'},
        {'tool':'polygon','color':'c05','points':[[47,76],[48,77],[48,78],[47,78],[46,77]],'stage':2},
        {'tool':'pixels','color':'c04','points':[[49,77],[50,78]],'stage':3},
        {'tool':'pixels','color':'c02','points':[[49,75],[50,76]],'stage':3}
    ]+layer['operations'][3:]
    source['id']='PIXEL-R007-B-REFERENCE-REDRAW-A02'
    put(b/'revision-A02-contract.json',{'status':'FROZEN_BEFORE_REVIEW_REVISION','request':'Original Astra: right fist appears as skin laid across top of handle; improve palm/hilt boundary within ROI','before_path':'A01/final.png','before_sha256':sha(b/'A01/final.png'),'before_source_sha256':sha(b/'drawing-A01.json'),
        'allowed_roi_half_open':[45,74,54,82],'fixed':['wrist position','guard and blade pixels/length','empty left hand','all pixels outside ROI','same palette/canvas/anchor'],'budget':{'review_revision':1,'max_review_revisions':1,'image_calls':0},'author_script_sha256':sha(__file__)})
    put(b/'drawing-A02.json',source);receipt=pixel_paint.export(b/'drawing-A02.json',b/'A02');im=Image.open(b/'A02/final.png').convert('RGBA');reference_pixels.previews(im,b/'A02','final')
    a=np.array(Image.open(b/'A01/final.png').convert('RGBA'));c=np.array(im);changed=np.any(a!=c,axis=2);roi=np.zeros((128,128),bool);roi[74:82,45:54]=True
    if np.any(changed&~roi):raise ValueError('Unexpected change outside contracted grip ROI')
    Image.fromarray((changed*255).astype('uint8')).save(b/'A02/difference-mask.png')
    put(b/'revision-A02.json',{'before_sha256':sha(b/'A01/final.png'),'after_sha256':sha(b/'A02/final.png'),'changed_pixels':int(changed.sum()),'outside_roi_changes':int((changed&~roi).sum()),'allowed_roi_half_open':[45,74,54,82],'actual_operations':receipt['command_count'],'layers':receipt['layer_count'],'body_height_px':receipt['measured_body_height_px'],'image_calls':0,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},'revision_budget_exhausted':True})
    print(json.dumps({'revision':'A02','changed_pixels':int(changed.sum()),'outside_ROI':0,'operations':receipt['command_count']}))


if __name__=='__main__':main()
