"""Guide-only weapon viewport pair; every coordinate rule fixed before returns."""
from pathlib import Path
from datetime import datetime,timezone
import copy
import hashlib
import json
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R028"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8-sig"))
MAPPING={"A":{"origin":[0,0],"side":1024},"B":{"origin":[288,128],"side":352}}


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def request_point(point,mapping):
    return [(v+.5-o)*1024/mapping["side"]-.5 for v,o in zip(point,mapping["origin"])]


def main():
    for n in ("inputs","contracts","checks","reviews","attempts","previews","layers","composites"):(BASE/n).mkdir(exist_ok=False)
    source_weapon=PARENT/"inputs/01-B-target1024.png";source_body=PARENT/"inputs/04-neutral-body-context1024.png"
    weapon=Image.open(source_weapon).convert("RGBA");body=Image.open(source_body).convert("RGBA")
    count=lambda im:int(np.count_nonzero(np.asarray(im)[:,:,3]))
    candidates=[]
    for roi in [(320,128,608,416),(288,128,640,480),(288,128,672,512)]:
        candidates.append({"roi_xyxy_exclusive":list(roi),"side":roi[2]-roi[0],"weapon_alpha_pixels_retained":count(weapon.crop(roi)),
            "weapon_alpha_pixels_total":count(weapon),"body_alpha_pixels_retained":count(body.crop(roi)),"body_alpha_pixels_total":count(body)})
    roi=(288,128,640,480);assert count(weapon.crop(roi))==count(weapon)==2852
    save(BASE/"checks/guide-only-viewport-selection.json",{"status":"GUIDE_ONLY_PRECALL","source_weapon_sha256":sha(source_weapon),"source_body_sha256":sha(source_body),
        "candidates":candidates,"selected":list(roi),"selection_reason":"352 balances larger short-hilt presentation and more body context than288;384 leaves the weapon smaller. Exploratory judgment, not proven optimum.",
        "new_raw_files_read":False,"body_retention_fraction":count(body.crop(roi))/count(body),"body_is_complete_in_B":False,
        "coupled_changes":"Object occupancy, resampling and removal of body context all change; cannot attribute to pure resolution or attention"})
    for src,name in [(source_weapon,"01-A-target1024.png"),(source_body,"04-A-body1024.png")]:shutil.copyfile(src,BASE/"inputs"/name)
    for image,name in [(weapon,"01-B"),(body,"04-B")]:
        crop=image.crop(roi);crop.save(BASE/"inputs"/(name+"-native352.png"))
        crop.resize((1024,1024),Image.Resampling.NEAREST).save(BASE/"inputs"/(name+("-target1024.png" if name=="01-B" else "-body1024.png")))
    for name in ["02-material-only.png","03-weapon-finish-swatches.png"]:shutil.copyfile(PARENT/"inputs"/name,BASE/"inputs"/name)
    parent=read(PARENT/"contracts/trial-v1.json");geometry=copy.deepcopy(parent["geometry"])
    geometry["native_conversion"]="CANONICAL1024: origin+(native_index+0.5)*viewport_side/actual_raw_side-0.5; radial uncertainty*=viewport_side/actual_raw_side; no raw bbox fit"
    geometry["actual_image_observations"]="NOT_RUN_PRECALL"
    contract={"id":"R029-WEAPON-VIEWPORT-v1","status":"FROZEN_TRIAL","method_used":"0.22","action":"atk01","direction":"SE","frame":"F03",
        "hypothesis":"Guide-only close framing of the complete explicit-cap sword may improve short-hilt adherence and canonical point observability",
        "groups":{"A":"Fresh fullcanvas explicit-cap sword control","B":"Fresh fixed352viewport explicit-cap sword; neutral context cropped in same coordinates"},
        "changed_factor":"Framing policy: reference1+reference4 share a fixed crop/resample and prompt landmark coordinate conversion; reduced body context is explicit",
        "fixed":["same underlying complete explicit-cap weapon guide and camera","same world phase and canonical targets/criteria","refs2/3 bytes/path/order","same task wording except required image-space coordinates","existing Luna role","no prior raw as reference"],
        "coordinate_mapping":MAPPING,"requested_canvas":[1024,1024],"sampling":"PIL NEAREST352to1024; source guide has no new geometric detail, model internal reference preprocessingUNKNOWN",
        "coordinate_authority":{"canonical":"Original1024 full scene; target_points/projected_lengths and criteria remain canonical",
            "request_forward":"request=(canonical_index+0.5-origin)*1024/viewport_side-0.5",
            "native_inverse":"canonical=origin+(native_index+0.5)*viewport_side/raw_side-0.5",
            "uncertainty_inverse":"canonical_radius=native_radius*viewport_side/raw_side",
            "prompt_precision":"Coordinate triplets rounded2decimals in request units; full precision recorded separately; never infer scale from raw endpoints"},
        "geometry":geometry,"criteria":parent["criteria"],"observation_policy":"Same whole visible cap CENTER primary, guard and tip; guard-facing leather/metal seam secondary only; null if unobservable. Native annotated canvas must match actual raw file.",
        "scope":"Complete weapon source only. HandednessNOT_APPLICABLE. No hand assembly or final-character adoption in this two-call trial.",
        "budgets":{"total_image_calls":2,"per_job":1,"automatic_retry":0},"execution_order":["A","B"],
        "stop":["Each job once spent; zero retry","B waits for exact A artifact mapping; ambiguous mapping means inspect same turn","No missing blade/hilt endpoint or extra arm/hand/body permitted","Necessary geometry/axis/style unknown blocks adoption","No output bbox fit/scale/mirror/rotation/warp or post-return ROI tuning","No8direction expansion from this pair"],
        "history_limit":"Same persistent role knows previous poses, not blinded or independent; n1each is descriptive only; R028 cap is exploratory common input, not established default",
        "model_info":{"requested_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},"owner_acceptance":"NOT_REVIEWED","recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    save(BASE/"contracts/trial-v1.json",contract)
    original=(PARENT/"contracts/weapon-core.txt").read_text("utf-8")
    old="Reference4 is same-coordinate neutral body context for scene scale only; render no part of it."
    new="Reference4 is same-coordinate neutral body context for scene scale only and may be truncated by the fixed viewport; render no part of it. The input viewport is fixed in advance. Do not reconstruct or output its cropped-away body context."
    assert original.count(old)==1;common=original.replace(old,new)
    (BASE/"contracts/common-core.txt").write_bytes(common.encode())
    old_sentence="On the1024square guard center near(475.54,341.07), blade tip(428.03,161.02), pommel center(485.72,379.65)."
    assert common.count(old_sentence)==1
    prompt_targets={}
    for group,mapping in MAPPING.items():
        points={k:request_point(geometry["target_points"][k],mapping) for k in ("guard","tip","pommel")};prompt_targets[group]=points
        pair=lambda p:f"({p[0]:.2f},{p[1]:.2f})"
        sentence="On the1024square guard center near"+pair(points["guard"])+", blade tip"+pair(points["tip"])+", pommel center"+pair(points["pommel"])+"."
        core=common.replace(old_sentence,sentence)
        (BASE/"contracts"/(group+"-core.txt")).write_bytes(core.encode())
        job=BASE/"attempts"/f"R029-SE-F03-WEAPON-{group}-A01";job.mkdir()
        names=[f"01-{group}-target1024.png","02-material-only.png","03-weapon-finish-swatches.png",f"04-{group}-body1024.png"]
        roles=["COMPLETE_WEAPON_EDIT_TARGET","MATERIAL_ONLY","METAL_FINISH_SAMPLES_NOT_POSE","SAME_VIEWPORT_BODY_CONTEXT_MAY_BE_TRUNCATED"]
        refs=[{"order":i+1,"role":roles[i],"path":str(BASE/"inputs"/name),"sha256":sha(BASE/"inputs"/name)} for i,name in enumerate(names)]
        prompt=core+"\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        (job/"prompt.txt").write_bytes(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job.name,"round":"R029","group":group,"role":"WEAPON","expected_canvas":[1024,1024],"references":refs,
            "contract_path":"evidence/experiments/R029/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),"coordinate_mapping":mapping,"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[x["path"] for x in refs],"transparent_background":True})
    save(BASE/"checks/prompt-coordinate-conversion.json",{"status":"PRECALL_COORDINATE_AUTHORITY_FIXED","canonical_targets":{k:geometry["target_points"][k] for k in ["guard","tip","pommel"]},"request_targets":prompt_targets,
        "task_wording_equal_after_inverse_landmark_sentence_replacement":True,"required_coordinate_change_not_new_pose":True,"coordinate_mapping":MAPPING,
        "limits":"Ref1/4 framing and prompt coordinates necessarily change together; not a prompt-word or pure upsample attribution"})
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",18);board=Image.new("RGBA",(1120,1120),"#eef2ef");draw=ImageDraw.Draw(board)
    for row,(prefix,caption) in enumerate([("01","Actual target guide, not AI result"),("04","Actual gray context; B truncated")]):
        for col,group in enumerate("AB"):
            name=f"{prefix}-{group}-"+("target1024.png" if prefix=="01" else "body1024.png")
            im=Image.open(BASE/"inputs"/name).convert("RGBA");bg=Image.new("RGBA",im.size,"#007f7f");bg.alpha_composite(im)
            board.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(col*560+20,row*560+40));draw.text((col*560+20,row*560+10),group+" / "+caption,font=font,fill="#203e43")
    board.save(BASE/"previews/actual-guide-viewports.png")
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=APP.parent).decode().strip();remote=subprocess.check_output(["git","ls-remote","origin","refs/heads/main"],cwd=APP.parent).decode().split()[0];assert head==remote
    save(BASE/"inputs/source-receipt.json",{"id":"R029-SOURCES","base_commit":head,"remote_main_equal":True,
        "previous_goal_turn_classification":"PROGRESS: R028 two actual calls and evidence, source corrections/replays and149file frozen checkpoint committed/pushed; goal incomplete",
        "source_files":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [APP/"METHOD.md",PARENT/"outcome.json",PARENT/"contracts/trial-v1.json",PARENT/"inputs/WEAPON-B-mesh.json",source_weapon,source_body,APP/"evidence/experiments/R016/feedback.json"]],
        "priority":"Short-hilt geometry/observability on decomposed weapon before more component calls or8direction expansion","image_calls":0,"configured_role":"gpt-6-luna","backing_image_model":None})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R029-S01-VIEWPORT-DESIGN","round_id":"R029","actor":"root","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze guide-only352weapon framing and canonical inverse before either new source","reason":"R028 local cap improvement unresolved; improve short hilt presentation while retaining full weapon and disclosing reduced context",
        "inputs":["METHOD.md","evidence/experiments/R028/outcome.json"],"outputs":["evidence/experiments/R029/contracts/trial-v1.json","evidence/experiments/R029/checks/guide-only-viewport-selection.json"],
        "checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"status":"PREPARED_NO_CALL","ROI":list(roi),"whole_weapon_pixels_retained":count(weapon.crop(roi)),"body_retained":count(body.crop(roi)),"body_total":count(body)}))


if __name__=="__main__":main()
