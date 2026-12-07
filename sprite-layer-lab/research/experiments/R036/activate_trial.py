"""Install only reviewed bounded job allowances, preserving unrelated hold bytes."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    review=BASE/"reviews/astra-preflight.json";r=read(review)
    assert r["status"]=="EXACT_PACKETS_AND_GUARDS_APPROVED"
    candidate=BASE/"contracts/preflight-candidate-v2.json";proof=read(candidate)
    assert r["candidate_sha256"]==sha(candidate)
    assert read(BASE/"checks/preflight-unit-result.json")["exit_code"]==0
    test=proof["external_test_source"];assert sha(APP.parent/test["path"])==test["sha256"]
    for row in proof["bound_files"]:
        p=(APP/row["path"]).resolve();p.relative_to(APP.resolve());assert sha(p)==row["sha256"],row["path"]
    assert proof["budget"]=={"total_image_calls":2,"per_job":1,"automatic_retry":0}
    proof["id"]="R036-PREFLIGHT-v1";proof["status"]="MODEL_TRIAL_ALLOWED"
    proof["review"]=review.relative_to(APP).as_posix()
    proof["bound_files"].append({"path":proof["review"],"sha256":sha(review)})
    target=BASE/"contracts/preflight-v1.json";assert not target.exists()
    hold_path=APP/"runtime/generation-hold.json";before=hold_path.read_bytes();state=json.loads(before)
    assert before==(BASE/"inputs/hold-before.json").read_bytes()
    assert state["active"] and not any(j in state["allowed_trial_jobs"] or j in state["completed_trial_jobs"] for j in proof["job_ids"].values())
    assert before.count(b'"R031-SE-F03-ARM_HAND-B-A01"')==1
    save(target,proof)
    allowance={"preflight":target.relative_to(APP).as_posix(),"preflight_sha256":sha(target)}
    expected=json.loads(before);expected["allowed_trial_jobs"].update({job:allowance for job in proof["job_ids"].values()})
    parts=[]
    for job in proof["job_ids"].values():
        parts.append(('    "'+job+'": {\r\n      "preflight": "'+allowance["preflight"]+'",\r\n      "preflight_sha256": "'+allowance["preflight_sha256"]+'"\r\n    }').encode())
    anchor=b'\r\n  },\r\n  "note":';assert before.count(anchor)==1
    after=before.replace(anchor,b',\r\n'+b',\r\n'.join(parts)+anchor)
    assert json.loads(after)==expected
    with (BASE/"contracts/hold-before-R036.json").open("xb") as stream:stream.write(before)
    hold_path.write_bytes(after)
    with (BASE/"contracts/hold-active-R036.json").open("xb") as stream:stream.write(after)
    save(BASE/"checks/allowance-install.json",{"status":"BOUNDED_ALLOWANCES_INSTALLED","active":True,"jobs":proof["job_ids"],"preflight_sha256":sha(target),"unrelated_hold_bytes_preserved":True,"image_calls":0})
    spec=importlib.util.spec_from_file_location("r030_actual_guard",BASE/"dispatch.py");guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
    guard.validate("A")
    try:guard.validate("B")
    except ValueError as e:
        assert "Prior exact-call mapping unknown" in str(e);b_reason=str(e)
    else:raise AssertionError("B must wait for exact A artifact mapping")
    save(BASE/"checks/precall-actual-guards.json",{"status":"PASS","A":"GUARD_PASS_NO_DISPATCH","B":"BLOCKED_UNTIL_A_EXACT_MAP","B_reason":b_reason,"image_calls":0})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R036-S02-EXACT-PREFLIGHT","round_id":"R036","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"F03","stage":"guide","execution":"DONE","verdict":"PASS",
        "operation":"Bind reviewed viewport pair and two exact packets to bounded allowances","reason":"Guide, fixed inverse,standard unit tests and same-role exact transport reviewed before any image call",
        "inputs":["evidence/experiments/R036/reviews/astra-preflight.json"],"outputs":["evidence/experiments/R036/contracts/preflight-v1.json","evidence/experiments/R036/checks/precall-actual-guards.json"],
        "checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0},{"name":"hold_active","verdict":"PASS","value":True}]})
    from build_stage_board import build
    build(APP)
    print(json.dumps({"status":"PREFLIGHT_BOUND_NO_DISPATCH","preflight_sha256":sha(target),"files":len(proof["bound_files"])}))


if __name__=="__main__":main()
