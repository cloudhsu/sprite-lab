"""Replay fixed-source diagnostics in an isolated app-shaped runtime tree."""
from pathlib import Path
from datetime import datetime,timezone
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
    runtime=(APP/"runtime"/("REPLAY-R029-"+stamp)).resolve();runtime.relative_to((APP/"runtime").resolve());runtime.mkdir()
    dest=runtime/"evidence/experiments/R029"
    paths=["dispatch.py","measurement_core.py","analyze_sources.py","measure_weapons.py","presentation.py","contracts/trial-v1.json","contracts/observation-addendum-v1.json"]
    for g in "AB":paths += [f"inputs/01-{g}-target1024.png",f"reviews/astra-{g}-observations.json",f"attempts/R029-SE-F03-WEAPON-{g}-A01/raw.png"]
    for name in paths:
        p=dest/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(BASE/name,p);assert sha(BASE/name)==sha(p)
    for name in ["check_assembly_eligibility.py"]:
        p=dest.parent/"R027"/name;p.parent.mkdir(exist_ok=True);shutil.copyfile(BASE.parent/"R027"/name,p)
    for folder in [dest/"checks",dest/"previews",runtime/"viewer"]:folder.mkdir()
    (runtime/"viewer/catalog.json").write_text('{"versions":[]}\n',encoding="utf-8")
    evidence=BASE/"checks/replay"/stamp;evidence.mkdir(parents=True)
    runs=[]
    for script in ["analyze_sources.py","measure_weapons.py","presentation.py"]:
        with (evidence/(script+".stdout.log")).open("xb") as out,(evidence/(script+".stderr.log")).open("xb") as err:
            run=subprocess.run([sys.executable,str(dest/script)],cwd=runtime,stdout=out,stderr=err)
        runs.append({"script":script,"sha256":sha(dest/script),"exit_code":run.returncode});assert run.returncode==0,script
    names=["checks/raw-pixel-report.json","checks/geometry-report.json","previews/guide-and-source-viewports.png"]
    for g in "AB":names += [f"previews/{g}-raw-three-backgrounds.png",f"previews/{g}-source-canonical-window.png",f"previews/{g}-actual-points-canonical.png"]
    outputs=[]
    for name in names:
        assert sha(BASE/name)==sha(dest/name),name
        outputs.append({"path":name,"sha256":sha(BASE/name),"exact_bytes":True})
    result={"status":"PASS","new_image_calls":0,"original_sources_written":False,"runtime":str(runtime),"driver_sha256":sha(Path(__file__)),"runs":runs,"exact_outputs":outputs,
        "catalog_fixture_scope":"Empty isolated catalog only enables rendering2point diagnostics; real shared viewer validated separately, fixture catalog not compared or claimed real",
        "scope":"Same stored raw and AI points, no independent anatomy or stochastic generation reproduction","dependencies":"Same local Python/Pillow/numpy/Windowsfont"}
    with (evidence/"replay.json").open("x",encoding="utf-8") as stream:json.dump(result,stream,indent=2);stream.write("\n")
    print(json.dumps({"status":"PASS","exact_outputs":len(outputs),"new_image_calls":0}))


if __name__=="__main__":main()
