"""Append-only correction: same-background pairs and once playback. Keeps A01 evidence."""
import argparse
import json
import time
from pathlib import Path
import pyxel
from pyxel_player import Player, phase_at, RUN


def phase_once(ms,durations):
    return phase_at(min(max(0,ms),sum(durations)-0.001),durations)


class CorrectedPlayer(Player):
    background=0
    def update(self):
        super().update()
        self.ms=min(self.ms,sum(self.durations))

    def draw(self):
        f=phase_once(self.ms,self.durations)
        pyxel.cls(self.background)
        ink=7 if self.background==0 else 1
        for i in range(2):
            x=16+i*160
            pyxel.line(i*160,140,i*160+159,140,3)
            pyxel.line(x+64,135,x+64,145,8)
            pyxel.blt(x,28,self.images[i][f],0,0,128,128,colkey=0)
            pyxel.text(x,8,['A NEAREST','B LANCZOS'][i],ink)
        pyxel.text(8,164,f'F{f+1:02} ONCE 745ms | SPACE pause R reset',ink)
        pyxel.text(8,177,'Nominal ground. Owner NOT REVIEWED.',ink)


def smoke():
    dest=RUN/'native-A02';dest.mkdir(exist_ok=False)
    start=time.perf_counter();p=CorrectedPlayer(True);trace=[];captures=[]
    for name,index in [('dark',0),('light',7)]:
        p.background=index;captured=set()
        for tick in range(149):
            p.ms=tick*5;p.draw();f=phase_once(p.ms,p.durations)
            if f not in captured:
                path=dest/f'{name}-F{f+1:02}.png';pyxel.screen.save(str(path),1)
                captured.add(f);captures.append(path.name)
            trace.append({'background':name,'simulation_ms':p.ms,'frame':f+1,'pyxel_frame_count':pyxel.frame_count})
            pyxel.flip()
        p.ms=745;p.draw()
        if phase_once(p.ms,p.durations)!=7 or phase_once(2000,p.durations)!=7:
            raise AssertionError('Once playback did not hold F08')
    import hashlib
    result={'status':'NATIVE_HEADLESS_RENDERED_A02','headless':True,'viewport':[320,190],
        'paired_backgrounds':{'dark':0,'light':7},'once_clips':2,'clip_ms':745,'render_ticks':298,
        'clock':'Deterministic 5ms simulation; not wall-clock playback certification',
        'capture_files':captures,'trace':trace,'end_holds_F08':True,
        'wall_elapsed_seconds':round(time.perf_counter()-start,6),
        'code':[{'path':x.name,'sha256':hashlib.sha256(x.read_bytes()).hexdigest()} for x in [Path(__file__),Path(__file__).with_name('pyxel_player.py')]],
        'limits':['Headless desktop rendering only; interactive window/device not run',
                  'Dark/light are scene palette colors 0/7, both variants use same background per capture',
                  'Source body motion unchanged; no contact or anatomy acceptance'],
        'owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'}}
    (dest/'receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='trace'},ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--smoke',action='store_true');args=p.parse_args()
    if args.smoke:smoke()
    else:
        app=CorrectedPlayer();pyxel.run(app.update,app.draw)
