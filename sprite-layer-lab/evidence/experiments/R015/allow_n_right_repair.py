from pathlib import Path
import subprocess,sys,json
r=Path(__file__).resolve().parent;prompt=r/'attempts/R015-N-RIGHT-REPAIR-A02/prompt.txt';old=prompt.read_bytes();(r/'history/N-RIGHT-repair-prompt-before-NW-clause-fix.txt').write_bytes(old);text=old.decode('utf-8');assert 'NOT its NW view or pose' in text;prompt.write_text(text.replace('NOT its NW view or pose',"Image2 is the same N character and supplies clothing/ink only; keep Image1's pose,camera and placement"),encoding='utf-8')
review=r/'reviews/ASTRA-N-RIGHT-repair-preflight.md';review.write_text('''# N RIGHT七格投影長度修正預審

2026-11-20｜同一Astra實際回覆｜MODEL_TRIAL_ALLOWED，限N RIGHT A02一次。guide的guard/tip y差與83/88/61/95/72/38/83px一致、x同線，F03/F06與原失敗有直接區別。Image2已換N F01衣料，送出前root刪掉NW舊殘句並保留修前prompt。回圖逐格比較護手／劍尖絕對座標和長度，只採改善的相位，不能把新回圖一律算成功。不自動重試。
''',encoding='utf-8')
ret=subprocess.run([sys.executable,str(r/'allow_trials.py'),'--review','reviews/ASTRA-N-RIGHT-repair-preflight.md','N-right-repair']);assert ret.returncode==0
queue=r/'contracts/queue-N-repair.json';old=queue.read_bytes();(r/'history/queue-N-repair-before-RIGHT-addition.json').write_bytes(old);data=json.loads(old);assert 'R015-N-RIGHT-REPAIR-A02' not in data['jobs'];data['jobs'].append('R015-N-RIGHT-REPAIR-A02');queue.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8');print('Added1reviewedRIGHTcall after the already-reviewedBODYcall;sameLunaserial.')
