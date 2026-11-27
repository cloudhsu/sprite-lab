"""Two-call write-once guard with intentionally selected prior-art references."""
from pathlib import Path
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
JOBS={g:f"R036-SE-F03-CONTACT-{g}-A01" for g in "AB"}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text("utf-8"))


def validate(key):
    if key not in JOBS:raise ValueError("Unknown job")
    job=BASE/"attempts"/JOBS[key];proof_path=BASE/"contracts/preflight-v1.json";proof=read(proof_path)
    if proof["status"]!="MODEL_TRIAL_ALLOWED" or proof["job_ids"]!=JOBS or proof["budget"]!={"total_image_calls":2,"per_job":1,"automatic_retry":0}:raise ValueError("Wrong reviewed job/budget")
    hold=read(APP/"runtime/generation-hold.json");allowance=hold["allowed_trial_jobs"].get(job.name)
    if not hold["active"] or not allowance or allowance["preflight_sha256"]!=sha(proof_path) or (APP/allowance["preflight"]).resolve()!=proof_path.resolve():raise ValueError("No matching bounded hold allowance")
    for item in proof["bound_files"]:
        path=(APP/item["path"]).resolve();path.relative_to(APP.resolve())
        if sha(path)!=item["sha256"]:raise ValueError("Reviewed bytes changed: "+item["path"])
    actor=read(APP/"actors.json")["luna"]
    if actor["session_id"]!=proof["session_id"] or actor["requested_model"]!=proof["requested_model"]:raise ValueError("Existing role identity changed")
    for name in ["dispatch.json","raw.png","gui-result.json"]:
        if (job/name).exists():raise ValueError("Already started; inspect same turn, never retry")
    packet=read(job/"tool-packet.json");inputs=read(job/"inputs.json")
    if packet["prompt"]!=(job/"prompt.txt").read_text("utf-8") or packet["transparent_background"] is not True:raise ValueError("Wrong actual packet")
    refs=[r["path"] for r in inputs["references"]]
    if packet["referenced_image_paths"]!=refs or len(refs)!=4:raise ValueError("Wrong ordered refs")
    for row in inputs["references"]:
        path=Path(row["path"]).resolve();path.relative_to((BASE/"inputs").resolve())
        if sha(path)!=row["sha256"]:raise ValueError("Reference changed")
    if key=="B":
        receipt=BASE/"checks/continue-B.json";exact=BASE/"checks/A-full-artifact-path.json"
        if not receipt.exists() or not exact.exists():raise ValueError("Prior exact-call mapping unknown")
        previous=read(receipt);mapped=read(exact);raw=BASE/"attempts"/JOBS["A"]/"raw.png"
        if previous.get("status")!="EXACT_CALL_MAPPED" or previous.get("actual_image_calls")!=1 or not raw.exists() or previous.get("raw_sha256")!=sha(raw):raise ValueError("Prior exact-call mapping unknown")
        if mapped.get("status")!="EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED" or mapped.get("raw_sha256")!=sha(raw):raise ValueError("Full artifact path unknown")
    return job,proof


def main():
    key=sys.argv[1];job,proof=validate(key)
    if "--dispatch" not in sys.argv[2:]:
        print(json.dumps({"status":"GUARD_PASS_NO_DISPATCH","job_key":key}));return
    envelope=read(job/"dispatch-message.json")
    if envelope["threadId"]!=proof["session_id"] or len(envelope["prompt"].encode())>1000:raise ValueError("Wrong recipient/envelope")
    with (job/"dispatch.json").open("x",encoding="utf-8") as stream:
        json.dump({"state":"PREPARED_FOR_MCP_SEND","job_key":key,"existing_session":proof["session_id"],"envelope_sha256":sha(job/"dispatch-message.json"),"packet_sha256":sha(job/"tool-packet.json"),"requested_image_calls":1,"actual_image_calls":None,"automatic_retry":False},stream,indent=2);stream.write("\n")
    print(json.dumps(envelope))


if __name__=="__main__":main()
