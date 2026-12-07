"""Supplement the source of display windows, whose values were already fixed in v1."""
from prepare import BASE,APP,read,save,sha

def main():
    original=APP/'evidence/experiments/R048';cp=original/'checkpoints/C001/inventory.json';assert sha(cp)=='5f3632fac174fa87cabf585a2bab177f367cb3a995fbe4c07c686d05486e96da'
    iv=read(cp);p=original/'inputs/source-index.json';row=next(v for v in iv['files'] if v['path']=='inputs/source-index.json');assert sha(p)==row['sha256'];old=read(p)['topology_frames'];current=read(BASE/'inputs/source-index.json')['frames'];assert len(current)==64
    for v in current:
        source=next(x for x in old if x['direction']==v['direction'] and x['id']==v['id']);assert v['display_native_window']==source['display_native_window']
    save(BASE/'contracts/AD005-display-window-provenance.json',{'status':'SUPPLEMENTARY_VIEWING_PROVENANCE','parent_trial_sha256':sha(BASE/'contracts/trial-v1.json'),'source_path':p.relative_to(APP).as_posix(),'source_sha256':sha(p),'source_frozen_inventory':cp.relative_to(APP).as_posix(),'inventory_sha256':sha(cp),'reason':'prepare usedR048displaywindows; valuesalready serializedandhashbound intheoriginal R051index/contract. Addexplicitprovenancefilebinding, no valuesoroutputs change.','checked_equal_windows':64,'original_input_count':795,'scope':'Diagnostic crop only, not sprite transform or new artinputselection'})
    print('R051_64_VIEW_WINDOWS_MATCH_FROZEN_R048_SOURCE')

if __name__=='__main__':main()
