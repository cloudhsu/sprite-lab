"""Recompute R022 raw checks in a new isolated runtime directory, no generation."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
SOURCE = APP / "evidence/experiments/R022"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", help="Fresh evidence directory under this app's evidence/publications")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = Path(args.output_dir).resolve() if args.output_dir else BASE / "checks/replays" / stamp
    evidence.resolve().relative_to((APP / "evidence/publications").resolve())
    evidence.mkdir(parents=True, exist_ok=False)
    replay = (APP / "runtime" / ("REPLAY-R022-" + stamp)).resolve()
    replay.relative_to((APP / "runtime").resolve())
    replay.mkdir(exist_ok=False)
    paths = ["analyze_pair.py", "measure_geometry.py", "contracts/trial-v2.json", "inputs/01-complete-RIGHT-target1024.png"]
    for group in "AB":
        paths += [f"reviews/astra-{group}-observations.json", f"attempts/R022-SE-F03-RIGHT-{group}-A01/raw.png"]
    for name in paths:
        target = replay / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, target)
        assert sha(target) == sha(SOURCE / name)
    (replay / "checks").mkdir()
    (replay / "previews").mkdir()
    runs = []
    for script in ("analyze_pair.py", "measure_geometry.py"):
        args = [sys.executable, str(replay / script)]
        with (replay / (script + ".stdout.log")).open("xb") as out, (replay / (script + ".stderr.log")).open("xb") as err:
            result = subprocess.run(args, cwd=replay, stdout=out, stderr=err)
        assert result.returncode == 0, script
        for suffix in ("stdout.log", "stderr.log"):
            with (replay / (script + "." + suffix)).open("rb") as raw, (evidence / ("replay-" + script + "." + suffix)).open("xb") as retained:
                shutil.copyfileobj(raw, retained)
        runs.append({"script": script, "sha256": sha(replay / script), "exit_code": result.returncode})
    compared = []
    for name in ("checks/raw-pixel-report.json", "checks/geometry-report.json", "previews/guide-A-B-raw.png", "previews/A-raw-three-backgrounds.png", "previews/B-raw-three-backgrounds.png"):
        assert sha(replay / name) == sha(SOURCE / name), name
        compared.append({"path": name, "sha256": sha(SOURCE / name), "exact_bytes": True})
    report = {"status": "PASS", "scope": "Recompute stored-source diagnostics, not stochastic image generation or new composition", "new_image_calls": 0,
              "isolated_runtime_directory": str(replay), "runtime_path_verified": True, "original_sources_written": False,
              "driver_sha256": sha(Path(__file__)), "evidence_directory": str(evidence),
              "runs": runs, "exact_recomputed_outputs": compared,
              "dependencies": "Same installed Python/Pillow/numpy and Windows font as recorded, not a hermetic cross-platform build"}
    with (evidence / "replay.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"status": "PASS", "recomputed_outputs": len(compared), "new_image_calls": 0, "evidence": str(evidence)}))


if __name__ == "__main__":
    main()
