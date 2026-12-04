"""Adopt bounded reviewer wording; protect all current author/image bytes first."""
from pathlib import Path
import hashlib,json,shutil
BASE=Path(__file__).resolve().parent;APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
s=json.loads((BASE/'story.json').read_text(encoding='utf-8'))
r=json.loads((BASE/'build-receipt.json').read_text(encoding='utf-8'))
folder=APP/'devlogs'/s['folder'];article=folder/'發文內容.txt'
if sha(article)!=r['article_sha256']:raise ValueError('Author TXT changed; do not overwrite')
for row in r['cards']:
    if sha(APP/row['path'])!=row['sha256']:raise ValueError('Card changed; do not overwrite')
hist=BASE/'history/DRAFT-A01';hist.mkdir(parents=True,exist_ok=False)
metadata=APP/'evidence/publications/POSE-SERIES/posts/P010/post.json'
for p in [BASE/'story.json',BASE/'build-receipt.json',metadata,*folder.iterdir()]:
    target=hist/('post.json'if p==metadata else p.name);shutil.copyfile(p,target)
s['facebook']=s['facebook'].replace('方向各自播放時，有些地方其實有改善。','東南與西南的六相位都可讀。')
s['facebook']=s['facebook'].replace('沒有再沿用舊東南臉。','先前攻擊圖集曾出現西南臉朝東南；這次跨動作重查，未見相同錯向。')
s['threads'][1]=s['threads'][1].replace('各方向內部仍有進展：','東南與西南的六相位都可讀：')
s['cards'][3]['title']='西南的臉，這次也要重查'
s['cards'][3]['text'][-1]['text']='這是新施法圖的方向重查，非前後修復比較；掌指、握力與承重未驗。'
s['counts']['facebook_characters']=len(s['facebook']);s['counts']['threads_characters']=[len(t)for t in s['threads']]
s['sources'].append({'path':Path(__file__).relative_to(APP).as_posix(),'sha256':sha(Path(__file__))})
for p in folder.iterdir():
    if p.resolve().parent!=folder.resolve():raise ValueError('Unexpected target')
    p.unlink()  # Exact seven owned files, checked against original build receipt, backed up above.
(BASE/'build-receipt.json').unlink()
(BASE/'story.json').write_text(json.dumps(s,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
m=json.loads(metadata.read_text(encoding='utf-8'));m['sources']=s['sources'];metadata.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(BASE/'revision-A02.json').open('x',encoding='utf-8').write(json.dumps({'status':'ASTRA_WORDING_ADOPTED','original_story_sha256':sha(hist/'story.json'),
 'author_bytes_checked':True,'backup':'history/DRAFT-A01','reason':'Limit readability toSE/SW and clarify oldface issue belonged toattack, not a repairedcast baseline.','new_model_calls':0},ensure_ascii=False,indent=2)+'\n')
