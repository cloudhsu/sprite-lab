from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];APP=ROOT/'sprite-pixel-lab';OUT=APP/'research/experiments/R002/comparisons'

def pair(paths,labels,name,background='#ece8dc',crop=None,scale=3):
    images=[]
    for p in paths:
        with Image.open(p) as im:images.append(im.convert('RGBA').crop(crop) if crop else im.convert('RGBA'))
    w,h=images[0].size;board=Image.new('RGB',((w*scale+26)*2,h*scale+46),background);d=ImageDraw.Draw(board)
    face=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',22)
    for i,(im,label) in enumerate(zip(images,labels)):
        im=im.resize((w*scale,h*scale),Image.Resampling.NEAREST);x=i*(w*scale+26)+13;board.paste(im,(x,0),im)
        d.text((x,h*scale+6),label,font=face,fill='#203c42' if background!='#252b3a' else '#ece8dc')
    path=OUT/name
    if path.exists():raise FileExistsError(path)
    board.save(path)

def main():
    run=APP/'research/experiments'
    pair([run/'R002/A01/final.png',run/'R002/A02/final.png'],['Normal A01','Normal A02'],'normal-revision.png')
    pair([run/'R003/A01/final.png',run/'R003/A02/final.png'],['Q A01 eyes','Q A02 eyes'],'q-eye-revision.png',crop=(46,58,82,78),scale=8)
    pair([run/'R002/A02/final.png',run/'R003/A02/final.png'],['Normal / 106px','Chibi / 76px'],'dark-final-pair.png',background='#252b3a')

if __name__=='__main__':main()
