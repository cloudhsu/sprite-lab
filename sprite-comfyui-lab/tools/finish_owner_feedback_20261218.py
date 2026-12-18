"""Resume the recorded feedback after a pre-write overlapping-text guard stopped."""
from record_owner_feedback_20261218 import *

def main():
    if (DEST/'integrity.json').exists():raise ValueError('Already finished')
    meta=json.loads((POST/'post.json').read_bytes());article=LAB/meta['folder'];history=POST/'history/OWNER-20261218-A01'
    before=json.loads((DEST/'before.json').read_bytes())['protected']
    public=[article/name for name in json.loads((POST/'astra-review-A02.json').read_bytes())['public_files']]
    if any(p.read_bytes()!=(history/p.name).read_bytes() for p in public):raise ValueError('Preserve author changes since checkpoint')
    if any(sha(ROOT/r['path'])!=r['sha256'] for r in before):raise ValueError('Frozen source changed')
    put(DEST/'recording-error-A01.json',{'scope':'Journal update only; owner decision and history were already saved',
        'error':'Unexpected source copy 修臉品質仍待作者驗收。: short phrase also occurred inside IG sentence',
        'effect':'Guard fired before writing the TXT/cards; protected sources unchanged',
        'fix':'Replace the longer IG phrase first, then the single remaining Threads phrase; resume from exact saved history',
        'original_script':'recorder-before-fix.py.snapshot','new_image_calls':0})
    copy=(article/'發文內容.txt').read_text('utf-8')
    changes={
        '兩張新圖的臉部品質仍待作者驗收。':'使用者已確認兩張修臉合成都可接受：A輪廓較深，觀感偏西方；B較柔和、沒有那麼深，觀感偏東方。這是使用者對這對圖的風格描述，沒有選定勝組。',
        '兩張修臉品質仍待作者驗收。':'兩張修臉合成均獲使用者接受；原人物其他部分另計。',
        '修臉品質仍待作者驗收。':'使用者已確認A、B修臉合成都可接受。'}
    for old,new in changes.items():
        if copy.count(old)!=1:raise ValueError('Unexpected exact source '+old)
        copy=copy.replace(old,new)
    (article/'發文內容.txt').write_text(copy,encoding='utf-8',newline='\n')
    for number,path in enumerate(sorted(article.glob('*.png')),1):
        image=Image.open(path).convert('RGBA');draw=ImageDraw.Draw(image)
        draw.rectangle((58,1235,1022,1335),fill='#f4f5ef');text(draw,'兩張修臉合成已接受｜文稿尚未驗收',(58,1245),25)
        if number==5:
            draw.rectangle((58,175,1022,310),fill='#f4f5ef');text(draw,'A、B修臉合成均已接受',(58,190),46)
            draw.rectangle((58,985,1022,1180),fill='#f4f5ef');text(draw,'A輪廓較深；B較柔和，兩者都可接受。\n這是本對圖的觀感，沒有選定勝組。',(58,1010),30)
        elif number==6:
            draw.rectangle((58,750,1022,1180),fill='#f4f5ef');text(draw,'使用者接受：A／B兩張修臉合成。\nA輪廓較深；B較柔和，未選定勝組。\n每組一張，仍不推論穩定成功率。\n原手與道具問題不在本輪修正範圍。',(58,770),32)
        image.save(path)
    card=Image.open(next(article.glob('05_*.png'))).convert('RGBA');insets=[]
    for g,x in [('A',124),('B',574)]:
        source=Image.open(EXP/'diagnostics'/('final-head-'+g+'.png')).convert('RGBA').resize((384,384),Image.Resampling.NEAREST)
        same=card.crop((x,525,x+384,909)).tobytes()==source.tobytes()
        if not same:raise ValueError('Feedback overlay changed character pixels')
        insets.append({'group':g,'pixels_unchanged':same,'magnification':'nearest3x'})
    meta['art_owner_review']={'status':'ACCEPTED_SCOPED','label':'兩張最終修臉合成已接受','reviewed':2,'accepted':2,'rejected':0,
        'scope':'Final facial repairs only; article remains NOT_REVIEWED','source':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')}
    meta['sources'].append({'path':rel(DEST/'decision.json'),'sha256':sha(DEST/'decision.json')})
    (POST/'post.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    put(POST/'owner-feedback-amendment-20261218-A01.json',{'source':rel(DEST/'decision.json'),'history':rel(history),'copy_changes':changes,
        'new_image_calls':0,'article_owner_review':'NOT_REVIEWED','art_owner_review':'ACCEPTED_SCOPED','published_platforms':[],
        'unchanged_card5_art':insets,'current_public_files':[{'path':rel(p),'sha256':sha(p)} for p in public]})
    with (LAB/'evolution.jsonl').open('a',encoding='utf-8',newline='\n') as f:f.write(json.dumps({'event_id':'U-OWNER-20261218-01','date':'2026-12-18',
        'type':'OWNER_ACCEPTED_BOTH_R004_FINAL_FACIAL_REPAIRS','source':rel(DEST/'decision.json'),'owner_accepted':2,'owner_rejected':0,'winner_selected':False,'new_image_calls':0},ensure_ascii=False)+'\n')
    unchanged=all(sha(ROOT/r['path'])==r['sha256'] for r in before)
    put(DEST/'integrity.json',{'all_prior_experiment_sources_U001_hold_and_publication_ledger_unchanged':unchanged,'protected_files':len(before),'card5_art':insets,
        'new_image_calls':0,'new_graphs':0,'article_owner_review':'NOT_REVIEWED'})
    if not unchanged:raise ValueError('Protected source changed')
    print(json.dumps({'reviewed':2,'accepted':2,'scope':'final facial composites','protected_files_unchanged':len(before),'new_image_calls':0}))
if __name__=='__main__':main()
