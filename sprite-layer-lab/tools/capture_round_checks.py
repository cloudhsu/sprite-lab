"""Run source provenance and existing automatic QC; preserve raw logs/flags.

Usage: python tools/capture_round_checks.py R005 [R006 ...]
Deduplicate identical PNG hashes but retain each consuming file as an alias.
"""
from pathlib import Path
import sys as _evidence_sys
_evidence_tools = str(Path(__file__).resolve().parents[2] / 'tools')
if _evidence_tools not in _evidence_sys.path: _evidence_sys.path.insert(0, _evidence_tools)
from evidence_paths import relocate, lab_relative, lab_contains
import hashlib,json,subprocess,sys,time
from datetime import datetime,timezone
from PIL import Image
from resolve_image_source import resolve_image_source
project=relocate(Path(__file__)).resolve().parents[1]
tool=relocate(Path(r'D:\Cloud\cloudbox-skills\.agents\skills\game-art-pipeline\scripts\check_sprite_crop_integrity.py'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for round_id in sys.argv[1:]:
    root=relocate(project/'evidence/experiments'/round_id)
    number=1
    while (root/f'checks/technical-A{number:02}').exists():number+=1
    dest=root/f'checks/technical-A{number:02}';dest.mkdir(parents=True)
    calls=[];images={}
    for folder in sorted((root/'attempts').iterdir()):
        if not folder.is_dir() or not (folder/'execution.json').exists():continue
        execution=json.loads((folder/'execution.json').read_text(encoding='utf-8'))
        row={'attempt':folder.name,'raw_returned':(folder/'raw.png').exists(),'execution':execution,
             'purpose':'DOCUMENTATION' if '-DOC-' in folder.name else 'CHARACTER_ART'}
        if row['raw_returned']:
            raw=folder/'raw.png';response=json.loads((folder/'response.txt').read_text(encoding='utf-8'))
            source,provenance=resolve_image_source(folder);original_prompt=(folder/'prompt.txt').read_text(encoding='utf-8')
            row.update({'image_sha256':sha(raw),'source_path':str(source),'source_provenance':provenance,
                        'exact_call_source_hash_matches':source.is_file() and sha(source)==sha(raw),
                        'submitted_prompt_matches_authored':response.get('actual_submitted_prompt')==original_prompt,
                        'size':list(Image.open(raw).size),'backing_image_model':response.get('exact_backing_image_model_if_exposed')})
            assert row['exact_call_source_hash_matches'],folder.name
            # Retain discrepancy if wrapper response uses formatting; don't silently claim match.
            if row['purpose']=='CHARACTER_ART':images.setdefault(sha(raw),[]).append(raw)
        calls.append(row)
    # Final/composite images only, not masks/contacts/guide diagnostics.
    for path in sorted((root/'composites').glob('*/*-F[0-9][0-9].png')):
        images.setdefault(sha(path),[]).append(path)
    reps=[v[0] for v in images.values()]
    results=[]
    modes={'edge-clip':'EDGE-CLIP','stray-fragment':'STRAY','matte-residue':'MATTE-RESIDUE','edge-fringe':'EDGE-FRINGE'}
    for mode,prefix in modes.items():
        config={'tool_sha256':sha(tool),'mode':mode,'settings':'unmodified skill defaults'}
        config_sha=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest()
        args=[sys.executable,str(tool),mode]+[str(p) for p in reps]
        start=time.monotonic();run=subprocess.run(args,capture_output=True)
        (dest/(mode+'-stdout.txt')).write_bytes(run.stdout);(dest/(mode+'-stderr.txt')).write_bytes(run.stderr)
        output=run.stdout.decode('utf-8',errors='replace')
        flagged=[digest for digest,paths in images.items() if prefix+' '+str(paths[0])+':' in output]
        results.append({'mode':mode,'config':config,'config_sha256':config_sha,'exit_code':run.returncode,
                        'elapsed_seconds':time.monotonic()-start,'unique_images_checked':len(reps),
                        'flagged_image_sha256':flagged,'issue_instances':[{'image_sha256':h,'checkconfig_sha256':config_sha,'issue_code':mode} for h in flagged],
                        'scope':'Automatic heuristic flag; human/visual confirmation separate. White hair/armor/blade can trigger neutral-gray matte rules.'})
        print(round_id,mode,'flagged',len(flagged),'of',len(reps),flush=True)
    report={'created_at_utc':datetime.now(timezone.utc).isoformat(),'round':round_id,'calls':calls,
            'returned_character_calls':sum(r['raw_returned'] and r['purpose']=='CHARACTER_ART' for r in calls),
            'returned_documentation_calls':sum(r['raw_returned'] and r['purpose']=='DOCUMENTATION' for r in calls),
            'no_image_calls':sum(not r['raw_returned'] for r in calls),
            'images':[{'sha256':h,'representative':str(lab_relative(paths[0], project)).replace('\\','/'),
                       'aliases':[lab_relative(p, project).as_posix() for p in paths]} for h,paths in images.items()],
            'QC':results,'flagged_unique_images':len(set(h for r in results for h in r['flagged_image_sha256'])),
            'scope':'Only completed local attempts and retained composite frames at this checkpoint; actual user/Astra/geometry verdicts are separate.'}
    (dest/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(str(dest/'report.json'),flush=True)
