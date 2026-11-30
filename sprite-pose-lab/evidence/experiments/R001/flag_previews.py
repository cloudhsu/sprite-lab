"""Extra saturated-background evidence for both flagged candidates; no repair."""
from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont

BASE=Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out=BASE/'analysis/FLAG-REVIEW-A01'
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    sheet=Image.new('RGB',(1200,700),'#f1f4ed')
    draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    window=(680,640,880,840)
    for index,arm in enumerate(['A','B']):
        raw=BASE/'attempts'/f'POSE-R001-SE-F05-{arm}-A01/raw.png'
        before=sha(raw)
        image=Image.open(raw).convert('RGBA')
        teal=Image.new('RGBA',image.size,'#009889')
        teal.alpha_composite(image)
        file=out/f'{arm}-teal.png'
        teal.convert('RGB').save(file)
        # Same declared native window for both, display only, never exported as sprite.
        crop=teal.crop(window).resize((600,600),Image.Resampling.NEAREST).convert('RGB')
        sheet.paste(crop,(index*600,65))
        draw.text((index*600+15,15),f'{arm} / SAME NATIVE WINDOW / 3x DISPLAY ONLY',font=font,fill='#203c42')
        assert sha(raw)==before
        rows.append({'arm':arm,'raw_sha256':before,'teal':file.relative_to(BASE).as_posix(),'teal_sha256':sha(file),'raw_unchanged':True})
    sheet.save(out/'hands-fixed-window.png')
    (out/'receipt.json').write_text(json.dumps({'scope':'Review every edge-fringe flagged candidate, plus visible colored residues; no art repair','operator_sha256':sha(Path(__file__)),'display_window_native_xyxy':list(window),'display_scale':3,'arms':rows,'image_calls':0},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'BOTH_FLAGGED_CANDIDATES_PREPARED','image_calls':0}))


if __name__=='__main__':
    main()
