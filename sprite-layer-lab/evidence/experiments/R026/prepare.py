"""Fresh generation-vs-in-place repaint task directive, identical four references."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import shutil
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R025"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    for name in ("inputs","contracts","checks","reviews","attempts","previews","layers","composites"):(BASE/name).mkdir(exist_ok=False)
    originals=[("01-A-target1024.png","01-RIGHT-target1024.png"),("02-material-only.png","02-material-only.png"),
        ("03-original-grip.png","03-original-grip.png"),("04-A-body1024.png","04-neutral-body-context1024.png")]
    for old,new in originals:
        shutil.copyfile(PARENT/"inputs"/old,BASE/"inputs"/new)
        assert sha(PARENT/"inputs"/old)==sha(BASE/"inputs"/new)
    parent=read(PARENT/"contracts/trial-v2.json")
    geometry=json.loads(json.dumps(parent["geometry"]))
    geometry["native_conversion"]="Both groups identical full-canvas pixel-center map: canonical=(native_index+0.5)*1024/raw_side-0.5; radius*=1024/raw_side; no output-bbox fit"
    contract={"id":"R026-TASK-DIRECTIVE-v1","status":"FROZEN_TRIAL","method_used":"0.21","action":"atk01","direction":"SE","frame":"F03",
        "hypothesis":"Changing only the primary task opening to in-place material repaint may reduce source projection errors while retaining complete plausible2D part",
        "groups":{"A":"Fresh Generate task control","E":"Fresh in-place material repaint task"},
        "changed_factor":"One contiguous opening task sentence only, generate vs in-place repaint retaining target landmark positions/projected lengths",
        "fixed":["four reference bytes and order","full1024 canvas and pose/camera","all other prompt characters including coordinates/hand/style/alpha restrictions",
            "completeRIGHTarm/hand/fullweapon grouping","same existing Luna persistent role","newcontrol A","one call per group","same geometry/uncertainty criteria"],
        "budgets":{"image_calls_per_group":1,"total_image_calls":2,"automatic_retries":0},"execution_order":["A","E"],
        "geometry":geometry,"coordinate_mapping":{"A":{"origin":[0,0],"side":1024},"E":{"origin":[0,0],"side":1024}},
        "criteria":parent["criteria"],"measurement_policy":parent["measurement_policy"],"raw_evaluation":parent["raw_evaluation"],
        "registration":"Native observations then fixed pixel-center conversion; sleeve-root translation diagnostic only when observable, root fit not validation; no rotation/mirror/output-fit/rescale/warp",
        "compositing":parent["compositing"],"stop":["one allotted call exhausted per group","tool unavailable or exact-call mapping unknown; inspect same turn without retry",
            "missing source endpoint or separately identifiable sleeve attachment prevents adoption","extra torso/head/shoulder armor/other hand in source",
            "clear wrong hand or hand identityUNKNOWN prevents adoption","would need returned-bbox scale, mirror or bone stretching","do not expand to64from n1pair"],
        "style_gate":"2D finished line/flat/cel art independently reviewed; geometric conformity alone cannot adopt blocky3D proxy finish",
        "unknown_policy":"All seven actual points requested; unobservable point xy/radius null. Dependent measures only UNKNOWN; no fabricated shoulder or wrist. Actual hand/axis review independent of prompt identity.",
        "ratio_policy":parent["ratio_policy"],"transport":parent["transport"],"same_executor_history":"Persistent role, expected pose visible, not blind or independent; no previous raw as reference",
        "implementation_limit":"Text instruction only; tool exposes no documented hard pixel-lock mode; no promise actual pixels stay locked",
        "owner_acceptance":"NOT_REVIEWED","backing_image_model":None,"recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    save(BASE/"contracts/trial-v1.json",contract)
    old_prompt=(PARENT/"attempts/R025-SE-F03-RIGHT-A-A01/prompt.txt").read_text(encoding="utf-8")
    core=old_prompt.split("\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n")[0]
    first="Generate exactly ONE square1024x1024 RGBA image with genuine transparent background."
    changed="Perform an IN-PLACE MATERIAL REPAINT of Reference1 to produce exactly ONE square1024x1024 RGBA image with genuine transparent background; retain its sleeve attachment, elbow bend, pommel, guard and blade-tip positions and each intervening projected segment length while replacing the block surface finish with the specified2D line art and colors."
    assert core.count(first)==1
    with (BASE/"contracts/control-core.txt").open("x",encoding="utf-8") as stream:stream.write(core)
    names=[new for _,new in originals]
    roles=["EDIT_TARGET_COMPLETE_RIGHT_WITH_OPTIONAL_GRAY_CONTEXT","MATERIAL_ONLY","RIGHT_GRIP_TOPOLOGY_NOT_CAMERA","SEPARATE_NEUTRAL_BODY_CONTEXT"]
    refs=[{"order":i+1,"role":role,"path":str(BASE/"inputs"/name),"sha256":sha(BASE/"inputs"/name)} for i,(role,name) in enumerate(zip(roles,names))]
    prompts={}
    for group in "AE":
        job=BASE/"attempts"/f"R026-SE-F03-RIGHT-{group}-A01";job.mkdir()
        text=core if group=="A" else core.replace(first,changed)
        prompt=text+"\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        with (job/"prompt.txt").open("xb") as stream:stream.write(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job.name,"group":group,"round":"R026","action":"atk01","direction":"SE","frame":"F03","role":"RIGHT_COMPLETE",
            "expected_canvas":[1024,1024],"references":refs,"contract_path":"evidence/experiments/R026/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
            "control_core_sha256":sha(BASE/"contracts/control-core.txt"),"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[r["path"] for r in refs],"transparent_background":True})
        prompts[group]=prompt
    assert prompts["E"].count(changed)==1 and prompts["E"].replace(changed,first)==prompts["A"]
    save(BASE/"checks/single-factor-report.json",{"id":"R026-EXACT-DIRECTIVE-DELTA","status":"PASS_INPUT_CONTROL_ONLY","control_sentence":first,"treatment_sentence":changed,
        "one_contiguous_replacement":True,"all_other_prompt_characters_identical":True,"ordered_reference_paths_identical":True,"four_reference_hashes":[r["sha256"] for r in refs],
        "coordinate_mapping_identical":contract["coordinate_mapping"]["A"]==contract["coordinate_mapping"]["E"],"image_calls":0,"no_hard_pixel_lock_claim":True})
    save(BASE/"inputs/source-receipt.json",{"id":"R026-SOURCES","base_commit":"b1fddc912643877b629d3ded2ac94d68b0348b9e","previous_goal_turn_classification":"PROGRESS: R023-R025 actual calls/source evidence, method improvements and L037/L038 committed/pushed; not full goal achieved",
        "source_files":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [APP/"METHOD.md",PARENT/"outcome.json",PARENT/"contracts/trial-v2.json",APP/"evidence/experiments/R016/feedback.json"]],
        "reference_sources":[{"path":(PARENT/"inputs"/old).relative_to(APP).as_posix(),"sha256":sha(PARENT/"inputs"/old)} for old,_ in originals],
        "requested_model":"gpt-6-luna","existing_session":"01a1ec7e-b958-7c41-a61c-63f19eba1669","backing_image_model":None,"image_calls":0})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R026-S01-TASK-DIRECTIVE","round_id":"R026","actor":"root","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze one contiguous task-opening change with identical four references","reason":"R025 fixed viewport failed; stop ROI tuning and isolate source-task wording",
        "inputs":["METHOD.md","evidence/experiments/R025/outcome.json","evidence/experiments/R016/feedback.json"],"outputs":["evidence/experiments/R026/contracts/trial-v1.json","evidence/experiments/R026/checks/single-factor-report.json"],
        "checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"status":"PREPARED_NO_CALL","changed_contiguous_sentences":1,"reference_changes":0,"image_calls":0}))


if __name__=="__main__":main()
