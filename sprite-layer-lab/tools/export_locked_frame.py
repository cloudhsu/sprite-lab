"""Project-only transparent-canvas exporter for reviewed formal 2D parts.

Reads locked layer coordinates, roles and hashes. It never opens guide rasters;
3D-derived coordinates are metadata, not another RGBA layer. Existing Pillow
composition is retained; this boundary adds this project's missing role/hash
guard and input-read evidence, not a new generic sprite-processing framework.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import hashlib,json
from PIL import Image

FORMAL_ROLES={'FORMAL_AI_ART','FORMAL_AI_PATCH'}
def compose_locked(recipe,project):
    project=relocate(Path(project)).resolve();size=recipe['canvas'];layers=recipe['layers']
    if len(size)!=2 or any(type(v) is not int or v<=0 for v in size):raise ValueError('Invalid fixed canvas')
    if not layers:raise ValueError('No official layers')
    deny=set(recipe.get('forbidden_guide_raster_sha256',[]));resolved=[]
    # Validate the whole packet before opening any pixel image.
    for layer in layers:
        if layer.get('role') not in FORMAL_ROLES:raise ValueError('Forbidden or missing raster role: '+str(layer.get('id')))
        p=relocate(project/layer['source']).resolve();lab_relative(p, project)
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        if digest!=layer['sha256']:raise ValueError('Source hash mismatch: '+layer['id'])
        if digest in deny:raise ValueError('Guide raster cannot be relabelled as formal art: '+layer['id'])
        xy=layer['paste_xy']
        if len(xy)!=2 or any(type(v) is not int for v in xy):raise ValueError('Integer locked coordinates required')
        resolved.append((layer,p,digest))
    final=Image.new('RGBA',tuple(size),(0,0,0,0));reads=[]
    for layer,p,digest in resolved:
        part=Image.open(p).convert('RGBA');x,y=layer['paste_xy']
        if x<0 or y<0 or x+part.width>size[0] or y+part.height>size[1]:raise ValueError('Part outside fixed cell: '+layer['id'])
        final.alpha_composite(part,(x,y));reads.append({'id':layer['id'],'role':layer['role'],'path':lab_relative(p, project).as_posix(),'sha256':digest,'paste_xy':[x,y],'size':list(part.size)})
    return final,{'initial_canvas_rgba':[0,0,0,0],'raster_reads':reads,'guide_raster_reads':0,'fixed_cell':size,
                  'limits':'Role/hash/read-path guard;doesnotdetectproxyshapesalreadycopiedinsideAIart.'}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--recipe',required=True);parser.add_argument('--output',required=True);parser.add_argument('--read-log',required=True)
    args=parser.parse_args();project=relocate(Path(__file__)).resolve().parents[1]
    data=json.loads(relocate(Path(args.recipe)).read_text(encoding='utf-8'));image,report=compose_locked(data,project)
    output=relocate(Path(args.output));log=relocate(Path(args.read_log))
    if output.exists() or log.exists():raise FileExistsError('Preserve existing export')
    output.parent.mkdir(parents=True,exist_ok=True);log.parent.mkdir(parents=True,exist_ok=True);image.save(output)
    report['output_sha256']=hashlib.sha256(output.read_bytes()).hexdigest()
    log.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(output),'layers':len(report['raster_reads']),'guide_raster_reads':0}))
