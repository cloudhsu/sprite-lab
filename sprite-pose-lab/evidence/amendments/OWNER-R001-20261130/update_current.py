"""Retain the previous P001 draft and apply the owner's exact artifact binding."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
PUB=APP/'evidence/publications/POSE-R001-P001'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
story=json.loads((PUB/'story.json').read_text(encoding='utf-8'))
post=APP/'devlogs'/story['folder']
receipt=json.loads((PUB/'build-receipt.json').read_text(encoding='utf-8'))
assert sha(post/'發文內容.txt')==receipt['article_sha256'],'Author TXT changed; do not overwrite'
for row in receipt['cards']:assert sha(APP/row['path'])==row['sha256']
history=PUB/'history/OWNER-BINDING-A01'
assert not history.exists(),'Amendment already applied; do not overwrite'
history.mkdir(parents=True)
preserved=[]
for p in [*sorted(post.iterdir()),PUB/'story.json',PUB/'build.py',PUB/'build-receipt.json']:
    dest=history/('post' if p.parent==post else 'producer')/p.name
    dest.parent.mkdir(exist_ok=True)
    shutil.copyfile(p,dest);assert sha(p)==sha(dest)
    preserved.append({'path':p.relative_to(APP).as_posix(),'before_sha256':sha(p),'snapshot':dest.relative_to(APP).as_posix()})
(history/'inventory.json').write_text(json.dumps(preserved,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
story['facebook']='''【2D 精靈圖研究｜骨架引導整圖實驗】

骨架給了姿勢，空手卻自己垂下來

分圖層研究先休息，這次換個做法：不分開產手臂和身體，直接讓模型照著骨架，畫出一整個人物。

先選一格主斬弓步，把角色外觀、相機和位置固定。A組給骨架，B組給同一骨架，再加上原姿勢的三維體積圖。兩組文字相同，各產一張；Codex整理來源與程式，Astra預審和看結果，Luna沿原會話產圖。

還沒開始生成，Astra先抓到一個量測問題。來源裡有個叫Rwrist的點，看名字像手腕，實際上卻是劍柄上的握點代理。如果拿回圖的護腕口去比，就會把兩種不同位置當成同一點。因此先分清楚再產圖，看不見的握點和踝骨不靠骨架填答案。

兩次都收到1254×1254的透明完整人物。兩張都把原本屈肘前伸的空手臂往下放。按最初要求貼合骨架的契約，AI當時判兩張先不採用，下一輪原本想增加空手臂局部參考。

但我看完後，覺得兩張的人物美術和自然姿勢都可以，手指、手掌也是正確的。空手下垂雖然不同於骨架，並沒有讓這個姿勢不能用。這個回饋改變了下一步：先保留可用人物去看連續動作，不為了追原骨架重畫已接受的手。

兩張之中我偏好B。B的持劍臂彎曲有對應到骨架，A看起來則是伸直的。先前量測也發現這一對的B刀尖較接近目標，但每組只有一張，只能說明這次比較，不能推成加體積一定較準或一般成功率。

程式與人工的紀錄仍分開保留：兩張都有殘邊旗標，Astra看過明、暗和飽和底色，未辨出連續灰白暈，細色點仍待查。原先AI對手掌的未知紀錄不刪除，但現在也明確記下我已確認兩張掌指正確；其他未觀測的位置仍不硬算。

接下來用B的原圖作SE方向第5格，前接抬手、舉劍、前踏，後接隨揮、回收和站姿。先完成SE的八次曝光，再逐向擴到atk01八方向。保留原畫布、地面基準和非等速逐格時間，連播才看得出腳滑、手臂跳動或縮放漂移。這是後續驗證範圍，還不是完成成果。

這輪最大的改變，是把「有沒有照骨架」和「這個人物姿勢能不能用」分開記。單格美術接受也不代表整段動畫接受；接下來要讓前後動作真正接得起來。

#獨立遊戲 #遊戲開發 #開發日誌 #精靈圖 #Claude #Codex #AI協作 #AIAgent'''
story['threads']=[
'''1/3 【2D 精靈圖研究｜骨架引導整圖實驗】

骨架給了姿勢，空手卻自己垂下來

分圖層先休息，改試骨架引導完整人物。A給骨架，B再加同姿勢體積，文字、外觀參考相同。Codex整理，Astra審查，Luna各產一張。兩張都把空手往下放，按原骨架契約，AI當時先不採用。''',
'''2/3 我看完後，覺得兩張人物美術、自然姿勢和掌指都可以。空手下垂不同於骨架，但仍可用。我偏好B，因為持劍臂彎曲較對應骨架，A看起來伸直。

所以不為追原骨架重畫B；改用B原圖接前後動作。原量測和AI紀錄保留，作者的接受另列，不把兩種判斷混成同一個結論。''',
'''3/3 每組只有一張，不能推一般成功率。兩張都有殘邊旗標，細色點仍待查；看不見的握點、踝骨也不拿骨架補答案。

下一步先SE八曝光，再逐向驗證atk01八方向。固定畫布、地面、逐格時間，連播檢查手臂、踩步與回收。兩張單格已接受，完整動作尚未驗收。 #精靈圖''']
story['footer']='AI 生成研究圖｜兩張單格已接受｜動畫尚未驗收'
story['cards'][0]['text'][2]['text']='兩張單格美術、自然姿勢與掌指已接受。\n作者偏好B：持劍臂彎曲較對應骨架。'
story['cards'][2]['text'][1]['text']='導引要空手屈肘前伸，兩張卻都下垂。\n作者確認這個自然姿勢和掌指仍可用。\n骨架貼合度與成圖可用性分開記。'
story['cards'][5]['title']='下一步改成讓前後動作接起來'
story['cards'][5]['text'][0]['text']='作者偏好B持劍臂的彎曲；A看起來較直。\n每組僅一張，不推一般成功率。'
story['cards'][5]['text'][1]['text']='沿用B原圖作SE/F05，先接完整八曝光，\n再逐向驗證atk01八方向與非等速播放。'
story['cards'][5]['text'][2]['text']='單格已接受；新格和完整動畫尚未驗收。'
binding=BASE/'binding.json'
story['sources'].append({'path':binding.relative_to(APP).as_posix(),'sha256':sha(binding)})
(PUB/'story.json').write_text(json.dumps(story,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
builder=(PUB/'build.py').read_text(encoding='utf-8')
builder=builder.replace("    registry=json.loads", "    binding=json.loads((APP/'evidence/amendments/OWNER-R001-20261130/binding.json').read_text(encoding='utf-8'))\n    assert len(binding['accepted_artifacts'])==2 and binding['preferred_artifact']=='B'\n    registry=json.loads")
builder=builder.replace("'AI 生成研究圖｜單格探索｜作者尚未驗收'", "story.get('footer','AI 生成研究圖｜單格探索｜作者尚未驗收')")
(PUB/'build.py').write_text(builder,encoding='utf-8')
# Every replacement has a verified exact snapshot above; only these seven generated deliverables and receipt are removed.
for p in [*post.iterdir(),PUB/'build-receipt.json']:
    assert p.is_file() and (p.parent==post or p==PUB/'build-receipt.json')
    p.unlink()
subprocess.run([sys.executable,'-X','utf8',str(PUB/'build.py')],cwd=ROOT,check=True)
print(json.dumps({'preserved':len(preserved),'author_edits_overwritten':False,'new_image_calls':0}))
