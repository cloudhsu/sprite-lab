"""Exact cached-observation replay, isolated from retained originals."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    replay = APP / "runtime" / ("REPLAY-R035-"+stamp) / "evidence/experiments/R035"
    for name in ["inputs", "contracts"]: shutil.copytree(BASE / name, replay / name)
    for name in ["reviews", "checks", "previews", "masks", "layers"]: (replay / name).mkdir()
    for name in ["partition_layers.py", "alpha_control.py", "reviews/astra-protocol-review.json", "reviews/astra-visible-core-observations.json", "checks/observation-lock.json"]:
        shutil.copyfile(BASE / name, replay / name)
    result = subprocess.run([sys.executable, str(replay / "partition_layers.py")], capture_output=True)
    output = BASE / "checks" / ("replay-"+stamp); output.mkdir()
    (output / "stdout.log").write_bytes(result.stdout); (output / "stderr.log").write_bytes(result.stderr)
    assert result.returncode == 0, result.stderr
    names = ["checks/occlusion-report.json"]+[p.relative_to(BASE).as_posix() for folder in ["previews", "masks", "layers"] for p in sorted((BASE / folder).glob("*.png")) if not p.name.endswith("-reading.png")]
    assert len(names) == 26, names
    rows = [{"path": name, "sha256": sha(BASE / name), "replay_sha256": sha(replay / name)} for name in names]
    assert all(r["sha256"] == r["replay_sha256"] for r in rows)
    with (output / "replay.json").open("x", encoding="utf-8") as stream:
        json.dump({"status": "PASS", "outputs": rows, "scope": "Same Python/numpy/Pillow, cached prior native observations; no fresh annotation or generation"}, stream, indent=2); stream.write("\n")
    print(json.dumps({"status": "EXACT_REPLAY_PASS", "outputs": len(rows)}))


if __name__ == "__main__": main()
