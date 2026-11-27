"""Grouping plus part-specific reference-routing policy, one FULL vs two split calls."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R026"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))
JOBS={"FULL":"R027-SE-F03-FULL-A01","ARM_HAND":"R027-SE-F03-ARM_HAND-B01","WEAPON":"R027-SE-F03-WEAPON-B01"}


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not list((BASE/"attempts").iterdir()),"One-time trial preparation"
    assert sha(BASE/"inputs/03-weapon-finish-swatches.png")=="10c9d0a14db98acc294d7afb820a2a327aa933355facea694da57680cb0bbf1d"
    save(BASE/"reviews/astra-guide-reference-review.json",{"status":"APPROVED_FOR_TRIAL_PREPARATION_ONLY","source":"Actual existing Astra source/guide review, root transcription",
        "finish_swatches_sha256":sha(BASE/"inputs/03-weapon-finish-swatches.png"),"swatches":"Both only graysteel/highlight/shadow/ink, no skin/fingers/web; cropped samples not target shape/positions/length",
        "wholemesh":"Independent parts depth-recombine exactlyFULL; preserves300weapon pixels hidden by armhand including212by handproxy",
        "measurement":"ARM_HAND no weapon endpoints: elbow-to-derivedweapon-grip not applicable per source, direct grasp-axis if not visibleUNKNOWN; no palm/guide substitution",
        "diagnostic":"Only after necessary source checks supported, zero-transform split composition; derived elbow-to-weapon-grip cross-source, contact/occlusion independently reviewed",
        "policy_attribution":"Grouping plus part-specific reference routing, not layer-count-only causality","model_calls":0})
    parent=read(PARENT/"contracts/trial-v1.json")
    contract={"id":"R027-GROUPING-REFERENCE-POLICY-v1","status":"FROZEN_TRIAL","method_used":"0.21","action":"atk01","direction":"SE","frame":"F03",
        "hypothesis":"Separating rigid sword from continuous arm/hand may constrain weapon proportions with part-specific finish reference while avoiding new wrist seam",
        "groups":{"A":{"policy":"FULL arm+hand+sword together","jobs":["FULL"],"call_budget":1},"B":{"policy":"Continuous arm+hand and complete rigid sword separately, relevant ref3 routed by part","jobs":["ARM_HAND","WEAPON"],"call_budget":2}},
        "job_ids":JOBS,"changed_factor":"Production policy package: source grouping, corresponding target membership/task output scope and part-specific ref3 routing",
        "fixed":["same underlying F03mesh/camera and full1024canvas","same world phase and canonical geometry/criteria","same in-place repaint task semantics",
            "same material2 and neutral body4 bytes","FULL/ARM_HAND same original grip ref3","complete unoccluded source retention","same existing Luna","no returned-bbox fit"],
        "reference_routing":{"FULL":"Original full grip ref3, same asR026E","ARM_HAND":"Original full grip ref3 for thumb/finger topology, not its weapon or camera","WEAPON":"Only no-skin guard/pommel finish swatches from that same original ref3; no complete hand close-up"},
        "coupled_factors":"This is not a pure layer-count intervention; prompt output scope and relevant reference content necessarily differ. Compare practical two policies and actual1vs2call cost only.",
        "budgets":{"total_image_calls":3,"per_job":1,"automatic_retries":0},"execution_order":["FULL","ARM_HAND","WEAPON"],
        "primary_denominator":"Two source-group candidates, not three independent images or final character frames",
        "geometry":parent["geometry"],"coordinate_mapping":{k:{"origin":[0,0],"side":1024} for k in JOBS},"criteria":parent["criteria"],
        "measurement_policy":{"native":"Observe untouched native raw, fixed pixel-center full-canvas conversion to1024; estimated point radii, not statistical intervals",
            "FULL":"Sleeve_root/elbow/wrist_mouth/palm_center/pommel/guard/tip; grip axis derived from actual guard/pommel, not anatomical wrist",
            "ARM_HAND":"Sleeve_root/elbow/wrist_mouth/palm_center/handedness/visible finger grasp. No pommel/guard in this source; elbow_to_weapon_grip is NOT_APPLICABLE_SINGLE_SOURCE. Optional directly visible grasp-axis observation separate; unobservableUNKNOWN, never fill from palm or guide.",
            "WEAPON":"Pommel/guard/tip, unoccluded hilt/blade extents and actual axis; arm/hand checksNOT_APPLICABLE, not wrong/unknownhand counts",
            "group_B":"If necessary source geometry/style/hand checks supported, diagnostic zero-transform composite. Only here derive grip from actualWEAPON endpoints and measure ARM_HAND elbow to that point as CROSS_SOURCE_DERIVED; then separately review actual grasp/skin occlusion.",
            "unknown":"Unobservable xy/radius null; inapplicability and unknown distinct; no anatomical wrist target or3D reachability certificate"},
        "source_gates":{"FULL":"Original complete component/length/hand/style checks","ARM_HAND":"Continuous fullarmhand, independently locatable root/elbow, 2D finish, supportedRIGHT and actual grasp posture; scale failure or unwanted weapon prevents adoption",
            "WEAPON":"Full blade/hilt/endcap, no hand/body, lengths and axis reviewed; no visible-ID missing shaft or proxy facets"},
        "diagnostic_assembly":{"transform":"Identity on shared full canvas, no translation/scale/mirror/rotation/warp, not fit sword into fist",
            "allowed":"Only after source necessary items supported, use observed palm-back/weapon/finger-front masks when required; masks from actual2D pixels, not proxy13silhouette",
            "retain":"Original RGBA, all masks, source coordinates, pixel read recipe and alpha composite output; diagnostic source-group image is not final character",
            "reject":"Finger gap through shaft, floating palm, ambiguous contact/hand/occlusion, invented source attachment or required sword movement/finger stretch; do not count UNKNOWN asPASS"},
        "formal_character":"Only after source-group checks may use unchanged baseline body/left/feet/shoulder armor in clean transparent canvas, guide RGB never final; not part of current calls",
        "stop":["Each job1call spent, zero retries","Unknown actual-call mapping stops next dispatch; inspect same turn, never resend","Clear wrong/missing/extra source part or failed scale stops its adoption","Unknown hand/contact/occlusion stops adoption","No adaptive crop/prompt/translation after returns","Do not expand to8directions from n1policy pair"],
        "same_executor_history":"Persistent role, expected pose/reference seen, not blinded/independent","model_info":{"requested_role_model":"gpt-6-luna","provider_returned_model":None,"backing_image_model":None},
        "owner_acceptance":"NOT_REVIEWED","recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    # Geometry schema uses exactly the same map as R026 for all three jobs.
    contract["geometry"]["native_conversion"]="All jobs fullcanvas: canonical=(native_index+0.5)*1024/raw_side-0.5; radius*=1024/raw_side; no bboxfit"
    save(BASE/"contracts/trial-v1.json",contract)
    full=(PARENT/"attempts/R026-SE-F03-RIGHT-E-A01/prompt.txt").read_text(encoding="utf-8").split("\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n")[0]
    arm="""Use case: precise2D game-sprite component generation from a fixed orthographic guide.
Perform an IN-PLACE MATERIAL REPAINT of Reference1 to produce exactly ONE square1024x1024 RGBA image with genuine transparent background; retain its sleeve attachment, elbow bend and gripping-hand placement and each intervening projected segment while replacing the block surface finish with crisp dark2D line art, flat colors and two-step cel shading.
Output ONLY the complete anatomical RIGHT upper arm from its shoulder attachment, elbow, gray forearm bracer and RIGHT hand in the target gripping posture. Keep the whole unoccluded arm/hand, including portions the final body would cover. Do not render any sword, grip rod, guard, pommel, blade, torso, head, other hand, shoulder armor, labels, panels, ground or effects. Keep the full hand surfaces; do not cut a guessed handle-shaped hole or paste an alignment rod into the artwork.
Reference1 is the complete arm/hand EDIT TARGET, not a suggested size. Preserve its blank canvas; never enlarge/recenter the part. Camera SE frontthreequarter, orthographic pitch30; phase grip above head. Darknavy fitted sleeve, curved gray bracer and natural skin; no blocky3D facets in final source.
Reference2 is material/line finish only, no pose or objects. Reference3 is anatomical RIGHT thumb opposition/finger wrap only, not its camera, wrist angle, scale or sword: render no weapon from that close-up. Reference4 is same-coordinate neutral body context only; do not render it. Keep a plausible closed grip aligned around the unrendered shaft axis without changing palm roll to show an open hand. Do not mirror the right hand.
On the1024square the shoulder attachment is near(451.03,466.59), elbow bend(449.17,417.07), guide grip-axis proxy(480.17,358.61). The future shaft axis goes between projected guard(475.54,341.07) and pommel(485.72,379.65); these are context points, no physical weapon in this output. The grip-axis proxy is NOT a biological wrist. Keep shoulder/elbow/actual wrist/palm naturally connected; no exact wrist-bone target is specified and no independent bone stretching.
Finish all source surfaces including the sleeve attachment. Clean anti-aliased alpha, consistent ink, no matte haze/white halo/magenta spill or printed references. Exactly one raw result; no cleaned second version. Do not use prior incorrect results as reference.
"""
    weapon="""Use case: precise2D game-sprite component generation from a fixed orthographic guide.
Perform an IN-PLACE MATERIAL REPAINT of Reference1 to produce exactly ONE square1024x1024 RGBA image with genuine transparent background; retain its pommel, guard and blade-tip positions and each intervening projected segment while replacing the block surface finish with crisp dark2D line art, flat colors and two-step cel shading.
Output ONLY one complete rigid straight sword: full handle, pommel/endcap, transverse guard and whole blade. Include the continuous grip section that a hand would normally hide. No hand/fingers/arm/bracer/body/head/armor, no labels/panels/ground/effects. Do not punch out a hand silhouette from the grip.
Reference1 is the complete sword EDIT TARGET and fixes the full1024canvas projection, pose, scale and silhouette. Preserve blank canvas, no object enlargement or independent recentering. Camera SE frontthreequarter, orthographic pitch30; same attack phase as the source guide. Dark leather grip, graysteel guard/pommel/blade, consistent dark ink; no debugblock facets or arrow symbol in the finished weapon.
Reference2 is material/line finish only. Reference3 contains TWO DISCONNECTED METAL FINISH SAMPLES cropped from the same approved grip reference: guard and pommel surfaces only, no hand. They are NOT a weapon layout, pose, size, length or shape target. Do not connect the sample layout or render a hand. Reference4 is same-coordinate neutral body context for scene scale only; render no part of it.
On the1024square guard center near(475.54,341.07), blade tip(428.03,161.02), pommel center(485.72,379.65). Preserve these projected extents; foreshortening is already in the guide. Pommel through grip and guard to tip is one straight rigid axis; the guard is transverse as projected, no blade/guard offset or bent shaft. Complete the hidden grip surface so it can later be placed behind the actual gripping hand.
Clean anti-aliased alpha and consistent ink, no matte haze/white halo/magenta spill or references printed into the asset. Exactly one raw result, no second cleaned image. Do not use any previous failed result as reference.
"""
    cores={"FULL":full,"ARM_HAND":arm,"WEAPON":weapon}
    full_roles=read(PARENT/"attempts/R026-SE-F03-RIGHT-E-A01/inputs.json")["references"]
    for key,job_id in JOBS.items():
        job=BASE/"attempts"/job_id;job.mkdir()
        refnames=[f"01-{key}-target1024.png","02-material-only.png","03-weapon-finish-swatches.png" if key=="WEAPON" else "03-original-grip.png","04-neutral-body-context1024.png"]
        roles=[r["role"] for r in full_roles]
        if key=="ARM_HAND":roles[0]="EDIT_TARGET_COMPLETE_RIGHT_ARM_HAND_NO_WEAPON"
        if key=="WEAPON":roles[0]="EDIT_TARGET_COMPLETE_RIGID_WEAPON";roles[2]="METAL_FINISH_SWATCHES_NOT_HAND_OR_GEOMETRY"
        refs=[{"order":i+1,"role":role,"path":str(BASE/"inputs"/name),"sha256":sha(BASE/"inputs"/name)} for i,(role,name) in enumerate(zip(roles,refnames))]
        with (BASE/"contracts"/(key+"-core.txt")).open("x",encoding="utf-8") as stream:stream.write(cores[key])
        prompt=cores[key]+"\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        with (job/"prompt.txt").open("xb") as stream:stream.write(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job_id,"job_key":key,"round":"R027","candidate_group":"A" if key=="FULL" else "B","action":"atk01","direction":"SE","frame":"F03",
            "role":key,"expected_canvas":[1024,1024],"references":refs,"contract_path":"evidence/experiments/R027/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
            "core_sha256":sha(BASE/"contracts"/(key+"-core.txt")),"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[r["path"] for r in refs],"transparent_background":True})
    save(BASE/"inputs/source-receipt.json",{"id":"R027-SOURCES","base_commit":"b1fddc912643877b629d3ded2ac94d68b0348b9e","parent_worktree":"R026 frozen C001 pinned by hashes, pending combined-stage commit",
        "sources":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [APP/"METHOD.md",PARENT/"outcome.json",PARENT/"checkpoints/C001/inventory.json",BASE/"checks/guide-render-report.json",BASE/"checks/weapon-reference-routing.json"]],
        "existing_session":"01a1ec7e-b958-7c41-a61c-63f19eba1669","requested_role_model":"gpt-6-luna","backing_image_model":None,"model_calls":0})
    sys.path.insert(0,str(APP/"tools"));from record_workflow_step import record_event
    record_event(APP,{"event_id":"R027-S01-GROUPING-POLICY","round_id":"R027","actor":"root+existing Astra","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze two source-group policies and part-specific reference routing,3calls maximum","reason":"R026 no usable full source; retain continuous armhand and separate rigid weapon without wrist seam",
        "inputs":["evidence/experiments/R026/outcome.json","evidence/experiments/R027/reviews/astra-guide-reference-review.json"],"outputs":["evidence/experiments/R027/contracts/trial-v1.json","evidence/experiments/R027/checks/guide-render-report.json","evidence/experiments/R027/checks/weapon-reference-routing.json"],
        "checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0},{"name":"guide_recomposition","verdict":"PASS"}]})
    print(json.dumps({"status":"TRIAL_PREPARED_NO_MODEL_CALL","groups":2,"jobs":3,"total_budget":3}))


if __name__=="__main__":main()
