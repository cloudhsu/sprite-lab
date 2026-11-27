"""Replay both stored-source stages in fresh ignored folders, without generation."""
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
    evidence=BASE/"checks/replays"/stamp;evidence.mkdir(parents=True)
    results=[]
    for rid in ("R026","R027"):
        source=APP/"evidence/experiments"/rid
        replay=(APP/"runtime"/("REPLAY-"+rid+"-"+stamp)).resolve()
        replay.relative_to((APP/"runtime").resolve());replay.mkdir()
        if rid=="R026":
            scripts=["analyze_pair.py","measure_geometry.py"]
            paths=scripts+["viewport.py","dispatch.py","contracts/trial-v1.json","inputs/01-RIGHT-target1024.png"]
            for g in "AE":paths += [f"reviews/astra-{g}-observations.json",f"attempts/{rid}-SE-F03-RIGHT-{g}-A01/raw.png"]
            outputs=["checks/raw-pixel-report.json","checks/geometry-report.json","previews/guide-A-E-canonical.png"]
            outputs += [f"previews/{g}-raw-three-backgrounds.png" for g in "AE"]
        else:
            scripts=["analyze_sources.py","measure_parts.py","check_assembly_eligibility.py"]
            paths=scripts+["dispatch.py","contracts/trial-v1.json"]
            contract=json.loads((source/"contracts/trial-v1.json").read_text("utf-8"))
            for role,job in contract["job_ids"].items():
                paths += [f"inputs/01-{role}-target1024.png",f"reviews/astra-{role}-observations.json",f"attempts/{job}/raw.png"]
            outputs=["checks/raw-pixel-report.json","checks/source-geometry-report.json","checks/assembly-eligibility.json","previews/guide-and-source-roles.png"]
            for role in contract["job_ids"]:outputs += [f"previews/{role}-raw-three-backgrounds.png",f"previews/{role}-source-canonical-window.png"]
        for name in paths:
            dest=replay/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/name,dest)
            assert sha(dest)==sha(source/name)
        (replay/"checks").mkdir();(replay/"previews").mkdir()
        runs=[]
        for script in scripts:
            with (evidence/(rid+"-"+script+".stdout.log")).open("xb") as out,(evidence/(rid+"-"+script+".stderr.log")).open("xb") as err:
                run=subprocess.run([sys.executable,str(replay/script)],stdout=out,stderr=err,cwd=replay)
            runs.append({"script":script,"sha256":sha(replay/script),"exit_code":run.returncode});assert run.returncode==0,(rid,script)
        rows=[]
        for name in outputs:
            assert sha(source/name)==sha(replay/name),(rid,name)
            rows.append({"path":name,"sha256":sha(source/name),"exact_bytes":True})
        results.append({"round":rid,"isolated_runtime_directory":str(replay),"runs":runs,"exact_recomputed_outputs":rows})
    report={"status":"PASS","new_image_calls":0,"original_sources_written":False,"driver_sha256":sha(Path(__file__)),"rounds":results,
        "scope":"Stored raw and same AI annotations; not independent anatomy review, stochastic generation or final-art validation",
        "dependencies":"Same local Python/Pillow/numpy and Windows font, not hermetic cross-platform build"}
    (evidence/"replay.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"PASS","exact_outputs":sum(len(r["exact_recomputed_outputs"]) for r in results),"new_calls":0}))


if __name__=="__main__":main()
