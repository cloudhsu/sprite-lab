"""Prepare a real-browser regression using the retained viewer check shape."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent;p=r.parents[2]
source=r.parent/'R008/checks/qa-new-image.mjs';text=source.read_text(encoding='utf-8')
text=text.replace('R008','R013').replace('R013-V002','R013-V003')
text=text.replace("length===3,'Three actual retained layers'","length===6,'Six actual retained layers'")
text=text.replace("length===2,'First actual new trial lost'","length===5,'First actual new trial lost'")
text=text.replace('layerCount:3','layerCount:6').replace("'left-hand'","'base-shoes'")
text=text.replace('Newhand WebGL','Newfoot WebGL').replace('Newarticulatedmodel','Newfootmodel')
(r/'checks/qa-final-art.mjs').write_text(text,encoding='utf-8')
(r/'checks/browser-recipe-source.json').write_text(json.dumps({'reused_source':source.relative_to(p).as_posix(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'changes':'R013-V003,6actual layers,retainedV0015layers,base-shoesinspection'},indent=2)+'\n',encoding='utf-8')
entry=p/'00_START_HERE.md';old=entry.read_bytes();hist=r/'history'/('entry-before-final-'+hashlib.sha256(old).hexdigest()+'.md');hist.write_bytes(old)
t=entry.read_text(encoding='utf-8').replace('版本：0.12｜','版本：0.13｜',1)
marker='最新可用檢視：'
msg='最新實際人物修正版：[R013-V003／NW／F05](http://127.0.0.1:8765/viewer/#version=R013-V003&direction=NW&frame=0&inspection=final)。新鞋楦真實回圖2次，再以既有calf片段零生成重接85像素；左右鞋配對有支持、後脛局部接縫可用，投影殘差與小材質痕保留，使用者尚未審圖。[完整紀錄](evidence/experiments/R013/WORKFLOW.md)。不是完整八格／八方向已完成。\n\n'
if '最新實際人物修正版：' not in t:t=t.replace(marker,msg+marker,1)
entry.write_text(t,encoding='utf-8')
wf=r/'WORKFLOW.md';t=wf.read_text(encoding='utf-8').replace('版本：1｜','版本：2｜',1).replace('已回圖／已合成，最終複查中','兩次回圖及局部重接完成，公開驗證中')
t+='\n\n## 最終兩步與實測結論\n\nS08：A02僅採指定小腿區，前脛8→3px改善、後脛14→11px仍FAIL；原參考帶曾混入舊鞋面，產前更正後才耗用最後一call。\n\nS09：依Astra確認的乾淨小腿來源逐列移貼6列，左側4px混合，重接原缺口；僅85像素改動，新增生成0次。V003在深淺底沒有雙輪廓／透明楔形，局部可用；高倍材質小痕與原投影殘差照留。\n\n[V003成品](composites/R013-V003/NW-F05.png) · [來源片段座標](checks/R013-V003/source-strip-provenance.json) · [實圖複核](reviews/ASTRA-boots-V003-source-rejoin.md) · [統計](STATISTICS.md) · [改善與不足](ASSESSMENT.md)。使用者未審新圖，尚未做完整連播。\n'
wf.write_text(t,encoding='utf-8')
print('Final image, inherited browser recipe and current entry updated; no new art calls.')
