"""Record actual QC and display boards for two native drawing studies; no source mutation."""
from pathlib import Path
import hashlib,json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab'
CHECKER=Path('C:/Users/cloud_hsu/.codex/skills/game-art-pipeline/scripts/check_sprite_crop_integrity.py')

def main():
    base=APP/'research/experiments/R002';out=base/'comparisons';out.mkdir(exist_ok=False)
    groups=[('normal','R002'),('chibi','R003')];font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',22)
    # Each thumbnail is an integer 3x rendering of its original 128px canvas.
    for stage,name in [('03-details.png','final'),('01-base.png','base'),('02-shading.png','shading')]:
        board=Image.new('RGB',(820,430),'#ece8dc');draw=ImageDraw.Draw(board)
        for i,(title,rid) in enumerate(groups):
            with Image.open(APP/f'research/experiments/{rid}/A02/{stage}') as image:
                sprite=image.convert('RGBA').resize((384,384),Image.Resampling.NEAREST)
            board.paste(sprite,(i*410+13,0),sprite);draw.text((i*410+20,393),title+' / 128 canvas',font=font,fill='#203c42')
        board.save(out/(name+'-pair.png'))
    for rid in ['R002','R003']:
        run=APP/'research/experiments'/rid;checks=run/'checks';checks.mkdir(exist_ok=True);calls=[]
        for mode in ['edge-clip','stray-fragment','matte-residue','edge-fringe']:
            paths=[str(run/rev/'final.png') for rev in ['A01','A02']]
            args=[sys.executable,str(CHECKER),mode,*paths];proc=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
            calls.append({'mode':mode,'command':args,'exit_code':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr,'files':2})
        args=[sys.executable,str(CHECKER),'scale-consistency',str(run/'A02/final.png'),str(run/'A01/final.png')]
        proc=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
        calls.append({'mode':'scale-consistency','command':args,'exit_code':proc.returncode,'stdout':proc.stdout,'stderr':proc.stderr,'files':1})
        report={'checker_sha256':hashlib.sha256(CHECKER.read_bytes()).hexdigest(),'calls':calls,
                'not_applicable':{'grid-gutter':'Independent 128px PNGs, not a sheet','sequence-qc':'Static style candidates, not motion frames','region-fill-consistency':'No animated phase sequence'},
                'limits':'Flags require visual review; no flag or exit0 does not prove art/anatomy acceptance.'}
        with (checks/'shared-qc.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
        print(json.dumps({'round':rid,'checker_calls':len(calls),'flags':sum(x['exit_code']==1 for x in calls),'errors':sum(x['exit_code']>1 for x in calls)}))
    catalogs=[]
    for label,rid in groups:
        run=APP/'research/experiments'/rid;variants=[]
        for rev in ['A01','A02']:
            s=json.loads((run/f'drawing-{rev}.json').read_bytes());r=json.loads((run/rev/'receipt.json').read_bytes())
            variants.append({'id':rev,'height_px':r['measured_body_height_px'],'operations':r['command_count'],
                'source':f'../research/experiments/{rid}/drawing-{rev}.json',
                'stages':[{'label':name,'path':f'../research/experiments/{rid}/{rev}/{name}.png'} for name in ['01-base','02-shading','03-details','final']],
                'layers':[{'id':l['id'],'path':f'../research/experiments/{rid}/{rev}/layers/'+l['id']+'.png'} for l in s['layers']]})
        catalogs.append({'id':rid,'label':'一般比例' if label=='normal' else 'Q版','variants':variants})
    (APP/'viewer/paintings.json').write_text(json.dumps({'studies':catalogs,'canvas':[128,128],'image_model_calls':0,'owner_review':'NOT_REVIEWED'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
