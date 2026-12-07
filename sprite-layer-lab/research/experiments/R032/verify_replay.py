"""Replay stored observation and frozen geometry, not a new AI observation."""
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
    runtime = APP / "runtime" / ("REPLAY-R032-" + stamp)
    dest = runtime / "evidence/experiments/R032"; dest.mkdir(parents=True)
    for directory in ("inputs", "contracts"):
        shutil.copytree(BASE / directory, dest / directory)
    for path in ["calibrate.py", "presentation.py", "reviews/astra-unmarked-observations.json", "checks/observation-lock.json"]:
        target = dest / path; target.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(BASE / path, target)
        assert sha(target) == sha(BASE / path)
    (dest / "previews").mkdir()
    evidence = BASE / "checks/replay" / stamp; evidence.mkdir(parents=True)
    commands = [[sys.executable, str(dest / "calibrate.py")], [sys.executable, str(dest / "presentation.py"), "--previews-only"]]
    runs = []
    for i, command in enumerate(commands):
        with (evidence / f"{i}.stdout.log").open("xb") as out, (evidence / f"{i}.stderr.log").open("xb") as err:
            result = subprocess.run(command, cwd=runtime, stdout=out, stderr=err)
        assert result.returncode == 0, command
        runs.append({"script": Path(command[1]).name, "exit_code": result.returncode})
    paths = ["checks/calibration-report.json", "previews/cap-surface-visibility.png", "previews/marked-control.png", "previews/cap-surface-visibility-labeled.png", "previews/center-versus-visible-features.png"]
    outputs = []
    for path in paths:
        assert sha(BASE / path) == sha(dest / path), path
        outputs.append({"path": path, "sha256": sha(BASE / path), "exact_bytes": True})
    assert (APP / "runtime/generation-hold.json").read_bytes() == (BASE / "inputs/hold-before.json").read_bytes()
    receipt = {"status": "PASS", "new_image_calls": 0, "new_AI_observations": 0, "original_sources_written": False,
        "scope": "Same stored unmarked observation, geometry and local Python/numpy/Pillow/font; exact reproducibility of deterministic processing only", "root_hold_unchanged": True,
        "runtime": str(runtime), "runs": runs, "exact_outputs": outputs}
    with (evidence / "replay.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2); stream.write("\n")
    print(json.dumps({"status": "PASS", "exact_outputs": len(outputs), "new_image_calls": 0, "new_AI_observations": 0}))


if __name__ == "__main__":
    main()
