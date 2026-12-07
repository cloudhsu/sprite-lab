"""Recompute frozen source diagnostics in fresh ignored runtime folders, no model."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence=BASE/"checks/replays"/stamp
    evidence.mkdir(parents=True,exist_ok=False)
    results=[]
    for round_id,groups,contract,target,pair in [
        ("R023","AC","trial-v2.json","01-A-isolated-target1024.png","guide-A-C-raw.png"),
        ("R024","AD","trial-v1.json","01-RIGHT-target1024.png","guide-A-D-raw.png")]:
        source=APP/"evidence/experiments"/round_id
        replay=(APP/"runtime"/("REPLAY-"+round_id+"-"+stamp)).resolve()
        replay.relative_to((APP/"runtime").resolve())
        replay.mkdir(exist_ok=False)
        paths=["analyze_pair.py","measure_geometry.py","contracts/"+contract,"inputs/"+target]
        for group in groups:paths += [f"reviews/astra-{group}-observations.json",f"attempts/{round_id}-SE-F03-RIGHT-{group}-A01/raw.png"]
        for name in paths:
            dest=replay/name;dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/name,dest)
            assert sha(dest)==sha(source/name)
        (replay/"checks").mkdir();(replay/"previews").mkdir()
        runs=[]
        for script in ("analyze_pair.py","measure_geometry.py"):
            argv=[sys.executable,str(replay/script)]
            with (evidence/(round_id+"-"+script+".stdout.log")).open("xb") as out,(evidence/(round_id+"-"+script+".stderr.log")).open("xb") as err:
                run=subprocess.run(argv,cwd=replay,stdout=out,stderr=err)
            runs.append({"script":script,"script_sha256":sha(replay/script),"exit_code":run.returncode})
            assert run.returncode==0,(round_id,script)
        names=["checks/raw-pixel-report.json","checks/geometry-report.json","previews/"+pair]
        names += [f"previews/{g}-raw-three-backgrounds.png" for g in groups]
        outputs=[]
        for name in names:
            assert sha(source/name)==sha(replay/name),(round_id,name)
            outputs.append({"path":name,"sha256":sha(source/name),"exact_bytes":True})
        results.append({"round":round_id,"runs":runs,"isolated_runtime_directory":str(replay),"runtime_path_verified":True,"exact_recomputed_outputs":outputs})
    report={"status":"PASS","new_image_calls":0,"scope":"Stored raw diagnostics, not stochastic generation or new composition",
        "original_sources_written":False,"driver_sha256":sha(Path(__file__)),"rounds":results,
        "dependencies":"Same local Python/Pillow/numpy and Windows font; not hermetic cross-platform build"}
    with (evidence/"replay.json").open("x",encoding="utf-8") as stream:json.dump(report,stream,indent=2);stream.write("\n")
    print(json.dumps({"status":"PASS","recomputed_outputs":sum(len(r["exact_recomputed_outputs"]) for r in results),"new_image_calls":0,"evidence":str(evidence)}))


if __name__=="__main__":main()
