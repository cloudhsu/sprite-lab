"""Reproject frozen mesh, calibrate only input guide, and show guard overlay."""
from pathlib import Path
import copy,hashlib,importlib.util,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from guide_core import similarity,apply
from blade_core import native_support_report,split_slot
BASE=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text('utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')
def create():
    camera=read(BASE/'inputs/camera-used.snapshot.json');blade=next(v for v in read(BASE/'inputs/F02-mesh.snapshot.json')['parts'] if v['id']==15 and v['name']=='BLADE');world=np.asarray(blade['vertices'],float)
    spec=importlib.util.spec_from_file_location('original_f02_projector',BASE/'inputs/projector-used.snapshot.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    def original(points):
        q=p.camera_project(points,camera['views']['SE'],camera['pitch_degrees']);q[:,:2]=(q[:,:2]*camera['scale_px_per_unit']+camera['origin'])*(1254/512);return q
    projected=original(world);root=projected[:4,:2].mean(axis=0);tip=projected[8,:2];A,t=similarity(root,tip,[559,533],[574,337]);aligned=apply(projected[:,:2],A,t)
    def calibrated(points):
        q=original(points);q[:,:2]=apply(q[:,:2],A,t);return q
    meshes=[copy.deepcopy(blade)];meshes[0]['color']=[190,190,190];rgba,depth,ids=p.render_triangles(meshes,calibrated,1254,1,[0,0]);image=Image.fromarray(rgba)
    # One-pixel hull boundary clarifies full outline and the termination plane; input guide only.
    widthspec=importlib.util.spec_from_file_location('r040_polygon_hull',BASE.parent/'R040/width_core.py');w=importlib.util.module_from_spec(widthspec);widthspec.loader.exec_module(w);hull=w.convex_hull(aligned);d=ImageDraw.Draw(image);d.line([tuple(v) for v in hull]+[tuple(hull[0])],fill=(80,80,80,255),width=1)
    metadata={'original_projected_vertices':projected.tolist(),'original_root':root.tolist(),'original_tip':tip.tolist(),'target_root':[559,533],'target_tip':[574,337],'similarity_matrix':A.tolist(),'translation':t.tolist(),'scale':float(np.linalg.svd(A,compute_uv=False)[0]),'determinant':float(np.linalg.det(A)),'rotation_degrees':float(np.degrees(np.arctan2(A[1,0],A[0,0]))),'aligned_vertices':aligned.tolist(),'aligned_root_center':apply(root,A,t).tolist(),'aligned_tip':apply(tip,A,t).tolist(),'whole_base_quad':aligned[:4].tolist(),'original_camera_and_mesh_unchanged':True,'raw_art_transformed':False,'semantic_limit':'3Dmeshbasecenter aligned to2Dvisibleentry, not proven samephysicalcrosssection; uniforminputcalibration only','rasterizer':'FrozenR004triangleZbuffer, neutralgray plus1pixelhullline; notfinalart'}
    return image,metadata
def main():
    image,metadata=create();path=BASE/'inputs/04-F02-blade-geometry-native1254.png';image.save(path);slot=np.asarray(Image.open(BASE/'inputs/replacement-slot1254.png'))>0;root=np.asarray(Image.open(BASE/'inputs/deliberate-root-occlusion1254.png'))>0;report=native_support_report(image,slot,root);assert report['support_gate_passed']
    control=np.array(Image.open(BASE/'inputs/F02-original1254.png').convert('RGBA'));body=np.array(Image.open(BASE/'layers/F02-original-BODY-cleanplate1254.png').convert('RGBA'));protected=np.asarray(Image.open(BASE/'inputs/visible-body-protection1254.png'))>0
    overlay=split_slot(control,body,np.array(image),slot,protected)['final'];Image.fromarray(overlay).save(BASE/'previews/GUIDE-over-original-guard1254.png')
    crop=(525,320,605,550)
    for name,im in [('guide',image),('guide-over-guard',Image.fromarray(overlay))]:
        bg=Image.new('RGBA',im.size,'#007f7f');bg.alpha_composite(im);bg.crop(crop).resize((400,1150),Image.Resampling.NEAREST).save(BASE/'previews'/(name+'-same-window5x.png'))
    save(BASE/'contracts/guide-calibration-v1.json',metadata);save(BASE/'checks/guide-support.json',{'status':'INPUT_GUIDE_WITHIN_SLOT_OR_DECLARED_ROOT_OCCLUSION','guide_path':path.relative_to(BASE).as_posix(),'guide_sha256':sha(path),'native_support':report,'guide_vertices_base_all_retained':True,'final_art_allowed':False,'forbidden_final_raster_hashes':[sha(path),sha(BASE/'previews/GUIDE-over-original-guard1254.png')]})
    print(json.dumps({'status':'GUIDE_READY_PENDING_ASTRA','scale':metadata['scale'],'rotation_degrees':metadata['rotation_degrees'],'base_quad':metadata['whole_base_quad'],'source_extent_gate':report['support_gate_passed'],'image_calls':0}))
if __name__=='__main__':main()
