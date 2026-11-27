"""Close the3spent calls; all unrelated hold bytes retained."""
from pathlib import Path
import hashlib
import json
from dispatch import JOBS

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    for name in JOBS.values():
        job=BASE/"attempts"/name;row=json.loads((job/"selected-execution-evidence.json").read_text(encoding="utf-8"))
        assert row["actual_image_calls"]==1 and row["actual_packet_equals_authored"] and row["artifact_byte_identity"]
        assert sha(job/"raw.png")==row["raw_sha256"]
    hold=APP/"runtime/generation-hold.json";before=hold.read_bytes();expected=json.loads(before)
    original=(BASE/"contracts/hold-before-R027.json").read_bytes()
    for name in JOBS.values():
        del expected["allowed_trial_jobs"][name];assert name not in expected["completed_trial_jobs"];expected["completed_trial_jobs"].append(name)
    anchor=b'"R026-SE-F03-RIGHT-E-A01"';assert original.count(anchor)==1
    addition=b''.join((',\r\n    "'+name+'"').encode() for name in JOBS.values())
    closing=original.replace(anchor,anchor+addition);assert json.loads(closing)==expected and expected["active"]
    with (BASE/"contracts/hold-before-close.json").open("xb") as stream:stream.write(before)
    hold.write_bytes(closing)
    with (BASE/"contracts/hold-final-state.json").open("xb") as stream:stream.write(closing)
    with (BASE/"contracts/hold-close-receipt.json").open("x",encoding="utf-8") as stream:
        json.dump({"active":True,"completed_jobs":list(JOBS.values()),"actual_image_calls":3,"remaining_trial_budget":0,"current_runtime_sha256":sha(hold),"unrelated_original_bytes_preserved":True,"new_calls_require_fresh_preflight":True},stream,indent=2);stream.write("\n")
    print(json.dumps({"actual_calls":3,"remaining_trial_budget":0,"hold_active":True}))


if __name__=="__main__":main()
