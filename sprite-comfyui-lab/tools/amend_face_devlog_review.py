"""Apply two original-Astra copy/card fixes while preserving reviewed versions."""
from pathlib import Path
import json,hashlib
from PIL import ImageFont
from build_face_trial_devlog import canvas,text,paste,FONT
ROOT=Path(__file__).resolve().parents[2];LAB=ROOT/'sprite-comfyui-lab';BASE=LAB/'research/experiments/R004'
post=LAB/'research/publications/COMFYUI-SERIES/posts/U002';meta=json.loads((post/'post.json').read_bytes());article=LAB/meta['folder']
txt=article/'發文內容.txt';card=article/'05_結果與限制.png'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
history=post/'history/REVIEW-A01';history.mkdir(parents=True,exist_ok=False)
before=[]
for p in [txt,card]:
    before.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)})
    with (history/(p.name+'.snapshot' if p.suffix=='.txt' else p.name)).open('xb') as f:f.write(p.read_bytes())
s=txt.read_text('utf-8');old='影像模型名稱未公開。'
if s.count(old)!=1:raise ValueError('Expected one reviewed copy phrase')
txt.write_text(s.replace(old,'這兩次工具回傳未提供底層影像模型名稱。'),encoding='utf-8',newline='\n')
im,d=canvas(5,'兩張新合成，仍待作者驗收')
text(d,'同一128²範圍，皆放大3倍觀察。',(58,350),32)
for label,x in [('A｜整圖輸入',316),('B｜頭頸裁圖輸入',766)]:d.text((x,450),label,font=ImageFont.truetype(FONT,30),fill='#24474a',anchor='mm')
paste(im,BASE/'diagnostics/final-head-A.png',(124,525),3);paste(im,BASE/'diagnostics/final-head-B.png',(574,525),3)
text(d,'遮罩外0差是貼回保護；\n臉是否自然、交界是否有接縫，要另看。',(58,1010),34)
im.save(card)
with (post/'review-amendment-A01.json').open('x',encoding='utf-8') as f:
    json.dump({'reason':'Original Astra: narrow model-name observation to actual two tool returns; center A/B labels over their actual insets.',
        'before':before,'after':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in [txt,card]],
        'art_insets':'same final128 native pixels, nearest3x; no character edit','owner_review':{'status':'NOT_REVIEWED','label':'作者尚未驗收'},'online_change':False},f,ensure_ascii=False,indent=2);f.write('\n')
print('Two Astra copy/card fixes applied; before versions retained')
