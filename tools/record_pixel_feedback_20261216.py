"""Append the owner's exact R009 BOX feedback without changing frozen artwork."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';RESEARCH=APP/'research'
DEST=RESEARCH/'reviews/OWNER-20261216-01'
REPORT='''Sprite Pixel Lab 實驗回饋
實驗：R009｜R009｜同樣的B請求再產兩次
比較：重產1｜BOX成品
階段：final
選擇倍率：2×（像素稿）
畫面：light／名義錨點隱藏
- B：BOX轉換：../research/experiments/R006/BOX/final.png
  實際顯示：2×
  SHA256：ae82d49120e941cf851ded76da8309be97532fddca23fda079a4cfeeb9764a1c
- 重產1：BOX成品：../research/experiments/R009/processed/PIXEL-R009-B-REPEAT-01/final.png
  實際顯示：2×
  SHA256：461b4beb46c54b03d05170adafa24ee015630573a3213bcb94de736ce2c7729c

我的實際判斷：
左圖可接受,右圖頭髮,鞋子,手不行
'''

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def put(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8')as stream:stream.write(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def main():
    if DEST.exists():raise ValueError('Owner event already exists; never replace it')
    baseline=RESEARCH/'experiments/R006/BOX/final.png'
    rejected=RESEARCH/'experiments/R009/processed/PIXEL-R009-B-REPEAT-01/final.png'
    for path,expected in [(baseline,'ae82d49120e941cf851ded76da8309be97532fddca23fda079a4cfeeb9764a1c'),(rejected,'461b4beb46c54b03d05170adafa24ee015630573a3213bcb94de736ce2c7729c')]:
        if sha(path)!=expected:raise ValueError('User report does not match actual image')
    protected=sorted(p for p in (RESEARCH/'experiments/R009').rglob('*')if p.is_file())
    protected+=sorted(p for p in (APP/'devlogs').glob('*/*')if p.suffix in ['.txt','.png'])
    protected+=[ROOT/'sprite-layer-lab/runtime/generation-hold.json']
    put(DEST/'before.json',{'protected_files':[{'path':rel(p),'sha256':sha(p)}for p in protected],
        'catalog_before_sha256':sha(APP/'viewer/experiment-catalog.json')})
    report=DEST/'user-feedback.txt';report.write_text(REPORT,encoding='utf-8',newline='\n')
    asset=lambda p:{'path':rel(p),'sha256':sha(p)}
    unreviewed=[RESEARCH/'experiments/R009/attempts'/f'PIXEL-R009-B-REPEAT-0{i}'/'raw.png'for i in [1,2]]+[RESEARCH/'experiments/R009/processed/PIXEL-R009-B-REPEAT-02/final.png']
    decision={'id':'PIXEL-OWNER-20261216-01','date':'2026-12-16','source':'User pasted viewer report in conversation',
        'source_report':asset(report),'original_user_wording':['左圖可接受,右圖頭髮,鞋子,手不行'],
        'experiment_id':'R009','variant_id':'1-BOX','stage':'final','display':{'zoom':2,'background':'light','nominal_anchor_visible':False},
        'accepted':[{'id':'B_BOX','label':'已接受B／BOX基準再次確認','reaffirmation':True,**asset(baseline)}],
        'rejected':[{'id':'R009_REPEAT_01_BOX','label':'R009重產1／BOX成品','reason_components':['頭髮','鞋子','手'],**asset(rejected)}],
        'not_reviewed':[{'status':'NOT_REVIEWED','label':'作者尚未驗收',**asset(p)}for p in unreviewed],
        'scope':'Only this final BOX candidate is rejected. No inference about either raw image, repeat 2 BOX, all B requests, anatomical handedness, or cause in generation versus conversion.',
        'next_step':'Keep front-only comparison; inspect the original and BOX stages before proposing a single-factor trial. No image repair or generation performed by this recording.',
        'new_image_calls':0,'historical_records_rewritten':False}
    put(DEST/'decision.json',decision)
    original=RESEARCH/'reviews/OWNER-20261215-02/decision.json'
    put(RESEARCH/'reviews/index.json',{'schema':'pixel-owner-review-index-1','policy':'Ordered append-only decision events; assets validated by SHA256; latest explicit judgment wins',
        'decisions':[asset(original),asset(DEST/'decision.json')]})
    put(DEST/'statistics.json',{'scope':'R009 four new visual assets; raw and derived outputs counted separately',
        'R009_assets_total':4,'reviewed_new_assets':1,'reviewed_derived_BOX':1,'reviewed_raw':0,
        'new_accepted_assets':0,'new_rejected_assets':1,'not_reviewed_assets':3,
        'baseline_acceptance_reaffirmations':1,'new_independent_model_success_judgments':0,
        'limit':'One BOX rejection is not a model-call failure rate. No new generation or program check claims.'})
    put(RESEARCH/'experiments/R009/amendments/OWNER-REVIEW-20261216-A01.json',{'id':'PIXEL-R009-OWNER-REVIEW-20261216-A01',
        'decision_source':rel(DEST/'decision.json'),'decision_sha256':sha(DEST/'decision.json'),
        'original_user_wording':decision['original_user_wording'],'rejected_BOX':asset(rejected),
        'reasons':['頭髮','鞋子','手'],'R009_owner_reviewed_new_assets':1,'R009_new_rejections':1,
        'R009_new_acceptances':0,'remaining_new_assets_NOT_REVIEWED':3,
        'unchanged':'Frozen original statistics, AI review, raw/BOX images, prior amendments and X007 author copy remain historical snapshots.'})
    print(json.dumps({'owner_event':decision['id'],'new_rejections':1,'remaining_NOT_REVIEWED':3,'new_image_calls':0}))

if __name__=='__main__':main()
