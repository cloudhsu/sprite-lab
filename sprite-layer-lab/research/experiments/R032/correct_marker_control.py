"""Preserve initial control, recompute isolated, assert all numeric results equal."""
from pathlib import Path
from datetime import datetime, timezone
import copy
import hashlib
import json
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    previous = BASE / "history/before-marker-source-clarification"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    runtime = APP / "runtime" / ("R032-CONTROL-IO-" + stamp)
    target = runtime / "evidence/experiments/R032"; target.mkdir(parents=True)
    for folder in ("inputs", "contracts"):
        shutil.copytree(BASE / folder, target / folder)
    for name in ("calibrate.py", "reviews/astra-unmarked-observations.json", "checks/observation-lock.json"):
        path = target / name; path.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(BASE / name, path)
    (target / "previews").mkdir()
    evidence = BASE / "checks/control-io-correction"; evidence.mkdir()
    with (evidence / "stdout.log").open("xb") as out, (evidence / "stderr.log").open("xb") as err:
        run = subprocess.run([sys.executable, str(target / "calibrate.py")], cwd=runtime, stdout=out, stderr=err)
    assert run.returncode == 0
    old = json.loads((previous / "calibration-report.json").read_text("utf-8"))
    new = json.loads((target / "checks/calibration-report.json").read_text("utf-8"))
    def numeric_content(value):
        value = copy.deepcopy(value); value.pop("driver_sha256")
        part = value["rendered_marker_recovery_secondary"]
        for key in ("scope", "source_png_sha256", "decoded_PNG_pixels_equal_in_memory_design"):
            part.pop(key, None)
        return value
    assert numeric_content(old) == numeric_content(new), "Label/PNG source correction must not alter a point, radius or result"
    replacements = []
    for name in ("checks/calibration-report.json", "previews/marked-control.png"):
        before, after = BASE / name, target / name
        replacements.append({"path": name, "before_sha256": sha(before), "after_sha256": sha(after)})
        before.write_bytes(after.read_bytes())
    receipt = {"status": "CORRECTED_WITH_ALL_NUMERIC_RESULTS_IDENTICAL", "reason": "Actual Astra review requested explicit projected-center labels; root also strengthened secondary recovery from memory-only to decoded saved PNG",
        "all_numeric_and_primary_observation_results_equal": True, "image_generation_calls": 0,
        "new_source": "Saved PNG decoded and pixel equality checked before marker extraction", "replacements": replacements,
        "old_versions_preserved": "history/before-marker-source-clarification", "runtime": str(runtime)}
    with (evidence / "receipt.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2); stream.write("\n")
    print(json.dumps({"status": receipt["status"], "new_image_calls": 0}))


if __name__ == "__main__":
    main()
