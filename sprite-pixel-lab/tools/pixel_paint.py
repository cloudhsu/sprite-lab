"""Native integer-grid drawing from editable commands; no resampling or image generation."""
from pathlib import Path
import hashlib
import json
import time
from PIL import Image, ImageDraw


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def apply_operation(image,op,palette):
    draw=ImageDraw.Draw(image);tool=op['tool'];color=tuple(palette[op['color']])
    if tool=='polygon':
        points=[tuple(p) for p in op['points']];draw.polygon(points,fill=color)
        if op.get('outline'):draw.line(points+[points[0]],fill=tuple(palette[op['outline']]),width=1)
    elif tool=='line':draw.line([tuple(p) for p in op['points']],fill=color,width=op.get('width',1))
    elif tool=='rect':draw.rectangle(tuple(op['box']),fill=color)
    elif tool=='pixels':
        for point in op['points']:draw.point(tuple(point),fill=color)
    elif tool=='erase':draw.rectangle(tuple(op['box']),fill=(0,0,0,0))
    elif tool=='fill':ImageDraw.floodfill(image,tuple(op['at']),color,thresh=0)
    else:raise ValueError('Unknown drawing operation: '+tool)


def render(source,stage=3):
    size=tuple(source['canvas']);layers=[]
    for layer in source['layers']:
        im=Image.new('RGBA',size,(0,0,0,0))
        for op in layer['operations']:
            if op['stage']<=stage:apply_operation(im,op,source['palette'])
        layers.append((layer,im))
    canvas=Image.new('RGBA',size,(0,0,0,0))
    for _,im in layers:canvas.alpha_composite(im)
    return canvas,layers


def export(source_path,destination):
    source_path=Path(source_path);destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
    source=json.loads(source_path.read_bytes());started=time.perf_counter();events=[]
    for stage,label in [(1,'base'),(2,'shading'),(3,'details')]:
        before=time.perf_counter();image,layers=render(source,stage)
        image.save(destination/f'{stage:02}-{label}.png')
        events.append({'stage':stage,'label':label,'draw_seconds':round(time.perf_counter()-before,6),
                       'operations_applied':sum(o['stage']<=stage for l in source['layers'] for o in l['operations'])})
    (destination/'layers').mkdir()
    body=Image.new('L',tuple(source['canvas']),0)
    for layer,im in layers:
        im.save(destination/'layers'/(layer['id']+'.png'))
        if layer.get('kind')!='weapon':
            from PIL import ImageChops
            body=ImageChops.lighter(body,im.getchannel('A'))
    body.save(destination/'body-mask.png')
    image.save(destination/'final.png')
    # Independent replay is from the saved, decoded command source.
    replay,_=render(json.loads(source_path.read_bytes()))
    if replay.tobytes()!=image.tobytes():raise AssertionError('Command replay differs')
    box=body.getbbox()
    result={'source_sha256':digest(source_path),'renderer_sha256':digest(__file__),
        'canvas':source['canvas'],'body_bbox_excluding_weapon':list(box),
        'measured_body_height_px':box[3]-box[1],
        'height_basis':'Union of native body layers including visible hair/boots; excludes separate weapon layer. Requires visual landmark review.',
        'palette_colors_used':len(image.getcolors(128*128) or []),'alpha_values':sorted(set(image.getchannel('A').get_flattened_data())),
        'command_count':sum(len(l['operations']) for l in source['layers']),
        'layer_count':len(layers),'stages':events,'replay_pixels_equal':True,
        'tool_elapsed_seconds':round(time.perf_counter()-started,6),
        'new_image_model_calls':0,'operator':'root AI via integer-grid Pillow drawing commands',
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    (destination/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result
