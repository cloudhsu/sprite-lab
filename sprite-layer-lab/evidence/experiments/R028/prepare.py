"""Prepare a controlled explicit-endcap guide pair; no generator invocation."""
from pathlib import Path
from datetime import datetime,timezone
import copy
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R027"
MODEL=BASE.parent/"R004/variants/V05"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def cap_mesh(center,axis):
    axis=np.asarray(axis);center=np.asarray(center)
    u=np.cross(axis,[0,1,0]);u/=np.linalg.norm(u);v=np.cross(axis,u)
    n=12;radius=.035;half_length=.014;vertices=[];faces=[]
    a,b=center-axis*half_length,center+axis*half_length
    for point in (a,b):
        for k in range(n):
            vertices.append((point+radius*(np.cos(2*np.pi*k/n)*u+np.sin(2*np.pi*k/n)*v)).tolist())
    vertices.extend([a.tolist(),b.tolist()])
    for k in range(n):
        q=(k+1)%n;faces.extend([[k,q,k+n],[q,q+n,k+n],[2*n,q,k],[2*n+1,k+n,q+n]])
    return {"id":17,"name":"EXPLICIT_POMMEL_CAP","group":"RIGHT_ARM_SWORD","vertices":vertices,"faces":faces,"color":[160,166,178]}


def main():
    for n in ("inputs","contracts","checks","reviews","attempts","previews","layers","composites"):(BASE/n).mkdir(exist_ok=False)
    rig=next(f for f in read(MODEL/"model/rig-v5.json")["frames"] if f["frame"]=="F03")
    camera=read(MODEL/"projection/camera.json")
    parts=[m for m in read(MODEL/"model/F03-mesh.json")["parts"] if m["id"] in (14,15,16)]
    cap=cap_mesh(rig["joints"]["pommel"],rig["blade_axis"])
    save(BASE/"inputs/WEAPON-A-mesh.json",{"frame":"F03","parts":parts})
    save(BASE/"inputs/WEAPON-B-mesh.json",{"frame":"F03","parts":parts+[cap]})
    renderer=BASE.parent/"R004/pose3d_renderer.py"
    spec=importlib.util.spec_from_file_location("r028_frozen_renderer",renderer);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    project=lambda xyz:module.camera_project(xyz,camera["views"]["SE"],camera["pitch_degrees"])
    render=lambda selected:module.render_triangles(selected,project,camera["cell"][0],camera["scale_px_per_unit"],camera["origin"])
    a,_,_=render(parts);b,_,_=render(parts+[cap]);cap_rgba,_,_=render([cap])
    to1024=lambda array:Image.fromarray(array).resize((1024,1024),Image.Resampling.NEAREST)
    old=PARENT/"inputs/01-WEAPON-target1024.png"
    assert np.array_equal(np.asarray(to1024(a)),np.asarray(Image.open(old).convert("RGBA")))
    shutil.copyfile(old,BASE/"inputs/01-A-target1024.png")
    to1024(b).save(BASE/"inputs/01-B-target1024.png")
    changed=np.any(a!=b,axis=2);assert changed.any() and not np.any(changed&(cap_rgba[:,:,3]==0))
    to1024(changed.astype("uint8")*255).save(BASE/"inputs/guide-pixel-difference-mask1024.png")
    to1024(cap_rgba).save(BASE/"inputs/explicit-cap-only1024.png")
    for name in ["02-material-only.png","03-weapon-finish-swatches.png","04-neutral-body-context1024.png"]:
        shutil.copyfile(PARENT/"inputs"/name,BASE/"inputs"/name)
        assert sha(PARENT/"inputs"/name)==sha(BASE/"inputs"/name)
    geometry=copy.deepcopy(read(PARENT/"contracts/trial-v1.json")["geometry"])
    geometry["actual_image_observations"]="NOT_RUN_PRECALL"
    contract={"id":"R028-EXPLICIT-ENDCAP-GUIDE-v1","status":"FROZEN_TRIAL","method_used":"0.22","action":"atk01","direction":"SE","frame":"F03",
        "hypothesis":"A visible metal cap centered on unchanged jPommel may reduce endcap extension beyond the intended grip endpoint",
        "groups":{"A":"Fresh control: original complete sword guide, no independent cap mesh","B":"Fresh treatment: same guide plus local gray cap centered on original jPommel"},
        "changed_factor":"Reference1 local visible endcap geometry, color and silhouette; no claim of isolating color from shape",
        "fixed":["unchanged original grip/blade/guard meshes and shared camera","same pommel center, guard, tip, axis and center-to-guard distance",
            "same full1024canvas and fixed pixel-center map","same exact WEAPON prompt core","same references2/3/4 bytes and order","same persistent Luna role","fresh control","one call each, zero retry"],
        "cap":{"id":17,"world_center":rig["joints"]["pommel"],"axis":rig["blade_axis"],"radius":.035,"axial_half_length":.014,
            "color":[160,166,178],"tessellation":12,"semantics":"Cap center remains original jPommel; its new distal silhouette intentionally extends beyond old bare rod endpoint"},
        "budgets":{"total_image_calls":2,"image_calls_per_group":1,"automatic_retries":0},"execution_order":["A","B"],
        "geometry":geometry,"criteria":read(PARENT/"contracts/trial-v1.json")["criteria"],
        "coordinate_mapping":{g:{"origin":[0,0],"side":1024} for g in "AB"},
        "measurement_policy":"Observe native actual endcap CENTER, guard and tip with estimated radii; same pixel-center map and original thresholds. Also record leather/metal boundary separately when visible; no replacement of center by boundary. Derived grip is not contact or anatomical wrist.",
        "primary_endpoint":"pommel-center to guard projected length and pommel-center position; blade length/position and actual axis remain independent required checks",
        "source_scope":"Complete unoccluded rigid weapon, not character or arm. HandednessNOT_APPLICABLE_WEAPON. Same2Dfinish/completeness/no-extras review.",
        "stop":["Each job once spent","Ambiguous real call or artifact mapping: inspect same turn, never retry","Missing or uncertain necessary source point/scale/axis/style blocks adoption","No returned-bbox fitting, scale/rotation/mirror/warp/translation","No hand assembly or8direction expansion within this cap trial"],
        "history_limit":"Same persistent executor has seen previous failures; not blinded or independent; n1each cannot estimate general success rate",
        "model_info":{"requested_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},"owner_acceptance":"NOT_REVIEWED",
        "recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    save(BASE/"contracts/trial-v1.json",contract)
    core=(PARENT/"contracts/WEAPON-core.txt").read_text("utf-8")
    (BASE/"contracts/weapon-core.txt").write_bytes(core.encode())
    role_names=["EDIT_TARGET_COMPLETE_WEAPON","MATERIAL_ONLY","METAL_FINISH_SAMPLES_NOT_POSE","NEUTRAL_BODY_SCALE_ONLY"]
    for g in "AB":
        job=BASE/"attempts"/f"R028-SE-F03-WEAPON-{g}-A01";job.mkdir()
        names=[f"01-{g}-target1024.png","02-material-only.png","03-weapon-finish-swatches.png","04-neutral-body-context1024.png"]
        refs=[{"order":i+1,"role":role_names[i],"path":str(BASE/"inputs"/name),"sha256":sha(BASE/"inputs"/name)} for i,name in enumerate(names)]
        prompt=core+"\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        (job/"prompt.txt").write_bytes(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job.name,"round":"R028","group":g,"role":"WEAPON","expected_canvas":[1024,1024],"references":refs,
            "contract_path":"evidence/experiments/R028/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[r["path"] for r in refs],"transparent_background":True})
    # Only canonical target path differs in the reference listing; actual task core identical.
    pa=(BASE/"attempts/R028-SE-F03-WEAPON-A-A01/prompt.txt").read_text("utf-8")
    pb=(BASE/"attempts/R028-SE-F03-WEAPON-B-A01/prompt.txt").read_text("utf-8")
    assert pa.replace("01-A-target1024.png","01-B-target1024.png")==pb
    projected=np.asarray(project(np.asarray([rig["joints"][k] for k in ("pommel","guard","tip")]))[:,:2])
    pixel=projected*camera["scale_px_per_unit"]+np.asarray(camera["origin"])
    # Renderer flips vertical coordinates; record its true center in continuous canvas coords.
    pixel[:,1]=camera["origin"][1]-projected[:,1]*camera["scale_px_per_unit"]
    report={"id":"R028-GUIDE-DELTA","status":"PASS_GUIDE_ONLY","old_control_target_byte_equal":sha(old)==sha(BASE/"inputs/01-A-target1024.png"),
        "original_parts_equal_B_prefix":parts==(read(BASE/"inputs/WEAPON-B-mesh.json"))["parts"][:-1],"cap_center_world_unchanged":True,
        "changed_native512_pixels":int(changed.sum()),"changed_canonical1024_pixels":int(changed.sum())*4,"difference_confined_to_added_cap_projection":True,
        "unchanged_criteria":contract["criteria"],"changed_mask_sha256":sha(BASE/"inputs/guide-pixel-difference-mask1024.png"),
        "prompt_core_sha256":sha(BASE/"contracts/weapon-core.txt"),"same_prompt_except_primary_reference_path":True,
        "sources":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [MODEL/"model/rig-v5.json",MODEL/"model/F03-mesh.json",MODEL/"projection/camera.json",renderer,old]],
        "limits":"Guide only; local color and shape changed jointly; continuous projected center differs from discrete raster pixel center convention by halfpixel, no target recentering"}
    save(BASE/"checks/guide-delta.json",report)
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",18);board=Image.new("RGBA",(1110,750),"#eef2ef");draw=ImageDraw.Draw(board)
    for i,(label,img) in enumerate([( "A original guide",to1024(a)),("B explicit cap guide",to1024(b)),("Added cap pixels / difference",to1024(changed.astype("uint8")*255).convert("RGBA"))]):
        bg=Image.new("RGBA",(1024,1024),"#007f7f");bg.alpha_composite(img)
        board.alpha_composite(bg.crop((390,130,700,780)),(i*370+15,50));draw.text((i*370+15,15),label,font=font,fill="#203e43")
    draw.text((15,720),"Same full1024canvas; common display crop only. Cap CENTER remains original pommel target. No AI result.",font=font,fill="#203e43")
    board.save(BASE/"previews/actual-guide-cap-delta.png")
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=APP.parent).decode().strip()
    remote=subprocess.check_output(["git","ls-remote","origin","refs/heads/main"],cwd=APP.parent).decode().split()[0];assert head==remote
    save(BASE/"inputs/source-receipt.json",{"id":"R028-SOURCES","base_commit":head,"remote_main_equal":remote==head,
        "previous_goal_turn_classification":"PROGRESS: R026/R027 actual calls and frozen results, METHOD0.22 and reviewed L039 committed and pushed; full goal still incomplete",
        "priority":"Local guide endpoint semantics before new component sampling or8directions; old R027 FAIL unchanged",
        "source_files":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [APP/"METHOD.md",PARENT/"outcome.json",PARENT/"reviews/astra-WEAPON-observations.json",APP/"evidence/experiments/R016/feedback.json"]],
        "role_session":"01a1ec7e-b958-7c41-a61c-63f19eba1669","requested_model":"gpt-6-luna","backing_image_model":None,"image_calls":0})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R028-S01-CAP-GUIDE-DESIGN","round_id":"R028","actor":"root","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze original versus explicit endcap guide with unchanged pommel center","reason":"R027 blade close but hilt too long; missing cap geometry is a separate unproven hypothesis",
        "inputs":["METHOD.md","evidence/experiments/R027/outcome.json"],"outputs":["evidence/experiments/R028/contracts/trial-v1.json","evidence/experiments/R028/checks/guide-delta.json"],
        "checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"status":"PREPARED_NO_CALL","local_guide_pixels_changed1024":int(changed.sum())*4,"core_identical":True}))


if __name__=="__main__":main()
