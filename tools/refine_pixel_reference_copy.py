"""X009 A03: label output dimensions and scope model UNKNOWN to tool receipts."""
from pathlib import Path
import json
import build_followup_devlogs_20261215 as b
ROOT=Path(__file__).resolve().parents[1];APP=ROOT/'sprite-pixel-lab';POST=APP/'research/publications/PIXEL-SERIES/posts/X009';OLD=POST/'REFERENCE-A02';NEW=POST/'REFERENCE-A03'
story=json.loads((OLD/'story.json').read_bytes());receipt=json.loads((OLD/'build-receipt.json').read_bytes())
for row in receipt['artifacts']:
    if b.sha(ROOT/row['path'])!=row['sha256']:raise ValueError('Preserve author changes')
NEW.mkdir();(NEW/'before').mkdir()
for row in receipt['artifacts']:
    p=ROOT/row['path'];(NEW/'before'/(p.name+'.snapshot')).write_bytes(p.read_bytes())
old='底層影像模型沒有公開，所以仍記UNKNOWN，不從角色名稱推測模型版本。';new='這次工具回傳未提供底層影像模型名稱或 seed，兩者都記為 UNKNOWN。'
if old not in story['facebook']:raise ValueError('Draft wording changed')
story['facebook']=story['facebook'].replace(old,new)
story['threads'][1]=story['threads'][1].replace('模型沒公開的名稱與seed保留UNKNOWN。',new)
story['cards'][4]['body']='原角色組回圖1199×1312，B組回圖1122×1402。四張均按原比例縮覽；整圖不同，局部是否沿用仍未知。新成品均待作者驗收。'
path=NEW/'story.json';path.write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
public=APP/'devlogs'/story['folder']
for name in ['發文內容.txt','05_結果與限制.png']:
    target=(public/name).resolve()
    if not target.is_relative_to(APP/'devlogs'):raise ValueError('Unexpected target')
    expected=next(r['sha256']for r in receipt['artifacts']if ROOT/r['path']==target)
    if b.sha(target)!=expected:raise ValueError('Author edited draft')
    target.unlink()
b.build(path)
meta=POST/'post.json';(NEW/'before/post.json.snapshot').write_bytes(meta.read_bytes());data=json.loads(meta.read_bytes());data['source_record']=path.relative_to(ROOT).as_posix();meta.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(NEW/'copy-amendment.json').write_text(json.dumps({'reason':'Astra: distinguish output dimensions from two equal-size input references, scope model/seed UNKNOWN to actual tool receipts.','old':'REFERENCE-A02','current':'REFERENCE-A03','changed_public_files':['發文內容.txt','05_結果與限制.png'],'raw_or_BOX_changes':0},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
