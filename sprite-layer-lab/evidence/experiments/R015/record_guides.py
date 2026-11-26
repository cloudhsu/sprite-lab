from pathlib import Path
import json,sys
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r));from compose_direction import stage
metrics=json.loads((r/'checks/guide-build.json').read_text())
for d in metrics['directions']:
 for i in range(1,9):
  key=f'F{i:02}';folder=r/f'guides/{d}/{key}'
  stage(d,key,'guide',[folder/'color-shading.png',folder/'lineart.png',folder/'landmarks.json',folder/'depth-ids.npz'],'旋轉同一世界姿勢取得本向正交投影，保留色塊、線稿、深度與座標；導引不是正式RGB。',[{'name':'guide_extent','verdict':'PASS','source':'evidence/experiments/R015/checks/guide-build.json'},{'name':'proxy_hand_anatomy','verdict':'UNKNOWN'}],tag='guide-v1')
print('Recorded56 guide stages; generated art not claimed.')
