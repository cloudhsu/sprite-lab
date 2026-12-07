"""Append evidence for a failed preflight; do not export the held NW direction."""
import numpy as np
from PIL import Image,ImageDraw
from prepare import BASE,APP,read,save,sha
from diagnose import pinned,fresh,export,plane,tile,FONT
from source_policy import omit_named_cap

def main():
    index=pinned();case=next(v for v in index['topology_frames'] if v['direction']=='NW' and v['id']=='F07');parent=read(APP/case['recipe']);off,removed=omit_named_cap(parent);assert removed
    save(BASE/'contracts/AD001-failed-preflight-evidence.json',{'status':'APPENDED_BEFORE_EXTRA_DIAGNOSTIC_EXPORT','parent_trial_sha256':sha(BASE/'contracts/trial-v1.json'),'trigger':'Existing Astra actual in-memory NW/F07 prefix replay found RIGHT-front triangular intrusion into retained BODY armor. Stop stageB per original criterion.','additional_case':'NW/F07, distinct from16representative cells','allowed':'Two exact source diagnostic replays CONTROL/OMIT, sequential source views andnativeattribution, no art candidate or fullNW sequence','budgets':{'image_calls':0,'new_direction_candidates':0,'additional_diagnostic_PNGs':2},'not_a_repair':'Do not edit/reorder/crop/move sources to hide failure. Further fix needs a fresh contract.'})
    folder=BASE/'composites/FAILED-PREFLIGHT';folder.mkdir()
    control,clog=export(folder/'NW-F07-CONTROL.png',fresh(parent,parent['layers'],'NW-F07-FAILED-PREFLIGHT-CONTROL'))
    omitted,olog=export(folder/'NW-F07-OMIT.png',fresh(parent,off['layers'],'NW-F07-FAILED-PREFLIGHT-OMIT'))
    a=np.asarray(control);b=np.asarray(omitted);support=np.asarray(plane(removed))[:,:,3]>0;diff=np.any(a!=b,axis=2);assert not np.any(diff&~support)
    assert np.array_equal(a,np.asarray(Image.open(APP/case['image']).convert('RGBA')))
    # Show source ordering as it really executes, including the front/back arm split.
    prefix=Image.new('RGBA',(1254,1254));items=[]
    for layer in parent['layers']:
        prefix.alpha_composite(Image.open(APP/layer['source']).convert('RGBA'),tuple(layer['paste_xy']))
        if layer['id'] in ['BODY-old-pauldron-cleared','SHOULDER-SOCKET-below-sleeve','RIGHT-front','NEW-PAULDRON-above-sleeve']:items.append((layer['id'],prefix.copy()))
    assert len(items)==4
    for name,color in [('light','#eef2ef'),('navy','#121b2a'),('teal','#007f7f')]:
        board=Image.new('RGBA',(1440,800),color)
        for i,(label,im) in enumerate(items):
            tile(board,im,case['display_native_window'],i*360,0,'累加到 '+label,color)
            tile(board,im,[618,518,655,566],i*360,400,'同原生窗[618,518,655,566)',color)
        board.save(BASE/'diagnostics'/('NW-F07-failed-prefix-'+name+'.png'))
    save(BASE/'checks/failed-preflight.json',{'status':'STOP_NW_DIRECTION_CANDIDATE','reason':'Complete source order exposes a front-arm fragment across oldcap in NW/F07; BODY-only adequacy insufficient','extra_diagnostic_cases':1,'extra_control_PNGs':1,'extra_omitted_PNGs':1,'source_RGBA_edits':0,'new_candidates':0,'image_calls':0,'control_parent_RGBA_changes':0,'omitted_top_support_RGBA_changes':int(diff.sum()),'outside_top_support_RGBA_changes':0,'source_order':[v['id'] for v in parent['layers']],'diagnostic_native_ROI':[618,518,655,566],'Astra_reported_intrusion_ROI':[631,535,642,549],'reads':{'control':clog,'omit':olog},'NW_eight_phase_export':'NOT_RUN_PREFLIGHT_FAILED','owner_acceptance':'NOT_REVIEWED'})
    print('R048_STOP_NW8_F07_TWO_EXTRA_DIAGNOSTICS_NO_ART_CANDIDATE')

if __name__=='__main__':main()
