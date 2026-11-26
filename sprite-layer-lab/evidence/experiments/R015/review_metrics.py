from pathlib import Path
import json,sys
r=Path(__file__).resolve().parent
for d in sys.argv[1:]:
 print(d)
 for i in [1,2,3,4,5,6,7]:
  key=f'F{i:02}';j=json.loads((r/f'guides/{d}/{key}/landmarks.json').read_text())['projected_joints'];print(key,{k:[round(x,1) for x in j[k]] for k in ['Rshoulder','Relbow','Rwrist','guard','tip']})
