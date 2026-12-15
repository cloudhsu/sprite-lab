"""Native Pyxel A/B rendering, deterministic headless capture or live desktop playback."""
from pathlib import Path
import argparse
import bisect
import hashlib
import json
import time
import pyxel
from PIL import Image

APP=Path(__file__).resolve().parents[1]
RUN=APP/'research/experiments/R001'


def phase_at(ms,durations):
    boundaries=[];s=0
    for duration in durations:
        s+=duration;boundaries.append(s)
    return bisect.bisect_right(boundaries,ms%s)


class Player:
    def __init__(self,headless=False):
        self.data=json.loads((APP/'viewer/data.json').read_bytes())
        self.durations=self.data['fixed']['timing_ms'];self.paused=False;self.ms=0;self.last=time.perf_counter()
        self.images=[]
        pyxel.init(320,190,title='Sprite Pixel Lab - R001',fps=200 if headless else 60,
                   display_scale=3,capture_scale=1,capture_sec=0,headless=headless)
        if list(pyxel.colors)!=self.data['fixed']['palette_rgb']:
            raise ValueError('Runtime palette changed')
        for variant in self.data['variants']:
            sequence=[]
            for frame in variant['frames']:
                path=APP/frame['output']
                if hashlib.sha256(path.read_bytes()).hexdigest()!=frame['output_sha256']:
                    raise ValueError('Derived input hash changed')
                with Image.open(path) as im:
                    rows=[''.join(format(v,'x') for v in list(im.getdata())[y*128:(y+1)*128]) for y in range(128)]
                surface=pyxel.Image(128,128);surface.set(0,0,rows);sequence.append(surface)
            self.images.append(sequence)

    def update(self):
        now=time.perf_counter();delta=(now-self.last)*1000;self.last=now
        if pyxel.btnp(pyxel.KEY_SPACE):self.paused=not self.paused
        if pyxel.btnp(pyxel.KEY_R):self.ms=0
        if not self.paused:self.ms+=delta

    def draw(self):
        f=phase_at(self.ms,self.durations)
        pyxel.cls(1);pyxel.rect(160,0,160,190,7)
        for i in range(2):
            x=16+i*160
            pyxel.line(i*160,140,i*160+159,140,3)
            pyxel.line(x+64,135,x+64,145,8)
            pyxel.blt(x,28,self.images[i][f],0,0,128,128,colkey=0)
            pyxel.text(x,8,['A NEAREST','B LANCZOS'][i],7 if i==0 else 1)
        pyxel.text(8,164,f'F{f+1:02} 745ms | SPACE pause R reset',6)
        pyxel.text(8,177,'Nominal ground. Owner NOT REVIEWED.',6)


def smoke():
    dest=RUN/'native';dest.mkdir(exist_ok=False)
    start=time.perf_counter();p=Player(True);trace=[];captured=set()
    for tick in range(298):
        p.ms=tick*5;p.draw();f=phase_at(p.ms,p.durations)
        if f not in captured:
            pyxel.screen.save(str(dest/f'F{f+1:02}.png'),1);captured.add(f)
        trace.append({'tick':tick,'simulation_ms':p.ms,'frame':f+1,'pyxel_frame_count':pyxel.frame_count})
        pyxel.flip()
    result={'status':'NATIVE_HEADLESS_RENDERED','headless':True,'logical_viewport':[320,190],
        'clock':'Deterministic 5ms simulation steps; not wall-clock timing certification',
        'simulated_duration_ms':1490,'action_cycles':2,'render_ticks':len(trace),
        'captured_phases':sorted(f+1 for f in captured),'trace':trace,
        'wall_elapsed_seconds':round(time.perf_counter()-start,6),
        'renderer':'Pyxel native Image.set + blt + screen.save + flip',
        'limits':['Headless desktop only; interactive window and device not run',
                  'Nominal ground is not foot-contact validation','No gameplay displacement/collision claim'],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    (dest/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='trace'},ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');args=p.parse_args()
    if args.smoke:smoke()
    else:
        app=Player();pyxel.run(app.update,app.draw)
