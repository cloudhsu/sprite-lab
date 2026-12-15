"""Validate native command sources and written pixels; does not assign artistic acceptance."""
from pathlib import Path
import json,hashlib,subprocess,sys
import numpy as np
from PIL import Image
from pixel_paint import render
APP=Path(__file__).resolve().parents[1];ROOT=APP.parent

def main():
    rows=[]
    for rid in ['R002','R003']:
        run=APP/'research/experiments'/rid;contract=json.loads((run/'contract.json').read_bytes())
        ref=ROOT/contract['reference']['path']
        if hashlib.sha256(ref.read_bytes()).hexdigest()!=contract['reference']['sha256']:raise ValueError('Reference changed')
        for revision in ['A01','A02']:
            path=run/f'drawing-{revision}.json';source=json.loads(path.read_bytes())
            if source['canvas']!=[128,128]:raise ValueError('Wrong canvas')
            for layer in source['layers']:
                for op in layer['operations']:
                    if op['color'] not in source['palette'] or op['stage'] not in (1,2,3):raise ValueError('Invalid command')
                    points=op.get('points') or ([op['box'][:2],op['box'][2:]] if 'box' in op else [op['at']])
                    if any(type(v)!=int or not 0<=v<128 for point in points for v in point):raise ValueError('Non-native/out-of-canvas coordinate')
            actual=Image.open(run/revision/'final.png').convert('RGBA');replay,layers=render(source)
            if actual.tobytes()!=replay.tobytes():raise ValueError('Saved PNG differs from operation replay')
            if set(actual.getchannel('A').get_flattened_data())!={0,255}:raise ValueError('Nonbinary/empty alpha')
            colors=set(actual.getdata());allowed={tuple(c) for c in source['palette'].values()}|{(0,0,0,0)}
            if not colors.issubset(allowed):raise ValueError('Unplanned interpolated colors')
            # Visible body bounds from separate semantic body mask, not weapon bbox.
            mask=Image.open(run/revision/'body-mask.png');box=mask.getbbox();receipt=json.loads((run/revision/'receipt.json').read_bytes())
            if box[3]-box[1]!=receipt['measured_body_height_px']:raise ValueError('Body measurement drift')
            rows.append({'round':rid,'revision':revision,'status':'PASS','source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                         'png_sha256':hashlib.sha256((run/revision/'final.png').read_bytes()).hexdigest(),
                         'body_height_px':box[3]-box[1],'command_count':receipt['command_count'],'layers':len(layers)})
    fixture={'canvas':[8,8],'palette':{'clear':[0,0,0,0],'ink':[20,20,30,255],'light':[220,220,230,255]},'layers':[
        {'id':'base','operations':[{'stage':1,'tool':'rect','color':'light','box':[0,0,7,7]}]},
        {'id':'foreground','operations':[{'stage':1,'tool':'polygon','color':'clear','points':[[1,1],[6,1],[6,6],[1,6]],'outline':'ink'},
            {'stage':2,'tool':'fill','color':'light','at':[3,3]},
            {'stage':3,'tool':'pixels','color':'ink','points':[[3,3]]},
            {'stage':3,'tool':'erase','color':'clear','box':[6,6,6,6]}]}]}
    im,parts=render(fixture)
    if im.getpixel((3,3))!=(20,20,30,255) or im.getpixel((1,1))!=(20,20,30,255):raise ValueError('Fixture brush/fill/layer failure')
    # Erasing foreground exposes the unchanged lower layer.
    if im.getpixel((6,6))!=(220,220,230,255):raise ValueError('Erase/layer failure')
    out=APP/'research/experiments/R002/checks';out.mkdir(exist_ok=True)
    im.save(out/'tool-fixture.png')
    r={'status':'PASS','scope':'Four native candidates + tool operation fixture, not art acceptance','candidates':rows,
       'fixture':['transparent canvas','palette selection','polygon/outline','rect','flood fill','pixel brush','erase reveals underlying layer','replay'],
       'new_generation_calls':0,'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    with (out/'mechanical.json').open('x',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({'status':'PASS','native_candidates':len(rows),'tool_fixture':True,'generation_calls':0}))

if __name__=='__main__':main()
