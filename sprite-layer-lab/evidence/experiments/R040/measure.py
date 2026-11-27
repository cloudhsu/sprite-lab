"""Execute preregistered read-only profiles; retain every finite sensitivity case."""
from pathlib import Path
import csv,hashlib,importlib.util,itertools,json,subprocess,sys
import numpy as np
from PIL import Image,ImageDraw
from width_core import axis,endpoint_offsets,alpha_section,compare_final_edges,projected_section
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(path,value):
    with path.open('x',encoding='utf-8') as out:json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')
def load_projector():
    spec=importlib.util.spec_from_file_location('r040_original_projector',BASE/'inputs/projector-used.snapshot.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m.camera_project
def summarize(items):
    values=[float(v) for v in items if v is not None]
    return {'measurable':len(values),'unknown':len(items)-len(values),'min':min(values) if values else None,'max':max(values) if values else None}
def compute():
    contract=read(BASE/'contracts/trial-v1.json');camera=read(BASE/'inputs/camera-used.snapshot.json');project=load_projector();results=[];nominal=[];meshrows=[];projected={}
    assert sha(BASE/'width_core.py')==contract['source_code_sha256']
    review=read(BASE/'reviews/astra-search-regions.json');assert review['status']=='APPROVED_FOR_MEASUREMENT' and review['contract_sha256']==sha(BASE/'contracts/trial-v1.json')
    for frame,info in contract['frames'].items():
        component=BASE/'inputs'/(frame+'-component1254.png');final=BASE/'inputs'/(frame+'-final1254.png');assert sha(component)==info['component_sha256'] and sha(final)==info['final_sha256']
        a=np.asarray(Image.open(component).convert('RGBA'))[:,:,3];b=np.asarray(Image.open(final).convert('RGBA'))[:,:,3]
        blade=next(p for p in read(BASE/'inputs'/(frame+'-mesh.snapshot.json'))['parts'] if p['id']==15 and p['name']=='BLADE');v=np.asarray(blade['vertices']);p=project(v,camera['views']['SE'],camera['pitch_degrees'])[:,:2];p=(p*camera['scale_px_per_unit']+camera['origin'])*(1254/512)
        projected[frame]={'vertices':p.tolist(),'faces':blade['faces'],'root':p[:4].mean(axis=0).tolist(),'tip':p[8].tolist()}
        for fraction in contract['fractions']:
            g=projected_section(p,blade['faces'],p[:4].mean(axis=0),p[8],fraction);meshrows.append({'frame':frame,'fraction':fraction,**g})
            for threshold in contract['alpha_thresholds']:
                for ai,da in enumerate(endpoint_offsets(info['root_radius'])):
                    for bi,db in enumerate(endpoint_offsets(info['tip_radius'])):
                        root=np.asarray(info['root'])+da;tip=np.asarray(info['tip'])+db
                        kw=dict(fraction=fraction,threshold=threshold,span=contract['search_span_native_px'],step=contract['sampling_step_native_px'])
                        c=alpha_section(a,root,tip,selection='unique',trusted_rect=info['search_rect_half_open'],**kw);f=alpha_section(b,root,tip,selection='origin',**kw);visible=compare_final_edges(c,f,contract['edge_compatibility_tolerance_px'])
                        row={'frame':frame,'fraction':fraction,'threshold':threshold,'root_offset_index':ai,'tip_offset_index':bi,'root':root.tolist(),'tip':tip.tolist(),'component':c,'final_profile':f,'visible_comparison':visible};results.append(row)
                        if ai==0 and bi==0:nominal.append(row)
    summary=[]
    for row in nominal:
        frame,t,T=row['frame'],row['fraction'],row['threshold'];group=[r for r in results if (r['frame'],r['fraction'],r['threshold'])==(frame,t,T)];g=next(g for g in meshrows if g['frame']==frame and g['fraction']==t)
        summary.append({'frame':frame,'fraction':t,'threshold':T,'mesh_width':g['width'],'nominal_component_width':row['component']['width'],'nominal_final_width':row['visible_comparison']['width'],'component_finite_sensitivity':summarize([r['component']['width'] for r in group]),'final_finite_sensitivity':summarize([r['visible_comparison']['width'] for r in group]),'component_axis_inside_count':sum(r['component']['axis_origin_inside'] for r in group),'final_negative_unknown':sum(r['visible_comparison']['negative']['status']!='COMPATIBLE_WITH_COMPONENT_EDGE' for r in group),'final_positive_unknown':sum(r['visible_comparison']['positive']['status']!='COMPATIBLE_WITH_COMPONENT_EDGE' for r in group)})
    return {'contract_sha256':sha(BASE/'contracts/trial-v1.json'),'component_profiles':len(results),'final_profiles':len(results),'nominal_profiles_included_in_total':len(nominal),'mesh_sections':meshrows,'projected_mesh':projected,'nominal':nominal,'cases':results,'summary':summary,'range_scope':'Finite tested endpoint offsets, not confidence bounds; alpha thresholds separate.'}
def main():
    result=compute();save(BASE/'measurements/all-profiles.json',result)
    fields=['frame','fraction','threshold','mesh_width','nominal_component_width','nominal_final_width','component_finite_min','component_finite_max','component_unknown','final_unknown']
    with (BASE/'measurements/summary.csv').open('x',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for row in result['summary']:writer.writerow({**{k:row[k] for k in fields[:6]},'component_finite_min':row['component_finite_sensitivity']['min'],'component_finite_max':row['component_finite_sensitivity']['max'],'component_unknown':row['component_finite_sensitivity']['unknown'],'final_unknown':row['final_finite_sensitivity']['unknown']})
    lines=['# R040 刀身橫截面量測','', '單位：原生 1254 畫布像素。零產圖；部件 α 輪廓包含墨線／抗鋸齒，3D 幾何不含墨線。各自根尖的語意不同，截面比例只是診斷代理。有限擾動範圍不代表信賴區間或連續誤差上界。','', '|格|截面 t|α|3D 網格|部件名目寬|成圖相容寬|部件有限敏感範圍|部件未知/81|成圖未知/81|','|---|---|---|---|---|---|---|---|---|']
    def val(v):return 'UNKNOWN' if v is None else f'{v:.3f}'
    for r in result['summary']:
        cs=r['component_finite_sensitivity'];fs=r['final_finite_sensitivity'];lines.append('|'+ '|'.join([r['frame'],str(r['fraction']),str(r['threshold']),val(r['mesh_width']),val(r['nominal_component_width']),val(r['nominal_final_width']),val(cs['min'])+'–'+val(cs['max']),str(cs['unknown']),str(fs['unknown'])])+'|')
    (BASE/'measurements/REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for frame in ['F02','F03','F04']:
        for lane in ['component','final']:
            im=Image.open(BASE/'inputs'/(frame+'-'+lane+'1254.png')).convert('RGBA');board=Image.new('RGBA',im.size,(42,47,58,255));board.alpha_composite(im);d=ImageDraw.Draw(board)
            for row in result['nominal']:
                if row['frame']!=frame or row['threshold']!=128:continue
                section=row['component'] if lane=='component' else row['final_profile'];center=np.array(section['center']);normal=np.array(section['normal']);d.line([tuple(center-48*normal),tuple(center+48*normal)],fill=(55,235,210,255),width=1)
                for edge in ['negative','positive']:
                    xy=section.get(edge+'_xy')
                    if xy is not None:d.ellipse([xy[0]-2,xy[1]-2,xy[0]+2,xy[1]+2],fill=(255,185,65,255))
            board.convert('RGB').save(BASE/'previews'/(frame+'-'+lane+'-measured1254.png'))
        g=result['projected_mesh'][frame];board=Image.new('RGB',(1254,1254),(42,47,58));d=ImageDraw.Draw(board)
        for face in g['faces']:d.polygon([tuple(g['vertices'][i]) for i in face],fill=(150,165,180),outline=(80,95,120))
        for row in result['mesh_sections']:
            if row['frame']==frame and row['width'] is not None:d.line([tuple(row['negative_xy']),tuple(row['positive_xy'])],fill=(55,235,210),width=2)
        board.save(BASE/'previews'/(frame+'-mesh-measured1254.png'))
    save(BASE/'checks/measurement-execution.json',{'status':'MEASURED_NO_ART_VERDICT','component_profiles':result['component_profiles'],'final_profiles':result['final_profiles'],'nominal_profiles_included':result['nominal_profiles_included_in_total'],'mesh_sections':len(result['mesh_sections']),'all_mesh_hull_crosschecks_match':all(r['convex_hull_matches_single_union'] for r in result['mesh_sections']),'image_calls':0,'source_code_sha256':sha(BASE/'width_core.py'),'contract_sha256':result['contract_sha256'],'hold_unchanged':sha(APP/'runtime/generation-hold.json')==sha(BASE/'inputs/hold-before.json')})
    print(json.dumps({'status':'MEASUREMENT_COMPLETE','component_profiles':result['component_profiles'],'nominal_alpha128':[r for r in result['summary'] if r['threshold']==128]},ensure_ascii=True))
if __name__=='__main__':main()
