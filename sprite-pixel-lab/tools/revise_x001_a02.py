"""Archive generated A01 files, then create a narrower-claim A02. No owner edits exist."""
from pathlib import Path
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[2]
META=ROOT/'sprite-pixel-lab/research/publications/PIXEL-SERIES/posts/X001'
sys.path.insert(0,str(ROOT/'tools'))
from build_followup_devlogs_20261215 import build


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    old=META/'DRAFT-A01';story=json.loads((old/'story.json').read_bytes());receipt=json.loads((old/'build-receipt.json').read_bytes())
    archive=old/'public';archive.mkdir(exist_ok=False);mapping=[]
    # Verify all generated A01 artifacts against their first receipt before moving.
    for row in receipt['artifacts']:
        p=ROOT/row['path']
        if sha(p)!=row['sha256']:raise ValueError('Unadopted author edit; stop revision')
    for row in receipt['artifacts']:
        p=ROOT/row['path'];dest=archive/p.name;p.replace(dest)
        mapping.append({'original_path':row['path'],'archive_path':dest.relative_to(ROOT).as_posix(),'sha256':sha(dest)})
    (old/'archive-map.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    story['facebook']=story['facebook'].replace(
        '結果先暴露的是色盤。兩組都保留了大致的舉劍、前踏和揮砍，但深色衣服變成接近的深藍色塊，原本的層次少了很多。換一種縮圖濾鏡，也不會自動補回色盤沒有的顏色。這輪還沒有足夠依據說哪種濾鏡全面較好。',
        '同一套預設色盤下，換過兩種濾鏡，兩組都保留了大致的舉劍、前踏和揮砍，外套和褲管卻仍擠成接近的深藍塊，原本的層次少了很多。這輪沒有單獨改色盤，所以還不能拆出它造成多少影響，也沒有足夠依據說哪種濾鏡全面較好。')
    story['threads'][0]=story['threads'][0].replace(
        '動作還認得出來，深色衣服卻擠成接近的深藍塊。問題不只在縮圖，還有色盤。',
        '同一套預設色盤下，動作還認得出來，換過兩種濾鏡，外套和褲管卻仍擠成接近的深藍塊。色盤造成多少影響，留到下一輪只換色盤再看。')
    story['cards'][1]['body']='第一列Source是原插畫縮覽；下兩列A/B使用同一色盤。這次兩組衣物層次都減少，色盤造成多少，下一輪再單獨對照。'
    story['cards'][3]['body']='先固定418²→128²，再套同色盤與alpha門檻；兩底比較後做Pyxel播放。一次745ms，到F08停。不逐格置中。'
    new=META/'DRAFT-A02';new.mkdir(exist_ok=False)
    path=new/'story.json';path.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');build(path)
    meta_path=META/'post.json';meta=json.loads(meta_path.read_bytes());meta['source_record']=path.relative_to(ROOT).as_posix()
    meta['revision_note']='Astra A01: separate shared-palette observation from causal attribution; first draft retained byte-for-byte.'
    meta_path.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (new/'REVISION.md').write_text('# X001 A02\n\nAstra指出同色盤對照不能分離色盤因果。收窄FB與Threads歸因，卡2同步；卡4縮短避免標點獨行。原A01一稿六圖依archive-map逐位元保存，沒有作者手改稿被覆寫。新稿仍未發布、作者尚未驗收。\n',encoding='utf-8')


if __name__=='__main__':main()
