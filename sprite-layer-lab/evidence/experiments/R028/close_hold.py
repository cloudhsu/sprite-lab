"""Close spent A/B allowances after independently mapped raw calls; preserve bytes."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    jobs=[]
    for group in "AB":
        job=BASE/"attempts"/f"R028-SE-F03-WEAPON-{group}-A01"
        receipt=json.loads((job/"selected-execution-evidence.json").read_text(encoding="utf-8"))
        assert receipt["actual_image_calls"]==1 and receipt["artifact_byte_identity"] and receipt["actual_packet_equals_authored"]
        assert receipt["raw_sha256"]==sha(job/"raw.png")
        jobs.append(job.name)
    hold_path=APP/"runtime/generation-hold.json"
    current=hold_path.read_bytes();expected=json.loads(current)
    original=(BASE/"contracts/hold-before-R028.json").read_bytes()
    for job in jobs:
        del expected["allowed_trial_jobs"][job]
        assert job not in expected["completed_trial_jobs"]
        expected["completed_trial_jobs"].append(job)
    anchor=b'"R027-SE-F03-WEAPON-B01"'
    assert original.count(anchor)==1
    closing=original.replace(anchor,anchor+b',\r\n    "R028-SE-F03-WEAPON-A-A01",\r\n    "R028-SE-F03-WEAPON-B-A01"')
    assert json.loads(closing)==expected and expected["active"]
    with (BASE/"contracts/hold-before-close.json").open("xb") as stream:stream.write(current)
    hold_path.write_bytes(closing)
    with (BASE/"contracts/hold-final-state.json").open("xb") as stream:stream.write(closing)
    with (BASE/"contracts/hold-close-receipt.json").open("x",encoding="utf-8") as stream:
        json.dump({"active":True,"completed_jobs":jobs,"actual_image_calls":2,"remaining_image_call_budget":0,
            "current_runtime_sha256":sha(hold_path),"original_unrelated_bytes_preserved":True,"new_trial_requires_fresh_preflight":True},stream,indent=2);stream.write("\n")
    print(json.dumps({"active":True,"actual_calls":2,"remaining_budget":0,"new_calls_allowed":False}))


if __name__=="__main__":main()
