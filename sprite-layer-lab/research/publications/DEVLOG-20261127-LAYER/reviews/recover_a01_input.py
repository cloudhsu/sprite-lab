"""Recover the exact reviewed JSON input; accept only its previously recorded hash."""
from pathlib import Path
import hashlib
import json

BASE = Path(__file__).resolve().parents[1]
APP = BASE.parents[2]
ROOT = APP.parent
data = json.loads((BASE / 'stories.json').read_text(encoding='utf-8'))
old = {s['number']: s for s in json.loads((APP / 'evidence/publications/DEVLOG-20261126/stories.json').read_text(encoding='utf-8'))['stories']}
stories = {s['number']: s for s in data['stories']}

s = stories[24]
s['facebook'] = s['facebook'].replace('還有一個比較細的例子：左上方向的隨揮，沿用前一格已經踩穩的身體、空手和雙靴，再換上下一格的完整右臂與劍。這樣保住了前腳落點，以及先前處理過的部位，不必每次都重畫整個人。', '還有一個比較細的例子：左上方向的隨揮，沿用前一格已經踩穩的身體，再換上新的持劍手。這樣保住了前腳落點，以及先前處理過的空手和鞋子，不必每次都重畫整個人。')
s['threads'][0] = s['threads'][0].replace('和 AI 做八格揮劍，有些格不必整個重產。回站姿那格直接重用第一格；左上隨揮也試過沿用身體、空手和雙靴，再換上完整右臂與劍。', '和 AI 做八格揮劍，有些格不必整個重產。回站姿那格直接重用第一格；左上隨揮也試過保留已踩穩的身體，只換持劍手。')
s['change'] = '明確記下首尾重用與隨揮的身體停留。'
s['result_rows'] = [['首尾','同一張來源'],['隨揮','身體沿用、持劍手新增'],['保住','前腳落點與已修部位'],['保留問題','軀幹變化與回收節奏']]
s = stories[25]
s['facebook'] = s['facebook'].replace('這次和 AI 做精靈圖，有些來源用洋紅色身體作上下文，目的是提供角色比例參考。拆出部件後，邊緣卻留下了殘紫。', '這次和 AI 做精靈圖，有些來源用洋紅色身體作上下文，讓完整持劍手可以在角色尺度下生成。拆出部件後，邊緣卻留下了殘紫。')
s['threads'][0] = s['threads'][0].replace('和 AI 做分層人物時，我們用洋紅色身體作角色比例參考，拆出部件後也留下殘紫。參考不保證比例正確，圖片透明了，也不代表邊緣已乾淨。', '和 AI 做分層人物時，洋紅色上下文能保留角色比例，但拆出部件後也留下殘紫。圖片透明了，不代表邊緣已乾淨。')
s = stories[26]
new_title = s['title']
s['title'] = '手拿對了還要檢查劍刃和劍柄'
s['folder'] = 'devlogs/L026_' + s['title']
s['facebook'] = s['facebook'].replace(new_title, s['title'], 1).replace('和 AI 做持劍角色時，即使某張看起來像右手握劍，也還要問：劍是不是接得合理。', '和 AI 做持劍角色，右手畫對了，還有下一個問題：劍是不是接得合理。')
s['threads'][0] = s['threads'][0].replace(new_title, s['title'], 1).replace('和 AI 做劍士，要分別查持劍手別、握點、刃柄軸線和遮擋。不能只因某一項看起來合理，就把整組當成「拿劍正確」。', '和 AI 做劍士，右手拿劍只是其中一項。握點、刃柄軸線、完整長度與遮擋，也要分開看，不能合成一個「拿劍正確」。')
s['problem'] = '手別正確，不代表握點與刃柄軸也正確。'
s = stories[27]
s.pop('focus_box', None)
s['pair_labels'] = ['同方向修正前的肩袖關係','新增肩甲後的局部試作']
for number, source in {25:12,28:19,29:20,32:20,33:20}.items():
    stories[number]['evidence'] = old[source]['evidence']
sources = {}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for s in data['stories']:
    s['facebook'] = s['facebook'].rsplit('\n\n', 1)[0] + '\n\n#獨立遊戲 #遊戲開發 #開發日誌 #' + s['tag'] + ' #Claude #Codex #AI協作 #AIAgent'
    s['counts'] = {'facebook_characters':len(s['facebook']), 'threads_characters':[len(t) for t in s['threads']]}
    for ref in s['evidence']:
        p = APP / ref['path']; sources[p.relative_to(ROOT).as_posix()] = sha(p)
    for ref in s['sources']:
        p = (APP / ref).resolve(); sources[p.relative_to(ROOT).as_posix()] = sha(p)
for ref in ['action-timeline.json','actors.json','evidence/experiments/R016/outcome.json','evidence/experiments/R016/checks/N-NW-raw-delivery-recovery.json']:
    p = APP / ref; sources[p.relative_to(ROOT).as_posix()] = sha(p)
for s in data['stories']:
    p = APP / 'evidence/publications/DEVLOG-20261126/assets' / (s['concept']+'-concept.png'); sources[p.relative_to(ROOT).as_posix()] = sha(p)
data['sources'] = sources
expected = json.loads((BASE/'reviews/ASTRA-A01-context.json').read_text(encoding='utf-8'))['reviewed_stories_sha256']
text = json.dumps(data,ensure_ascii=False,indent=2)+'\n'
candidates = [text.encode('utf-8'), text.replace('\n','\r\n').encode('utf-8')]
matches = [raw for raw in candidates if hashlib.sha256(raw).hexdigest() == expected]
if len(matches) != 1:
    raise SystemExit('Original review hash did not match; no reconstructed input was written.')
(BASE/'reviews/ASTRA-A01-stories.json').write_bytes(matches[0])
print(json.dumps({'status':'EXACT_REVIEW_INPUT_HASH_RECOVERED','sha256':expected,'bytes':len(matches[0])}))
