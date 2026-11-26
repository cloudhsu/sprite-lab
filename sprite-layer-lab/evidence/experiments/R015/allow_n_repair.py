from pathlib import Path
import subprocess,sys
r=Path(__file__).resolve().parent
prompt=r/'attempts/R015-N-F05-BODY-REPAIR-A02/prompt.txt';old=prompt.read_bytes();(r/'history/N-F05-repair-prompt-before-plate-word-fix.txt').write_bytes(old);text=old.decode('utf-8');assert 'labels,plates or background' in text;prompt.write_text(text.replace('labels,plates or background','labels or background'),encoding='utf-8')
review=r/'reviews/ASTRA-N-F05-repair-preflight.md';review.write_text('''# N/F05 BODY 定向修正預審

2026-11-20｜同一astra_art_review實際回覆｜MODEL_TRIAL_ALLOWED，限N/F05 BODY一次。

1024方形目標呈現北向背影、左腳往深處跨出、右腳靠近鏡頭；F01只供材質髮型線條。送出前刪除no-add列表中的plates，避免與要求雙肩甲矛盾；root已修正並保留修正前提示詞。回圖核對雙靴橫距／縱差、左膝縮短、左肩較低；正背方向正確仍可能退回idle。通過後供F05/F06 BODYhold共用，F07回收過早另列殘差。非正式接受。
''',encoding='utf-8')
result=subprocess.run([sys.executable,str(r/'allow_trials.py'),'--review','reviews/ASTRA-N-F05-repair-preflight.md','N-repair']);raise SystemExit(result.returncode)
