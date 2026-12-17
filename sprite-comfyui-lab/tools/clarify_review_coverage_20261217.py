"""Narrow AI-coverage wording; preserve the original owner decision and art."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
LAB=Path(__file__).resolve().parents[1];ROOT=LAB.parent
OWNER=LAB/'research/reviews/OWNER-20261217-01';EXP=LAB/'research/experiments/R003';POST=LAB/'research/publications/COMFYUI-SERIES/posts/U001'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def put(p,data):
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')
meta=json.loads((POST/'post.json').read_bytes());article=LAB/meta['folder'];card=next(article.glob('06_*.png'))
expected=next(x['sha256'] for x in meta['images'] if x['file']==card.name)
if sha(card)!=expected:raise ValueError('Preserve author card changes')
history=POST/'history/OWNER-20261217-A01/CLARIFY-AI-A01';history.mkdir(parents=True,exist_ok=False)
shutil.copyfile(card,history/card.name)
image=Image.open(card).convert('RGBA');draw=ImageDraw.Draw(image)
draw.rectangle((58,375,1022,735),fill='#f4f5ef')
draw.multiline_text((58,380),'已觀測：兩次工作流、兩張原生512²圖\n使用者判斷：兩張皆不採用，臉部歪斜\nAI原覆核未指出兩張臉部歪斜\n未測：局部修圖、骨架控制、連續動作',
    font=ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',33),fill='#24474a',spacing=18)
image.save(card)
prior=json.loads((EXP/'astra-results.json').read_bytes())
put(OWNER/'review-coverage-amendment-A01.json',{'id':'COMFY-OWNER-20261217-01-COVERAGE-A01',
    'original_owner_decision_unchanged':True,'original_AI_receipt':rel(EXP/'astra-results.json'),'original_AI_receipt_sha256':sha(EXP/'astra-results.json'),
    'prior_A02_other_facial_observation':'Angular, smear-like facial features and uneven armor highlights.',
    'clarification':'Prior AI did notice other facial features/head orientation. It did not explicitly report facial skew for both candidates. Do not describe this as no facial observation at all.',
    'original_statistics_field':'AI_prior_explicit_face_flags','field_interpretation':'Counts explicit facial-skew flags only, not every facial observation.',
    'AI_prior_explicit_facial_skew_flags':0,'owner_facial_skew_candidates':2,'owner_reviewed_candidates':2,
    'owner_acceptances':0,'owner_rejections':2,'new_image_calls':0})
with (OWNER/'RESULTS.md').open('a',encoding='utf-8',newline='\n') as stream:stream.write('\n覆核涵蓋補註：舊Astra對A02已寫五官有稜角與塗抹感，A01也記輕微轉頭；不能說先前完全沒有看臉。本次新增的是使用者明確指出「兩張臉部歪斜」並均不採用。原統計的0只計具體歪斜標記，不計所有臉部觀察；詳見review-coverage-amendment-A01.json。\n')
index=json.loads((LAB/'research/reviews/index.json').read_bytes());index['clarifications']=[{'path':rel(OWNER/'review-coverage-amendment-A01.json'),'sha256':sha(OWNER/'review-coverage-amendment-A01.json')}]
(LAB/'research/reviews/index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
meta['sources'].append({'path':rel(OWNER/'review-coverage-amendment-A01.json'),'sha256':sha(OWNER/'review-coverage-amendment-A01.json')})
(POST/'post.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
put(POST/'review-coverage-amendment-A01.json',{'reason':'Astra found A02 already mentioned smear-like facial features; narrow the claim to omitted explicit skew in both candidates.',
    'only_card_changed':rel(card),'before_sha256':expected,'after_sha256':sha(card),'prior_card':rel(history/card.name),
    'source':rel(OWNER/'review-coverage-amendment-A01.json'),'TXT_changed':False,'model_calls':0})
print(json.dumps({'corrected_card_sha256':sha(card),'owner_decision_unchanged':True,'new_image_calls':0}))
