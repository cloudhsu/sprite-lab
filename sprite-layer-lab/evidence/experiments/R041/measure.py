"""Read-only historical-source width contrast, using unmodified R040 kernel."""
from pathlib import Path
import csv,hashlib,importlib.util,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2];sys.path.insert(0,str(BASE/'inputs'))
from width_core import endpoint_offsets,alpha_section,compare_final_edges,projected_section
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text('utf-8-sig'))
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def range_of(values):
    observed=[float(v) for v in values if v is not None];return {'measurable':len(observed),'unknown':len(values)-len(observed),'min':min(observed) if observed else None,'max':max(observed) if observed else None}
def compute():
    contract=read(BASE/'contracts/trial-v1.json');review=read(BASE/'reviews/astra-support.json');assert review['status']=='APPROVED_FOR_MEASUREMENT' and review['contract_sha256']==sha(BASE/'contracts/trial-v1.json');assert sha(BASE/'inputs/width_core.py')==contract['source_code_sha256']
    spec=importlib.util.spec_from_file_location('r041_frozen_projector',BASE/'inputs/projector-used.snapshot.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);camera=read(BASE/'inputs/camera-used.snapshot.json');blade=next(x for x in read(BASE/'inputs/F03-mesh.snapshot.json')['parts'] if x['id']==15 and x['name']=='BLADE');points=m.camera_project(blade['vertices'],camera['views']['SE'],camera['pitch_degrees'])[:,:2];points=(points*camera['scale_px_per_unit']+camera['origin'])*(1254/512)
    mesh=[{'fraction':t,**projected_section(points,blade['faces'],points[:4].mean(axis=0),points[8],t)} for t in contract['fractions']];rows=[];nominal=[]
    for group,info in contract['groups'].items():
        for lane in ['component','final']:assert sha(BASE/'inputs'/(group+'-'+lane+'1254.png'))==info[lane+'_sha256']
        a=np.asarray(Image.open(BASE/'inputs'/(group+'-component1254.png')).convert('RGBA'))[:,:,3];b=np.asarray(Image.open(BASE/'inputs'/(group+'-final1254.png')).convert('RGBA'))[:,:,3]
        for t in contract['fractions']:
            for T in contract['alpha_thresholds']:
                for ai,da in enumerate(endpoint_offsets(info['root_radius'])):
                    for bi,db in enumerate(endpoint_offsets(info['tip_radius'])):
                        root=np.array(info['root'])+da;tip=np.array(info['tip'])+db;kw={'fraction':t,'threshold':T,'span':48,'step':.125};c=alpha_section(a,root,tip,selection='unique',trusted_rect=info['search_rect_half_open'],**kw);f=alpha_section(b,root,tip,selection='origin',**kw);v=compare_final_edges(c,f,1)
                        row={'group':group,'fraction':t,'threshold':T,'root_offset_index':ai,'tip_offset_index':bi,'root':root.tolist(),'tip':tip.tolist(),'component':c,'final_profile':f,'visible_comparison':v};rows.append(row)
                        if ai==bi==0:nominal.append(row)
    summary=[]
    for row in nominal:
        key=(row['group'],row['fraction'],row['threshold']);same=[v for v in rows if (v['group'],v['fraction'],v['threshold'])==key];g=next(v for v in mesh if v['fraction']==row['fraction'])
        summary.append({'group':row['group'],'fraction':row['fraction'],'threshold':row['threshold'],'mesh_width':g['width'],'nominal_component_width':row['component']['width'],'nominal_final_width':row['visible_comparison']['width'],'component_finite_sensitivity':range_of([v['component']['width'] for v in same]),'final_finite_sensitivity':range_of([v['visible_comparison']['width'] for v in same]),'component_axis_inside_count':sum(v['component']['axis_origin_inside'] for v in same)})
    previous=BASE.parent/'R040/measurements/all-profiles.json';inv=read(BASE/'inputs/R040-C001.snapshot.json');assert sha(previous)==next(v['sha256'] for v in inv['files'] if v['path']=='measurements/all-profiles.json')
    oldcases={(v['fraction'],v['threshold'],v['root_offset_index'],v['tip_offset_index']):v for v in read(previous)['cases'] if v['frame']=='F03'};compared=0
    for row in rows:
        if row['group']!='B-current':continue
        old=oldcases[(row['fraction'],row['threshold'],row['root_offset_index'],row['tip_offset_index'])]
        for field in ['root','tip','component','final_profile','visible_comparison']:assert row[field]==old[field],field
        compared+=1
    return {'contract_sha256':sha(BASE/'contracts/trial-v1.json'),'cases':rows,'nominal':nominal,'summary':summary,'mesh_sections':mesh,'B_current_cases_exactly_equal_R040':compared,'R040_profiles_sha256':sha(previous),'range_scope':'Finite tested offsets; not confidence bounds or independent samples','image_calls':0}
def main():
    result=compute();save(BASE/'measurements/all-profiles.json',result)
    lines=['# R041：同一預定姿勢的新舊來源','', '原生1254像素；同預定SE/F03相機與網格，不代表模型輸出的姿勢／繞軸角完全一樣。A為整臂手劍圖集來源，B為後來的武器來源；歷史call、上下文與AA不同，不作拆層效果的因果估計。有限端點範圍不是信賴區間。','', '|來源|t|α|網格|部件名目寬|成圖相容寬|部件有限範圍|部件未知/81|成圖未知/81|','|---|---|---|---|---|---|---|---|---|']
    val=lambda v:'UNKNOWN' if v is None else f'{v:.3f}'
    fields=['group','fraction','threshold','mesh_width','nominal_component_width','nominal_final_width','component_min','component_max','component_unknown','final_unknown']
    with (BASE/'measurements/summary.csv').open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in result['summary']:
            c=r['component_finite_sensitivity'];v=r['final_finite_sensitivity'];w.writerow({**{k:r[k] for k in fields[:6]},'component_min':c['min'],'component_max':c['max'],'component_unknown':c['unknown'],'final_unknown':v['unknown']});lines.append('|'+ '|'.join([r['group'],str(r['fraction']),str(r['threshold']),val(r['mesh_width']),val(r['nominal_component_width']),val(r['nominal_final_width']),val(c['min'])+'–'+val(c['max']),str(c['unknown']),str(v['unknown'])])+'|')
    (BASE/'measurements/REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for group in ['A-old','B-current']:
        for lane in ['component','final']:
            im=Image.open(BASE/'inputs'/(group+'-'+lane+'1254.png')).convert('RGBA');board=Image.new('RGBA',im.size,(42,47,58,255));board.alpha_composite(im);d=ImageDraw.Draw(board)
            for row in result['nominal']:
                if row['group']!=group or row['threshold']!=128:continue
                sec=row['component'] if lane=='component' else row['final_profile'];center=np.array(sec['center']);normal=np.array(sec['normal']);d.line([tuple(center-48*normal),tuple(center+48*normal)],fill=(55,235,210,255),width=1)
                for side in ['negative','positive']:
                    p=sec.get(side+'_xy')
                    if p:d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2],fill=(255,185,65,255))
            board.convert('RGB').save(BASE/'previews'/(group+'-'+lane+'-measured1254.png'))
    # Exactly the same native display window and scale for both source versions.
    crop=(475,175,635,465);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    for lane in ['component','final']:
        pair=Image.new('RGB',(960,930),(42,47,58));d=ImageDraw.Draw(pair)
        for i,group in enumerate(['A-old','B-current']):
            pair.paste(Image.open(BASE/'previews'/(group+'-'+lane+'-measured1254.png')).crop(crop).resize((480,870),Image.Resampling.NEAREST),(480*i,60));d.text((480*i+12,14),group+' / same window 3x',font=font,fill='white')
        pair.save(BASE/'previews'/(lane+'-same-window-pair.png'))
    save(BASE/'checks/measurement-execution.json',{'status':'MEASURED_NO_ART_VERDICT','component_profiles':len(result['cases']),'final_profiles':len(result['cases']),'nominal_per_lane_included':len(result['nominal']),'mesh_sections':3,'B_current_cases_exactly_equal_R040':result['B_current_cases_exactly_equal_R040'],'hold_unchanged':sha(BASE/'inputs/hold-before.json')==sha(APP/'runtime/generation-hold.json'),'image_calls':0})
    print(json.dumps({'status':'R041_MEASURED','component_profiles':len(result['cases']),'middle_alpha128':[v for v in result['summary'] if v['fraction']==.5 and v['threshold']==128]},ensure_ascii=True))
if __name__=='__main__':main()
