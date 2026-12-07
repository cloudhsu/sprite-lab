"""Replay the frozen observations and fixed mappings; no new AI observation."""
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
    sandbox = APP / "runtime" / ("REPLAY-R033-"+stamp)
    replay = sandbox / "evidence/experiments/R033"
    for name in ["inputs", "contracts"]:
        shutil.copytree(BASE / name, replay / name)
    for name in ["reviews", "checks", "previews"]:
        (replay / name).mkdir()
    for name in ["contact_screen.py", "reviews/astra-protocol-review.json", "reviews/astra-region-observations.json", "checks/observation-lock.json"]:
        shutil.copyfile(BASE / name, replay / name)
    result = subprocess.run([sys.executable, str(replay / "contact_screen.py")], capture_output=True)
    output = BASE / "checks" / ("replay-"+stamp)
    output.mkdir()
    (output / "stdout.log").write_bytes(result.stdout)
    (output / "stderr.log").write_bytes(result.stderr)
    assert result.returncode == 0, result.stderr
    names = ["checks/contact-report.json"] + [p.relative_to(BASE).as_posix() for p in sorted((BASE / "previews").glob("*.png")) if "order-reading" not in p.name]
    assert len(names) == 10
    rows = [{"path": name, "sha256": sha(BASE / name), "replay_sha256": sha(replay / name)} for name in names]
    assert all(r["sha256"] == r["replay_sha256"] for r in rows)
    with (output / "replay.json").open("x", encoding="utf-8") as stream:
        json.dump({"status": "PASS", "outputs": rows, "image_calls": 0, "observation": "Previously cached actual Astra regions; not fresh AI repeat", "scope": "Same local Python/Pillow environment, fixed source bytes and mapping"}, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"status": "EXACT_REPLAY_PASS", "outputs": len(rows)}))


if __name__ == "__main__":
    main()
