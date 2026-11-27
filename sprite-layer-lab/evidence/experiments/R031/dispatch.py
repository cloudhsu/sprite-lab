"""Write-once2-job dispatch guard; no model calls, no replacement role."""
from pathlib import Path
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
JOBS={"A":"R031-SE-F03-ARM_HAND-A-A01","B":"R031-SE-F03-ARM_HAND-B-A01"}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def mapped(prior,receipt_name):
    path=BASE/"checks"/receipt_name
    if not path.exists():raise ValueError("Prior exact-call mapping unknown: "+prior)
    row=read(path)
    raw=BASE/"attempts"/JOBS[prior]/"raw.png"
    if (row.get("status")!="EXACT_CALL_MAPPED" or row.get("job_key")!=prior
        or row.get("actual_image_calls")!=1 or not raw.is_file() or row.get("raw_sha256")!=sha(raw)):
        raise ValueError("Prior exact-call mapping unknown or changed: "+prior)


def validate(key):
    if key not in JOBS:raise ValueError("Unknown job key")
    job=BASE/"attempts"/JOBS[key]
    proof_path=BASE/"contracts/preflight-v1.json";proof=read(proof_path)
    if proof["status"]!="MODEL_TRIAL_ALLOWED":raise ValueError("Trial not reviewed")
    if proof["job_ids"]!=JOBS or proof["budget"]!={"total_image_calls":2,"per_job":1,"automatic_retry":0}:
        raise ValueError("Wrong reviewed jobs or call budget")
    hold=read(APP/"runtime/generation-hold.json");allowance=hold["allowed_trial_jobs"][job.name]
    if (APP/allowance["preflight"]).resolve()!=proof_path.resolve() or allowance["preflight_sha256"]!=sha(proof_path):
        raise ValueError("Wrong preflight allowance")
    for row in proof["bound_files"]:
        path=(APP/row["path"]).resolve();path.relative_to(APP.resolve())
        if sha(path)!=row["sha256"]:raise ValueError("Reviewed bytes changed: "+row["path"])
    actor=read(APP/"actors.json")["luna"]
    if actor["session_id"]!=proof["session_id"] or actor["requested_model"]!=proof["requested_model"]:
        raise ValueError("Existing role identity changed")
    for name in ("dispatch.json","raw.png","gui-result.json"):
        if (job/name).exists():raise ValueError("Attempt already started; inspect same turn, never retry")
    packet,inputs=read(job/"tool-packet.json"),read(job/"inputs.json")
    if packet["prompt"]!=(job/"prompt.txt").read_text(encoding="utf-8") or packet["transparent_background"] is not True:
        raise ValueError("Actual packet differs from authored request")
    refs=[v["path"] for v in inputs["references"]]
    if packet["referenced_image_paths"]!=refs or len(refs)!=4:raise ValueError("Wrong ordered references")
    for row in inputs["references"]:
        path=Path(row["path"]).resolve();path.relative_to((BASE/"inputs").resolve())
        if sha(path)!=row["sha256"]:raise ValueError("Reference bytes changed")
    if key=="B":
        mapped("A","continue-B.json")
        exact=read(BASE/"checks/A-full-artifact-path.json")
        if exact["status"]!="EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED" or exact["raw_sha256"]!=sha(BASE/"attempts"/JOBS["A"]/"raw.png"):raise ValueError("Full A artifact path is not verified")
    return job,proof


def main():
    key=sys.argv[1];job,proof=validate(key)
    if "--dispatch" not in sys.argv[2:]:
        print(json.dumps({"status":"GUARD_PASS_NO_DISPATCH","job_key":key}));return
    envelope=read(job/"dispatch-message.json")
    if envelope["threadId"]!=proof["session_id"] or len(envelope["prompt"].encode())>1000:
        raise ValueError("Wrong recipient or oversized message")
    with (job/"dispatch.json").open("x",encoding="utf-8") as stream:
        json.dump({"state":"PREPARED_FOR_MCP_SEND","existing_session":proof["session_id"],"job_key":key,
            "envelope_sha256":sha(job/"dispatch-message.json"),"packet_sha256":sha(job/"tool-packet.json"),
            "requested_image_calls":1,"actual_image_calls":None,"automatic_retry":False},stream,indent=2);stream.write("\n")
    print(json.dumps(envelope))


if __name__=="__main__":main()
