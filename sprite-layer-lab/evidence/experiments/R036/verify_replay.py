"""Repeat fixed raw-to-window analysis with cached reviews, never new image calls."""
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
    sandbox=APP/"runtime"/("REPLAY-R036-"+stamp);replay=sandbox/"evidence/experiments/R036"
    for name in ["inputs","contracts"]:shutil.copytree(BASE/name,replay/name)
    for name in ["checks","reviews","previews","attempts"]:(replay/name).mkdir()
    legacy=replay.parent/"R031";legacy.mkdir();shutil.copyfile(BASE.parent/"R031/measurement_core.py",legacy/"measurement_core.py")
    for name in ["analyze_sources.py","measure_candidates.py","contact_core.py","checks/input-window.json"]:
        shutil.copyfile(BASE/name,replay/name)
    for group in "AB":
        job=f"R036-SE-F03-CONTACT-{group}-A01";(replay/"attempts"/job).mkdir()
        for name in ["raw.png","selected-execution-evidence.json"]:shutil.copyfile(BASE/"attempts"/job/name,replay/"attempts"/job/name)
        for name in [f"checks/{group}-full-artifact-path.json",f"reviews/astra-{group}-observations.json"]:shutil.copyfile(BASE/name,replay/name)
    output=BASE/"checks"/("replay-"+stamp);output.mkdir()
    for index,name in enumerate(["analyze_sources.py","measure_candidates.py"]):
        result=subprocess.run([sys.executable,str(replay/name)],capture_output=True)
        (output/f"{index}.stdout.log").write_bytes(result.stdout);(output/f"{index}.stderr.log").write_bytes(result.stderr)
        assert result.returncode==0,result.stderr
    names=["checks/raw-source-report.json","checks/diagnostic-recipes.json","checks/feature-report.json"]+[p.relative_to(replay).as_posix() for p in sorted((replay/"previews").glob("*.png"))]
    assert len(names)==14,names
    rows=[{"path":name,"sha256":sha(BASE/name),"replay_sha256":sha(replay/name)} for name in names]
    assert all(row["sha256"]==row["replay_sha256"] for row in rows)
    with (output/"replay.json").open("x",encoding="utf-8") as stream:
        json.dump({"status":"PASS","outputs":rows,"scope":"Original two raws and cached native reviews; same Python/numpy/Pillow/font; no new generation or AI annotation"},stream,indent=2);stream.write("\n")
    print(json.dumps({"status":"EXACT_REPLAY_PASS","outputs":len(rows)}))


if __name__=="__main__":main()
