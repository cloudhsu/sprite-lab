"""R009-only visibility probe. Restore hidden ink, never edit generated character art.

Reuses the existing rasterizer and retained A. New capability is gating guide
ink by non-weapon BODY depth; it is not a second production pipeline.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[3]
sys.dont_write_bytecode = True
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write('\n')


def build():
    assert not (BASE/'guides').exists(), 'Preserve prior guide build'
    source_index = []

    def copy(relative, source):
        target = BASE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        assert not target.exists()
        shutil.copyfile(source, target)
        source_index.append({'source': source.relative_to(ROOT).as_posix(),
                             'copy': relative, 'sha256': sha(target), 'bytes': target.stat().st_size})
        return target

    old = ROOT/'sprite-pose-lab/evidence/experiments/R006'
    model = ROOT/'sprite-layer-lab/evidence/experiments/R015'
    world = ROOT/'sprite-layer-lab/evidence/experiments/R014/model'
    copy('inputs/anchor-B-F05.png', old/'inputs/anchor-B-F05.png')
    copy('inputs/full-line-atlas.png', old/'guides/W-action-atlas.png')
    copy('inputs/original-prompt.txt', old/'attempts/POSE-R006-W-ATLAS-A01/prompt.txt')
    copy('inputs/original-producer.py.snapshot', old/'inputs/generator.py.snapshot')
    renderer_path = copy('inputs/renderer.py', ROOT/'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py')
    camera_path = copy('inputs/camera.json', model/'model/camera.json')
    camera = json.loads(camera_path.read_text(encoding='utf-8'))
    spec = importlib.util.spec_from_file_location('retained_r009_renderer', renderer_path)
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    a = np.asarray(Image.open(BASE/'inputs/full-line-atlas.png').convert('RGB')).copy()
    b = a.copy()
    removed_atlas = np.zeros((1254,1254), dtype=np.uint8)
    rows = []
    segments = [('Rshoulder','Relbow'),('Relbow','Rwrist'),('pommel','guard'),('guard','tip')]
    for i in range(8):
        frame = f'F{i+1:02}';source_frame = 'F01' if i == 7 else frame
        volume_path = copy(f'inputs/W/{frame}-volume.png', old/f'inputs/W/{frame}-volume.png')
        landmark_path = copy(f'inputs/W/{frame}-joints.json', old/f'inputs/W/{frame}-joints.json')
        depth_path = copy(f'inputs/W/{frame}-depth-ids.npz', model/f'guides/W/{source_frame}/depth-ids.npz')
        mesh_path = copy(f'inputs/W/{frame}-mesh.json', model/f'model/shared/{source_frame}-mesh.json')
        world_path = copy(f'inputs/W/{frame}-world-source.json', world/f'{source_frame}-landmarks.json')
        joints = json.loads(world_path.read_text(encoding='utf-8'))['joints']
        mesh = json.loads(mesh_path.read_text(encoding='utf-8'))
        if frame == 'F06':
            # Exact R015 build rule: F05 BODY with F06 RIGHT translated as one group.
            offset = np.asarray(mesh['whole_right_translation_world'])
            for name in ['Rshoulder','Relbow','Rwrist','guard','tip','pommel']:
                joints[name] = (np.asarray(joints[name]) + offset).tolist()
        landmarks = json.loads(landmark_path.read_text(encoding='utf-8'))['projected_joints']
        names = list(joints)
        projected = renderer.camera_project([joints[n] for n in names],180,30)
        p = {n: projected[j] for j,n in enumerate(names)}
        q = lambda n: tuple(float(x)*418/512 for x in landmarks[n])
        for n in ['Rshoulder','Relbow','Rwrist','pommel','guard','tip']:
            xy = p[n][:2]*camera['scale_px_per_unit']+camera['origin']
            assert np.max(np.abs(xy-landmarks[n]))<1e-6, (frame,n,'world/projection mismatch')
        with np.load(depth_path) as depth:
            parts=mesh['parts'];projector=lambda v:renderer.camera_project(v,180,30)
            _, bz, bi = renderer.render_triangles(parts,projector,512,camera['scale_px_per_unit'],camera['origin'],'BODY')
            _, az, ai = renderer.render_triangles(parts,projector,512,camera['scale_px_per_unit'],camera['origin'],'RIGHT_ARM_SWORD')
            front=(ai>0)&(bi>0)&(az>bz+1e-8)
            assert np.array_equal(ai,depth['right_ids']) and np.array_equal(bi,depth['body_ids'])
            assert np.array_equal(front,depth['front'])
        nearest = lambda array: np.asarray(Image.fromarray(array).resize((418,418),Image.Resampling.NEAREST))
        body_ids=nearest(bi);right_ids=nearest(ai);right_front=nearest(front.astype('uint8'))>0
        body_z=nearest(bz.astype('float32'))
        yy,xx=np.mgrid[:418,:418]
        complete=np.zeros((418,418),bool);visible=np.zeros_like(complete);fallback=np.zeros_like(complete)
        primitive_rows=[]

        def add(mask, start, end=None):
            nonlocal complete,visible,fallback
            mask=np.asarray(mask)>0
            s=np.asarray(q(start));e=np.asarray(q(end)) if end else s
            delta=e-s;norm=float(delta@delta)
            t=np.clip(((xx+.5-s[0])*delta[0]+(yy+.5-s[1])*delta[1])/norm,0,1) if norm else np.zeros_like(xx,dtype=float)
            line_z=(1-t)*p[start][2]+t*(p[end][2] if end else p[start][2])
            supported=(right_ids>0)&(body_ids>0)
            # Compare centre depth only against OTHER/BODY geometry, never its own surface.
            unsupported_body=(right_ids==0)&(body_ids>0)
            hidden=(supported&~right_front)|(unsupported_body&(line_z<=body_z+1e-8))
            keep=mask&~hidden
            complete|=mask;visible|=keep;fallback|=mask&unsupported_body
            primitive_rows.append({'primitive':start+('-'+end if end else ''),'stroke_pixels':int(mask.sum()),
                                   'kept_pixels':int(keep.sum()),'body_without_right_surface_pixels':int((mask&unsupported_body).sum()),
                                   'isolated_right_ids_under_stroke':{str(k):int(v) for k,v in zip(*np.unique(right_ids[mask],return_counts=True))}})

        for start,end in segments:
            ink=Image.new('L',(418,418));ImageDraw.Draw(ink).line([q(start),q(end)],fill=255,width=2);add(ink,start,end)
        for name in ['Rshoulder','Relbow','Rwrist']:
            x,y=q(name);ink=Image.new('L',(418,418));ImageDraw.Draw(ink).ellipse((x-2,y-2,x+2,y+2),fill=255);add(ink,name)
        x=i%3*418;y=i//3*418;cell=a[y:y+418,x:x+418]
        assert np.array_equal(complete,(cell==[146,42,79]).all(2)), 'Ink differs from actual historical guide'
        remove=complete&~visible
        base=Image.new('RGBA',(418,418),'white')
        base.alpha_composite(Image.open(volume_path).convert('RGBA').resize((418,418),Image.Resampling.LANCZOS))
        restored=np.asarray(base.convert('RGB'))
        out=b[y:y+418,x:x+418];out[remove]=restored[remove]
        assert np.array_equal(np.any(out!=cell,axis=2),remove)
        assert not (remove&(body_ids==0)).any(), 'Modified a stroke without a BODY occluder'
        removed_atlas[y:y+418,x:x+418]=remove.astype('uint8')*255
        rows.append({'frame':frame,'source_phase':source_frame,'complete_ink_pixels':int(complete.sum()),
                     'removed_ink_pixels':int(remove.sum()),'retained_ink_pixels':int(visible.sum()),
                     'BODY_without_RIGHT_surface_fallback_pixels':int(fallback.sum()),'primitives':primitive_rows})
    guides=BASE/'guides';guides.mkdir()
    shutil.copyfile(BASE/'inputs/full-line-atlas.png',guides/'A-W-full-line.png')
    Image.fromarray(b).save(guides/'B-W-body-visible-line.png')
    Image.fromarray(removed_atlas).save(guides/'removed-ink-mask.png')
    assert np.array_equal(np.any(a!=b,axis=2),removed_atlas>0)
    for i in [1,2,4]:
        # F02/03/05 blade primitive must keep its entire original footprint.
        blade=next(p for p in rows[i]['primitives'] if p['primitive']=='guard-tip')
        assert blade['kept_pixels']==blade['stroke_pixels'], rows[i]['frame']+' visible blade lost'
    write(BASE/'inputs/source-index.json',source_index)
    write(BASE/'checks/guide-delta.json',{'status':'BUILT_PENDING_ORIGINAL_ASTRA_REVIEW',
          'recorded_at_utc':datetime.now(timezone.utc).isoformat(),'builder_sha256':sha(Path(__file__)),
          'same_A_bytes_as_R006':sha(guides/'A-W-full-line.png')==sha(old/'guides/W-action-atlas.png'),
          'A_sha256':sha(guides/'A-W-full-line.png'),'B_sha256':sha(guides/'B-W-body-visible-line.png'),
          'delta_only_removed_original_ink':True,'restoration':'same-coordinate exact original white-backed volume',
          'new_image_calls':0,'frames':rows,'limitation':'Body-only gating, not anatomy correction. Raster-line samples outside RIGHT surface use original 3D centre depth against BODY only; per-primitive fallback counts retained for review.'})
    print(json.dumps({'guides':2,'modified_pixels':int((removed_atlas>0).sum()),'frames':len(rows),'image_calls':0}))


if __name__=='__main__':
    build()
