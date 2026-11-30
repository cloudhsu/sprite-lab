"""Round-owned pose references and packets; no image generation or source edits.

Uses the existing projected joints and 3D guide. The new drawings are technical
pose guides, not character artwork or a substitute for the image generator.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if path.exists():
        if path.read_bytes() == text.encode('utf-8'):
            return
        raise ValueError('Preserve changed existing artifact: ' + str(path))
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(text)


def main():
    sources = {
        'identity.png': 'sprite-layer-lab/evidence/experiments/R016/composites/R016-V002/SE-F01.png',
        'volume-source.png': 'sprite-layer-lab/evidence/experiments/R015/guides/SE/F05/color-shading.png',
        'projected-joints.json': 'sprite-layer-lab/evidence/experiments/R015/guides/SE/F05/landmarks.json',
        'world-joints.json': 'sprite-layer-lab/evidence/experiments/R014/model/F05-landmarks.json',
        'mesh.json': 'sprite-layer-lab/evidence/experiments/R015/model/shared/F05-mesh.json',
        'camera.json': 'sprite-layer-lab/evidence/experiments/R015/model/camera.json',
        'projector.py': 'sprite-layer-lab/evidence/experiments/R004/pose3d_renderer.py',
        'ART_BRIEF.md': 'sprite-layer-lab/ART_BRIEF.md',
        'action-timeline.json': 'sprite-layer-lab/action-timeline.json',
        'actors.json': 'sprite-layer-lab/actors.json',
        'parent-hold-before.json': 'sprite-layer-lab/runtime/generation-hold.json',
    }
    for name in sources.values():
        if not (ROOT / name).is_file():
            raise SystemExit('Missing source: ' + name)
    rows = []
    for name, source in sources.items():
        target = BASE / 'inputs' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if sha(target) != sha(ROOT / source):
                raise SystemExit('Existing input differs: ' + str(target))
        else:
            shutil.copyfile(ROOT / source, target)
        rows.append({'source': source, 'copy': target.relative_to(BASE).as_posix(), 'sha256': sha(target)})
    joints = json.loads((BASE / 'inputs/projected-joints.json').read_text(encoding='utf-8'))
    world = json.loads((BASE / 'inputs/world-joints.json').read_text(encoding='utf-8'))
    camera = json.loads((BASE / 'inputs/camera.json').read_text(encoding='utf-8'))
    points = {name: np.array(value) * 1254 / 512 for name, value in joints['projected_joints'].items()}
    # Reuse the project's camera formula, checked against all supplied landmark bytes.
    import importlib.util
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('pose_r001_projector', BASE / 'inputs/projector.py')
    projector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(projector)
    world_points = world['joints']
    errors = []
    for name in points:
        projected = projector.camera_project(np.array([world_points[name]]), -45, 30)[0, :2]
        expected = projected * camera['scale_px_per_unit'] * 1254 / 512 + np.array(camera['origin']) * 1254 / 512
        errors.append(float(np.linalg.norm(points[name] - expected)))
    if max(errors) > 1e-6:
        raise SystemExit('World joints and projected reference disagree')
    font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 19)
    overlay = Image.new('RGBA', (1254, 1254))
    draw = ImageDraw.Draw(overlay)
    chains = [(['hip', 'chest', 'neck', 'head'], '#35414b'),
              (['Rhip', 'Rknee', 'Rankle'], '#d74054'), (['Lhip', 'Lknee', 'Lankle'], '#126ad1'),
              (['chest', 'Rshoulder', 'Relbow', 'Rwrist'], '#d74054'),
              (['chest', 'Lshoulder', 'Lelbow', 'Lwrist'], '#126ad1'),
              (['Rhip', 'Lhip'], '#35414b'), (['Rwrist', 'guard', 'tip'], '#bd8500'),
              (['pommel', 'guard'], '#bd8500')]
    for chain, color in chains:
        coordinates = [tuple(points[name]) for name in chain]
        draw.line(coordinates, fill='white', width=14)
        draw.line(coordinates, fill=color, width=7)
    for name, point in points.items():
        x, y = point
        color = '#d74054' if name.startswith('R') else '#126ad1' if name.startswith('L') else '#35414b'
        draw.ellipse((x-7, y-7, x+7, y+7), fill=color, outline='white', width=2)
        if name in ['Rshoulder', 'Relbow', 'Rwrist', 'Lshoulder', 'Lelbow', 'Lwrist', 'Lankle', 'Rankle', 'tip']:
            # Labels identify anatomy; they are not character content.
            positions = {'Rshoulder': (-165, 12), 'Relbow': (-130, 38), 'Rwrist': (20, -75),
                         'Lshoulder': (-35, -65), 'Lelbow': (-120, -43), 'Lwrist': (12, 62)}
            offset = positions.get(name, (9, 8))
            labels = {'Rwrist': 'R grip proxy*', 'Lwrist': 'L hand proxy*'}
            label_at = (x+offset[0], y+offset[1])
            draw.line(((x, y), label_at), fill=color, width=1)
            draw.text(label_at, labels.get(name, name), fill=color, stroke_width=2, stroke_fill='white', font=font)
    ground = float(joints['pivot'][1])
    draw.line((125, ground, 1129, ground), fill='#52836e', width=2)
    draw.line((627, ground-12, 627, ground+12), fill='#52836e', width=3)
    draw.text((55, 45), 'SE / F05 / RIGHT = red / LEFT = blue / sword = gold', fill='#203c42', font=font)
    draw.text((55, 74), 'X-ray joint guide: a hidden joint is NOT a request for a visible limb.', fill='#203c42', font=font)
    draw.text((55, 103), 'Fixed 1254 canvas; green cross = root-ground pivot, not both shoe soles.', fill='#203c42', font=font)
    draw.text((55, 132), '* Grip/hand centres are rig proxies, NOT observed wrist bones.', fill='#203c42', font=font)
    (BASE / 'guides').mkdir(exist_ok=True)
    overlay.save(BASE / 'guides/common-overlay.png')
    blank = Image.new('RGBA', overlay.size, 'white')
    blank.alpha_composite(overlay)
    blank.convert('RGB').save(BASE / 'guides/A-skeleton.png')
    volume = Image.new('RGBA', overlay.size, 'white')
    source = Image.open(BASE / 'inputs/volume-source.png').convert('RGBA')
    source_size = source.size
    if source_size not in [(512, 512), overlay.size]:
        raise SystemExit('Unexpected guide canvas')
    if source_size != overlay.size:
        source = source.resize(overlay.size, Image.Resampling.LANCZOS)
    volume.alpha_composite(source)
    volume.alpha_composite(overlay)
    volume.convert('RGB').save(BASE / 'guides/B-skeleton-volume.png')
    common = '''Anatomical RIGHT holds the single sword; anatomical LEFT is empty. Generate ONE complete white-haired adult swordsman sprite, not separate components or a sheet.
Reference 1 supplies identity, clothing, materials and 2D line/cel-shading style ONLY. Its standing pose is NOT the target. Reference 2 supplies the entire target pose, orthographic camera, proportions and fixed-canvas placement. Red marks anatomical RIGHT, blue LEFT, gold sword. These are technical annotations, never output content. The skeleton is X-ray: naturally hidden parts must remain hidden in the finished character.
Same silver-white short layered hair, navy short coat with pale-gray trim, gray shoulder armor and forearm bracers, brown belt, dark trousers and rounded dark leather boots. Finished 2D clean dark line art and two-step cel shading; no 3D block surfaces.
SE front three-quarter view, facing screen-right and viewer, orthographic camera pitched down 30 degrees. F05 of an overhead sword practice movement: LEFT leg leads a planted forward lunge, RIGHT leg supports behind; torso leans/turns with the RIGHT arm following the target shoulder/elbow chain and grip point. The R grip proxy marks the centre of the grasp, NOT the wrist cuff or wrist bone. Keep target sword foreshortening and one straight blade-hilt axis; no lengthening to compensate projection. LEFT arm follows its target chain with a relaxed empty LEFT hand, natural thumb opposition, neutral wrist and no extra forearm twist. Do not mirror a right palm onto it or expose a hidden palm by twisting the wrist. Preserve distinct left/right boots and continuous shoulder/sleeve joins.
Exactly one square transparent RGBA character image. Match the full reference-2 coordinate frame; do not crop, recenter, enlarge, flip or independently rescale the figure to fill the canvas. Requested canvas 1254x1254; returned dimensions will be measured. Full silhouette and sword stay in view. The green pivot is a coordinate reference, not a command to force both shoes onto a horizontal line. No text, colored bones, guide pixels, grid, ground line, shadow, motion trail, special effect, extra weapon, duplicate hand, reference panel or background in the output. Only one candidate; no alternate or cleaned copy.'''
    write(BASE / 'contracts/common-prompt.txt', common + '\n')
    for arm, guide in [('A', 'A-skeleton.png'), ('B', 'B-skeleton-volume.png')]:
        job = f'POSE-R001-SE-F05-{arm}-A01'
        folder = BASE / 'attempts' / job
        refs = [BASE / 'inputs/identity.png', BASE / 'guides' / guide]
        packet = {'prompt': common, 'transparent_background': True, 'referenced_image_paths': [str(p) for p in refs]}
        write(folder / 'prompt.txt', common + '\n')
        write(folder / 'tool-packet.json', packet)
        write(folder / 'inputs.json', {'lab_id': 'pose', 'experiment_id': 'R001', 'job_id': job,
              'arm': arm, 'guide_factor': 'SKELETON_ONLY' if arm == 'A' else 'SAME_SKELETON_PLUS_3D_VOLUME',
              'references': [{'order': index+1, 'role': 'IDENTITY_STYLE_ONLY_NOT_POSE' if index == 0 else 'TARGET_POSE_FIXED_CANVAS', 'path': str(p), 'sha256': sha(p)} for index, p in enumerate(refs)],
              'prompt_sha256': sha(folder/'prompt.txt'), 'requested_model': 'gpt-6-luna', 'backing_image_model': 'UNKNOWN', 'output_path': str(folder/'raw.png')})
    write(BASE / 'inputs/source-index.json', {'sources': rows, 'identity_art_owner_status': 'NOT_REVIEWED',
          'identity_scope': 'Existing provisional style reference; hands/boots are not accepted anatomy targets.',
          'guide_scope': 'Existing synthetic 3D choreography, not observed anatomy or final pixels.'})
    write(BASE / 'checks/guide-build.json', {'status': 'BUILT_PENDING_ASTRA_REVIEW', 'projected_joint_count': len(points),
          'max_world_projection_residual_px': max(errors), 'common_overlay_identical': True, 'native_canvas': [1254,1254],
          'volume_guide_processing': {'input_size': list(source_size), 'output_size': list(overlay.size), 'resampler': 'LANCZOS' if source_size != overlay.size else 'NONE', 'scope': 'Technical guide only, never generated character repair'},
          'pivot': joints['pivot'], 'left_fk': world['left_FK'], 'left_palm_normal': world['left_palm_normal'],
          'left_thumb_radial_axis': world['left_radial_thumb_axis'], 'new_image_calls': 0,
          'limits': ['x-ray skeleton does not encode visibility by itself', '3D mesh remains an experimental guide', 'right hand proxy lacks observed finger truth']})
    print(json.dumps({'status': 'POSE_R001_INPUTS_BUILT', 'copied_sources': len(rows), 'guide_joint_count': len(points), 'image_calls': 0}))


if __name__ == '__main__':
    main()
