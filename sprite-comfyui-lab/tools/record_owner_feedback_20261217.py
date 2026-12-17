"""Append the owner's R003 rejection; preserve experiments and prior journal art."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont

LAB=Path(__file__).resolve().parents[1];ROOT=LAB.parent
EXP=LAB/'research/experiments/R003';DEST=LAB/'research/reviews/OWNER-20261217-01'
POST=LAB/'research/publications/COMFYUI-SERIES/posts/U001'
QUOTE='兩個都不行啊,臉都是歪的'
EXPECTED={'A01':'5e1122b27d09d3bc0a70262c753eaa9b983c85c495d8f511b289a36cf898e1ce',
          'A02':'3eb913aacd80178c83f4471c4b74c8a3aeb13cdb5669fb81cd4700b8b460cda3'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def put(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,ensure_ascii=False,indent=2);stream.write('\n')

if DEST.exists():raise ValueError('Append-only event already exists')
meta=json.loads((POST/'post.json').read_bytes());article=LAB/meta['folder']
latest=json.loads((EXP/'astra-delivery-A01.json').read_bytes())
public=[article/'發文內容.txt',*sorted(article.glob('*.png'))]
if len(public)!=7:raise ValueError('Expected one TXT and six PNG')
for p in public:
    if sha(p)!=latest['source_sha256'][rel(p)]:raise ValueError('Preserve author changes: '+rel(p))
for tag,digest in EXPECTED.items():
    if sha(EXP/'jobs'/tag/'raw.png')!=digest:raise ValueError('Raw context changed')
protected=sorted(p for p in EXP.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
protected.append(ROOT/'sprite-layer-lab/runtime/generation-hold.json')
put(DEST/'before.json',{'protected_files':[{'path':rel(p),'sha256':sha(p)} for p in protected],
    'journal_before':[{'path':rel(p),'sha256':sha(p)} for p in public],'metadata_sha256':sha(POST/'post.json')})
report=DEST/'user-feedback.txt';report.write_text(QUOTE+'\n',encoding='utf-8',newline='\n')
rejected=[{'job_id':'COMFY-R003-'+tag,'tag':tag,'stage':'raw','path':rel(EXP/'jobs'/tag/'raw.png'),'sha256':digest,
           'status':'REJECTED','label':'使用者不採用：臉部歪斜','reason_code':'FACE_DISTORTION','reason_verbatim':'臉都是歪的'} for tag,digest in EXPECTED.items()]
decision={'id':'COMFY-OWNER-20261217-01','date':'2026-12-17','source':'User feedback in this conversation',
    'original_user_wording':QUOTE,'source_report':{'path':rel(report),'sha256':sha(report)},'experiment_id':'R003',
    'reviewed_assets':2,'accepted':[],'rejected':rejected,'not_reviewed_assets_in_this_pair':0,
    'scope':'Only these two exact raw candidates. No claim that all small models or ComfyUI fail, and no acceptance/rejection of the journal text itself.',
    'AI_coverage_gap':'Prior AI report did not explicitly flag facial distortion. This owner finding is appended, not retroactively added to old AI receipts.',
    'next_step':'Do not expand this unaccepted recipe into directions or animation. Any repair/comparison needs a new bounded trial; do not alter these raws.',
    'new_image_calls':0,'frozen_experiment_files_rewritten':False}
put(DEST/'decision.json',decision)
put(LAB/'research/reviews/index.json',{'schema':'comfy-owner-review-index-1','policy':'Append-only decisions bound to exact assets; current UI is a projection.',
    'decisions':[{'path':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')}]})
put(EXP/'amendments/OWNER-20261217-A01.json',{'id':'R003-OWNER-A01','decision':rel(DEST/'decision.json'),'decision_sha256':sha(DEST/'decision.json'),
    'owner_reviewed_candidates':2,'owner_rejected_candidates':2,'owner_accepted_candidates':0,'owner_not_reviewed_candidates':0,
    'reason':'臉部歪斜','scope':'R003 A01/A02 raw only; original statistics and execution remain historical snapshots.',
    'program_outputs_completed':2,'new_image_calls':0})
put(DEST/'statistics.json',{'scope':'R003 two exact raw candidates; owner evaluation, separate from transport/program checks.',
    'owner_reviews':2,'owner_acceptances':0,'owner_rejections':2,'owner_not_reviewed':0,
    'owner_acceptance_fraction':{'numerator':0,'denominator':2},'owner_face_issue_candidates':{'numerator':2,'denominator':2},
    'owner_reason_categories':1,'AI_prior_explicit_face_flags':0,'AI_prior_face_coverage_scope':'Not an AI PASS or false-acceptance rate; prior report omitted this explicit issue.',
    'graph_submissions_unchanged':2,'decoded_PNGs_unchanged':2,'additional_image_calls':0})
(DEST/'RESULTS.md').write_text('''# R003使用者回饋更新

使用者原文：「兩個都不行啊,臉都是歪的」。對應A01／seed42與A02／seed43兩張raw，已各以SHA-256綁定。

- 執行完成：2/2；使用者審閱：2/2；不採用：2/2；接受：0/2。
- 使用者指出的原因是兩張臉部歪斜。先前AI未明確列出這個臉部問題，保留為覆核涵蓋不足。
- 這是這兩張候選的判斷，沒有推論為所有小模型／ComfyUI的品質結論；也沒有判定歪斜來自模型、取樣或解碼哪一環。
- 不以本組設定擴方向或動畫。後續若研究參照或局部修圖，須另立具名對照；兩張原圖、原時間、原RAM錯誤與更正都不回寫。

U001仍是一篇未發布草稿。文章本身作者尚未驗收，與兩張圖片已被退回分開記錄。
''',encoding='utf-8',newline='\n')

history=POST/'history/OWNER-20261217-A01';history.mkdir(parents=True,exist_ok=False)
for p in public:shutil.copyfile(p,history/p.name)
shutil.copyfile(POST/'post.json',history/'post.json')
copy=(article/'發文內容.txt').read_text(encoding='utf-8')
changes={'兩張圖目前作者尚未驗收。':'使用者檢視後確認兩張都不採用，原因是臉部歪斜。',
         '這次用CPU跑SDXS，兩次512×512都完成。':'這次用CPU跑SDXS，兩次512×512都完成；使用者兩張都退回，原因是臉部歪斜。',
         '人物品質與像素工藝仍待作者驗收。':'使用者已判兩張不採用，原因是臉部歪斜；本輪素材接受為0/2。',
         '這是本機可行性，不是人物品質驗收；兩張圖作者尚未驗收。':'這輪只能證明本機可執行；使用者兩張都不採用，原因是臉部歪斜（0/2接受）。'}
for a,b in changes.items():
    if copy.count(a)!=1:raise ValueError('Unexpected journal source fragment')
    copy=copy.replace(a,b)
(article/'發文內容.txt').write_text(copy,encoding='utf-8',newline='\n')
font=lambda size:ImageFont.truetype('C:/Windows/Fonts/msjh.ttc',size)
for number,p in enumerate(sorted(article.glob('*.png')),1):
    image=Image.open(p).convert('RGBA');draw=ImageDraw.Draw(image)
    draw.rectangle((58,1235,1022,1330),fill='#f4f5ef')
    draw.text((58,1240),'兩圖不採用：臉部歪斜｜文章尚未驗收',font=font(25),fill='#943535')
    if number==1:
        draw.rectangle((58,1080,1022,1185),fill='#f4f5ef')
        draw.text((58,1100),'原生512×512；兩張因臉部歪斜不採用',font=font(31),fill='#943535')
    elif number in (3,4):
        draw.text((58,458),'使用者回饋：這張不採用，臉部歪斜',font=font(28),fill='#943535')
    elif number==6:
        draw.rectangle((58,375,1022,735),fill='#f4f5ef')
        draw.multiline_text((58,380),'已觀測：兩次工作流、兩張原生512²圖\n使用者判斷：兩張皆不採用，臉部歪斜\nAI原覆核未明列臉部問題，需補強\n未測：局部修圖、骨架控制、連續動作',font=font(33),fill='#24474a',spacing=18)
    image.save(p)
insets=[]
for number,tag,y in ((1,'A01',520),(3,'A01',510),(4,'A02',510)):
    p=next(article.glob(f'{number:02}_*.png'))
    same=Image.open(p).convert('RGBA').crop((284,y,796,y+512)).tobytes()==Image.open(EXP/'jobs'/tag/'raw.png').convert('RGBA').tobytes()
    insets.append({'card':p.name,'raw':tag,'pixels_unchanged':same})
if not all(x['pixels_unchanged'] for x in insets):raise ValueError('Journal update changed source-art inset')
meta['art_owner_review']={'status':'REJECTED','label':'兩張圖均因臉部歪斜不採用','reviewed':2,'rejected':2,'accepted':0,
                          'source':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')}
meta['sources'].append({'path':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')})
(POST/'post.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
put(POST/'owner-feedback-amendment-20261217-A01.json',{'decision':rel(DEST/'decision.json'),'original_copy_and_cards':rel(history),
    'copy_changes':changes,'art_owner_status':'REJECTED','journal_owner_status':'NOT_REVIEWED','raw_insets':insets,
    'current_public_artifacts':[{'path':rel(p),'sha256':sha(p)} for p in public],
    'new_image_model_calls':0,'raw_pixels_repainted':False,'published_platforms':[]})
with (LAB/'evolution.jsonl').open('a',encoding='utf-8',newline='\n') as stream:stream.write(json.dumps({'event_id':'U-EV-003','type':'OWNER_REJECTED_BOTH_R003_FACE_DISTORTION',
    'date':'2026-12-17','source':rel(DEST/'decision.json'),'owner_accepted':0,'owner_rejected':2,'new_image_calls':0},ensure_ascii=False)+'\n')
put(DEST/'integrity.json',{'all_prior_experiment_and_hold_hashes_unchanged':all(sha(ROOT/x['path'])==x['sha256'] for x in json.loads((DEST/'before.json').read_bytes())['protected_files']),
    'raw_images_unchanged':all(sha(EXP/'jobs'/tag/'raw.png')==digest for tag,digest in EXPECTED.items()),'journal_raw_insets':insets,
    'article_and_six_cards_preserved_before_revision':True,'new_image_model_calls':0})
print(json.dumps({'owner_rejections':2,'owner_acceptances':0,'reason':'臉部歪斜','raw_images_changed':0,'new_image_calls':0},ensure_ascii=False))
