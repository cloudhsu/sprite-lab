from pathlib import Path
import json,subprocess,sys
r=Path(__file__).resolve().parent
review=r/'reviews/ASTRA-S-shoulder-preflight.md';review.write_text('''# S/F03局部BODY預審

2026-11-20｜同一Astra實圖審查｜MODEL_TRIAL_ALLOWED，限一次。已核對兩1024裁圖、prompt、inputs。target抬持劍側甲近下頷，上胸領口仍有連續接合空間，style的低肩姿勢明確列已知缺陷。

採用mask須涵蓋新／舊甲和之間肩帶上胸，允許來源透明清掉舊輪廓以免雙甲。縮回128native後疊既有RIGHT，看袖根進入甲下、領口肩帶連續、F02到F03抬肩可讀。只允許試產，採用待實圖。
''',encoding='utf-8');result=subprocess.run([sys.executable,str(r/'allow_trials.py'),'--review','reviews/ASTRA-S-shoulder-preflight.md','S-shoulder-repair']);assert result.returncode==0
queue=r/'contracts/queue-N-repair.json';old=queue.read_bytes();(r/'history/queue-repairs-before-S-shoulder-addition.json').write_bytes(old);data=json.loads(old);name='R015-S-F03-SHOULDER-REPAIR-A02';assert name not in data['jobs'];data['jobs'].append(name);queue.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');print('Appended1reviewedSlocalpatchafter2reviewedNrepairs;17plannedtotalcalls.')
