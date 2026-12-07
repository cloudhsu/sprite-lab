from pathlib import Path
import json,sys
r=Path(__file__).resolve().parent;sys.path.insert(0,str(r));from compose_direction import stage
d,version=sys.argv[1:3]
for i in range(1,9):
 key=f'F{i:02}';file=r/f'composites/{version}/{d}-{key}.json';recipe=json.loads(file.read_text());outputs=[file]
 for v in recipe['layers']:outputs.append(r.parents[2]/v['source'])
 stage(d,key,'register',outputs,'完成實際整層尺度／固定viewport及位移登錄，從本格配方讀回；不是2D關節重建或逐骨fit。',[{'name':'canonical_canvas_and_transform_written','verdict':'PASS'},{'name':'anatomical_reconstruction','verdict':'NOT_RUN'}],tag=version)
print('Recorded8actualregistrationstages '+version)
