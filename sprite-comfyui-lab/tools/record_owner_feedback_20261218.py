"""Append scoped R004 acceptance; retain frozen research and prior author draft."""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont
from build_face_trial_devlog import text,FONT

LAB=Path(__file__).resolve().parents[1];ROOT=LAB.parent
EXP=LAB/'research/experiments/R004';DEST=LAB/'research/reviews/OWNER-20261218-01'
POST=LAB/'research/publications/COMFYUI-SERIES/posts/U002'
QUOTE='A/B都可以, A比較像一般西方人輪廓, B好像比較東方人輪廓,沒那麼深,不過都可以'
EXPECTED={'A':'22a51822dd9996c7375a75d7ed1af03e3f0894f88fbf6abe8954857140e503cf',
          'B':'15f127cdbb6e12e5e9bb8feca3e200695cc1e20b434a7be786c87b88e5f55150'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(ROOT).as_posix()
def put(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    if DEST.exists():raise ValueError('Append-only owner event exists')
    review=json.loads((POST/'astra-review-A02.json').read_bytes());meta=json.loads((POST/'post.json').read_bytes());article=LAB/meta['folder']
    public=[article/name for name in review['public_files']]
    if any(sha(p)!=review['public_files'][p.name] for p in public):raise ValueError('Preserve author edits: U002 changed after last review')
    finals={g:EXP/'comfy-v3'/('COMPOSITE-'+g)/'result.png' for g in 'AB'}
    if any(sha(p)!=EXPECTED[g] for g,p in finals.items()):raise ValueError('Reviewed composite changed')
    protected=sorted(p for exp in [EXP,LAB/'research/experiments/R003'] for p in exp.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    protected += [ROOT/'sprite-layer-lab/runtime/generation-hold.json',LAB/'research/publications/COMFYUI-SERIES/publication-status.json']
    protected += sorted(p for p in (LAB/'devlogs').glob('U001_*/*') if p.is_file())
    before=[{'path':rel(p),'sha256':sha(p)} for p in protected]
    put(DEST/'before.json',{'protected':before,'journal_before':[{'path':rel(p),'sha256':sha(p)} for p in public],
        'review_index_sha256':sha(LAB/'research/reviews/index.json')})
    with (DEST/'user-feedback.txt').open('x',encoding='utf-8',newline='\n') as f:f.write(QUOTE+'\n')
    accepted=[{'group':g,'job_id':'COMFY-R004-FACE-'+g+'03','stage':'final','path':rel(p),'sha256':EXPECTED[g],
        'status':'ACCEPTED','label':'使用者接受：最終修臉合成','scope':'Facial repair in this exact final composite; no separate native-raw or whole-character anatomy acceptance.'} for g,p in finals.items()]
    decision={'id':'COMFY-OWNER-20261218-01','date':'2026-12-18','experiment_id':'R004','source':'User feedback in this conversation',
        'original_user_wording':QUOTE,'accepted':accepted,'rejected':[],'reviewed_assets':2,'not_reviewed_assets_in_this_pair':0,
        'style_observation':{'source':'User subjective visual comparison of this pair',
            'A':'輪廓較深，使用者觀感比較像一般西方人輪廓','B':'輪廓較柔、沒有那麼深，使用者觀感比較像東方人輪廓',
            'interpretation':'Perceived stylistic contours, not an ethnicity determination, objective regional anatomy label, or newly imposed generation constraint.'},
        'workflow_preference':'Both accepted; no winning arm selected',
        'scope':'Both final facial repair composites from the R004 comparison, n=1 per arm. Does not reverse the R003 raw rejections or accept hands, props, animation, pixel craft, the article, or publication.',
        'new_image_calls':0,'article_owner_review':'NOT_REVIEWED','published_platforms':[]}
    put(DEST/'decision.json',decision)
    index_path=LAB/'research/reviews/index.json';index=json.loads(index_path.read_bytes())
    index['decisions'].append({'path':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')})
    index_path.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    put(DEST/'statistics.json',{'owner_reviewed_final_facial_composites':2,'owner_accepted_final_facial_composites':2,
        'owner_rejected_final_facial_composites':0,'owner_not_reviewed_in_this_pair':0,'acceptance_fraction':{'numerator':2,'denominator':2},
        'denominator_scope':'Two exact final facial composites, not three image-tool invocations or a general workflow success rate.',
        'image_tool_invocations_unchanged':3,'returned_images_unchanged':2,'comfy_graphs_unchanged':10,'new_image_calls':0,
        'source_R003_owner_acceptance':'0/2 remains unchanged','article_owner_review':'NOT_REVIEWED','published_platforms':[]})
    put(EXP/'amendments/OWNER-20261218-A01.json',{'decision':rel(DEST/'decision.json'),'decision_sha256':sha(DEST/'decision.json'),
        'owner_reviewed':2,'owner_accepted':2,'owner_rejected':0,'scope':'Exact final facial repairs only; frozen summary and AI reviews retain their historical pending status.',
        'style_preference':'Both acceptable; no arm winner selected','new_image_calls':0})
    (DEST/'RESULTS.md').write_text('''# R004 使用者驗收

2026-12-18。使用者原文：「A/B都可以, A比較像一般西方人輪廓, B好像比較東方人輪廓,沒那麼深,不過都可以」。

本次對應兩張最終修臉合成，各依group、完整路徑與SHA256綁定：已檢視2/2、接受2/2、不採用0/2，沒有選定勝組。A輪廓較深、B較柔的東西方說法保留為使用者對這對圖的主觀風格觀感，不作族裔判定或新生成硬條件。

這是兩張最終修臉效果的接受；原R003兩張raw仍退回，手與道具、完整人物、像素工藝及連續動作沒有因這句回饋而通過。每組只有一張，不能推論長期成功率或分離上下文／取樣密度的因果效果。

原生回圖、映射、mask、合成、失敗、原統計及AI覆核保持位元；本次零產圖／零graph，generation-hold保持原值。檢視器由此事件投影新接受狀態。

U002文稿及六卡另保留修訂前版本，再同步圖片接受狀態與使用者觀感。文章本身作者尚未驗收，Facebook／Instagram／Threads均未發布。
''',encoding='utf-8',newline='\n')
    history=POST/'history/OWNER-20261218-A01';history.mkdir(parents=True,exist_ok=False)
    for p in public:shutil.copyfile(p,history/p.name)
    shutil.copyfile(POST/'post.json',history/'post.json')
    copy=(article/'發文內容.txt').read_text('utf-8')
    changes={
        '兩張新圖的臉部品質仍待作者驗收。':'使用者已確認兩張修臉合成都可接受：A輪廓較深，觀感偏西方；B較柔和、沒有那麼深，觀感偏東方。這是使用者對這對圖的風格描述，沒有選定勝組。',
        '兩張修臉品質仍待作者驗收。':'兩張修臉合成均獲使用者接受；原人物其他部分另計。',
        '修臉品質仍待作者驗收。':'使用者已確認A、B修臉合成都可接受。'}
    for old,new in changes.items():
        if copy.count(old)!=1:raise ValueError('Unexpected source copy '+old)
        copy=copy.replace(old,new)
    (article/'發文內容.txt').write_text(copy,encoding='utf-8',newline='\n')
    for number,path in enumerate(sorted(article.glob('*.png')),1):
        image=Image.open(path).convert('RGBA');draw=ImageDraw.Draw(image)
        draw.rectangle((58,1235,1022,1335),fill='#f4f5ef')
        text(draw,'兩張修臉合成已接受｜文稿尚未驗收',(58,1245),25)
        if number==5:
            draw.rectangle((58,175,1022,310),fill='#f4f5ef');text(draw,'A、B修臉合成均已接受',(58,190),46)
            draw.rectangle((58,985,1022,1180),fill='#f4f5ef')
            text(draw,'A輪廓較深；B較柔和，兩者都可接受。\n這是本對圖的觀感，沒有選定勝組。',(58,1010),30)
        elif number==6:
            draw.rectangle((58,750,1022,1180),fill='#f4f5ef')
            text(draw,'使用者接受：A／B兩張修臉合成。\nA輪廓較深；B較柔和，未選定勝組。\n每組一張，仍不推論穩定成功率。\n原手與道具問題不在本輪修正範圍。',(58,770),32)
        image.save(path)
    card=Image.open(next(article.glob('05_*.png'))).convert('RGBA')
    insets=[]
    for g,x in [('A',124),('B',574)]:
        source=Image.open(EXP/'diagnostics'/('final-head-'+g+'.png')).convert('RGBA').resize((384,384),Image.Resampling.NEAREST)
        same=card.crop((x,525,x+384,909)).tobytes()==source.tobytes()
        if not same:raise ValueError('Author feedback overlay changed art pixels')
        insets.append({'group':g,'pixels_unchanged':same,'magnification':'nearest3x'})
    meta['art_owner_review']={'status':'ACCEPTED_SCOPED','label':'兩張最終修臉合成已接受','reviewed':2,'accepted':2,'rejected':0,
        'scope':'Final facial repairs only; article remains NOT_REVIEWED','source':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')}
    meta['sources'].append({'path':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')})
    (POST/'post.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    put(POST/'owner-feedback-amendment-20261218-A01.json',{'source':rel(DEST/'decision.json'),'history':rel(history),'copy_changes':changes,
        'new_image_calls':0,'article_owner_review':'NOT_REVIEWED','art_owner_review':'ACCEPTED_SCOPED','published_platforms':[],
        'unchanged_card5_art':insets,'current_public_files':[{'path':rel(p),'sha256':sha(p)} for p in public]})
    with (LAB/'evolution.jsonl').open('a',encoding='utf-8',newline='\n') as f:
        f.write(json.dumps({'event_id':'U-OWNER-20261218-01','date':'2026-12-18','type':'OWNER_ACCEPTED_BOTH_R004_FINAL_FACIAL_REPAIRS',
            'source':rel(DEST/'decision.json'),'owner_accepted':2,'owner_rejected':0,'winner_selected':False,'new_image_calls':0},ensure_ascii=False)+'\n')
    unchanged=all(sha(ROOT/r['path'])==r['sha256'] for r in before)
    put(DEST/'integrity.json',{'all_prior_experiment_sources_U001_hold_and_publication_ledger_unchanged':unchanged,
        'protected_files':len(before),'card5_art':insets,'new_image_calls':0,'new_graphs':0,'article_owner_review':'NOT_REVIEWED'})
    if not unchanged:raise ValueError('Protected source changed')
    print(json.dumps({'reviewed':2,'accepted':2,'rejected':0,'scope':'final facial composites','protected_files_unchanged':len(before),'new_image_calls':0}))
if __name__=='__main__':main()
