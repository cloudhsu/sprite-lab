"""Fixed two-call context contrast for a continuous hand/grip contact window."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
PRIOR = BASE.parent / "R035"
SESSION = "01a1ec7e-b958-7c41-a61c-63f19eba1669"
JOBS = {g: f"R036-SE-F03-CONTACT-{g}-A01" for g in "AB"}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text("utf-8-sig"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    for name in ["inputs", "contracts", "attempts", "checks", "reviews", "previews"]:
        (BASE / name).mkdir(exist_ok=False)
    sources = [
        (PRIOR / "inputs/arm-raw.png", "source-arm-native.png"),
        (PRIOR / "inputs/weapon-raw.png", "source-weapon-native.png"),
        (PRIOR / "inputs/arm-canonical.png", "source-arm-canonical1024.png"),
        (PRIOR / "inputs/weapon-canonical.png", "source-weapon-canonical1024.png"),
        (PRIOR / "inputs/baseline-hand-front.png", "source-whole-hand-front1024.png"),
        (PRIOR / "outcome.json", "R035-outcome.snapshot.json"),
        (PRIOR / "checkpoints/C001/inventory.json", "R035-C001.snapshot.json"),
        (BASE.parent / "R031/reviews/astra-A-observations.json", "prior-arm-observations.json"),
        (BASE.parent / "R029/reviews/astra-B-observations.json", "prior-weapon-observations.json"),
        (APP / "METHOD.md", "METHOD-used.snapshot.md"), (APP / "ART_BRIEF.md", "ART_BRIEF-used.snapshot.md"),
        (APP / "runtime/generation-hold.json", "hold-before.json"), (APP / "actors.json", "actors.snapshot.json")]
    rows = []
    for src, name in sources:
        dst = BASE / "inputs" / name; shutil.copyfile(src, dst); assert sha(src)==sha(dst)
        rows.append({"source":src.relative_to(APP).as_posix(),"copy":dst.relative_to(APP).as_posix(),"sha256":sha(dst)})
    crop = (432,304,528,400); mapping = {"origin":[432,304],"side":96}
    arm = Image.open(BASE / "inputs/source-arm-canonical1024.png").convert("RGBA")
    weapon = Image.open(BASE / "inputs/source-weapon-canonical1024.png").convert("RGBA")
    baseline = Image.alpha_composite(weapon, arm)
    assert np.array_equal(np.asarray(baseline),np.asarray(Image.open(BASE / "inputs/source-whole-hand-front1024.png")))
    local = {"01-A-hand-window.png":arm.crop(crop),"01-B-contact-window.png":baseline.crop(crop),"02-weapon-window.png":weapon.crop(crop)}
    for name, im in local.items(): im.resize((1024,1024),Image.Resampling.NEAREST).save(BASE / "inputs" / name)
    a,b = [np.asarray(local[name]) for name in ["01-A-hand-window.png","01-B-contact-window.png"]]
    changed = np.any(a!=b,axis=2)
    edge = np.asarray(local["01-B-contact-window.png"])[:,:,3]>=128
    features = {"crop_half_open":list(crop),"request_canvas":[1024,1024],"coordinate_mapping":mapping,
        "whole_window_resampling":"NEAREST96to1024; same original scene scale, not per-part bboxfit",
        "context_difference_canonical_pixels":int(changed.sum()),
        "treatment_scope":"Adds co-located original weapon using ordinary source-over, including transmitted changes through existing fractionalalpha hand. Not a pure layer-count causal experiment.",
        "expected_edge_crossings":{"top":{"role":"blade_continues_outside_window","indices":np.flatnonzero(edge[0]).tolist()},
            "bottom":{"role":"forearm_continues_outside_window","indices":np.flatnonzero(edge[-1]).tolist()},
            "left":{"role":"no_foreground_expected","indices":np.flatnonzero(edge[:,0]).tolist()},
            "right":{"role":"no_foreground_expected","indices":np.flatnonzero(edge[:,-1]).tolist()}},
        "hand_guard_and_pommel_are_inside_window":True,"original_complete_parts_retained":True,"new_calls":0}
    assert not features["expected_edge_crossings"]["left"]["indices"] and not features["expected_edge_crossings"]["right"]["indices"]
    save(BASE / "checks/input-window.json",features)
    contract = {"id":"R036-CONTINUOUS-CONTACT-CONTEXT-v1","status":"FROZEN_TRIAL","method_used":"0.25","lab":"layer",
        "action":"atk01","direction":"SE","frame":"F03","job_ids":JOBS,
        "hypothesis":"Co-located original weapon context in the high-detail edit target may preserve visible continuous right-hand/grip interfaces better than an arm-only primary edit target.",
        "groups":{"A":"Primary edit target: same original arm/hand only; originalweapon shown in same-coordinate ref2 and globalref3",
                  "B":"Primary edit target: same original arm/hand with originalweapon under it; refs2/3/4 unchanged"},
        "changed_factor":"High-resolution primary edit-target context policy only. Literal task core and references2/3/4 identical; reference1path/content changes, with ordinary alpha-over effects documented.",
        "fixed":["Same SE/F03 original complete arm and sword","Same96window and inverse","Same reference2weaponwindow/reference3globalcontext/reference4completearm bytes and order","Same core prompt, style, criteria and existing Luna role","One call per group, A then B"],
        "fixed_inputs":rows,"window":features,"expected_requested_canvas":[1024,1024],
        "output_scope":"One continuous transparent contact-window source containing the whole right hand, wrist/short bracer and visible local parts of the original sword. This is intentionally a partial scene window: blade exits top and forearm exits bottom. Complete parent arm/sword remain untouched and archived; do not count it as a new full arm, full sword, character or animation.",
        "prior_model_art_as_input":"Intentionally selected previous 2D model sources are allowed as explicit references in this new image-edit trial; only the four submitted refs may be inspected, no unspecified older raws or generator history.",
        "reference_roles":["EDIT_TARGET_LOCAL_CONTEXT","SAME_COORDINATES_WEAPON_GEOMETRY_AND_FINISH","GLOBAL_REGISTRATION_CONTEXT_ONLY","ORIGINAL_COMPLETE_RIGHT_ARM_IDENTITY_AND_FINISH"],
        "criteria":{"position_tolerance_canonical_px":3,"native_to_canonical":"origin+(native_index+.5)*96/actual_raw_side-.5; radius*=96/actual_raw_side",
            "targets":"Bind independent pre-call source-image observations for visible guard-wing tips/pommel and cuff boundary in contracts/source-feature-anchors-v1.json. Native observed points, distinct from3D joints; null staysUNKNOWN.",
            "interval_decision":"For comparable point pairs, error upper/lower bounds include source+candidate native annotation radii in canonicalunits. upper<=3 supports alignment; lower>3 fails; overlapUNKNOWN. No anatomical bone-length PASS.",
            "visual":["AnatomicalRIGHT support, not a mirrored/left hand","Continuous visible fingers/thumb/palm, no core-polygon cuts","Plausible grip and natural wrist/cuff attachment","Guard/pommel/visible blade alignment with same immutable fullweapon","No duplicate hand/weapon, body, scene, trail or matte","Light/dark/teal alpha-edge review and expected crop exits"],
            "boundary_measurement":"Compare raw fixed-mapped topblade/bottomforearm entry runs to original; record differences, expected exits and left/right unexpected alpha. Mechanical ring stats alone do not certify seam continuity.",
            "permission":"All outputs remain research candidates. Old arm proportion/grasp-depth UNKNOWN and productionfalse flags stay unchanged; no automatic source adoption or character completion."},
        "diagnostic_composition":"After both calls mapped, optionally replace exactly this96x96window in a COPY of old whole-hand-front1024 using fixed NN inverse, no bboxfit/translation/feathering/ring restoration. Retain complete parent sources, all generated pixels and recipe; clear old window before new alpha so no old fingers ghost through. This diagnostic may alter the visible local hilt; measure/reject changes rather than claim original sword visible pixels unchanged. Outside window must be byte-identical. No torso or formal sprite.",
        "budget":{"total_image_calls":2,"per_job":1,"automatic_retry":0},"execution_order":["A","B"],
        "selection":"Complete both scheduled calls before root/As output artwork selection or review; B waits for unique A turn/call, full output_hint path and exact artifact/raw byte identity, not an art score.",
        "hold":"Root may install only these exact reviewed hash-bound job allowances while global hold remains active. No replacement roles or services, no CLI fallback.",
        "stop":["No image call without reviewed exact packet/refs/function code/preflight","No automatic retry or uncertain-call resubmission; inspect same turn","No post-return viewport, target, tolerance or polygon tuning","Retain all failed/unknown raws at native resolution and alpha","No sourcefitting/mirroring/warping/weaponshortening or transparentRGB cleanup","No8direction expansion or production adoption from one local case"],
        "model_info":{"requested_role_model":"gpt-6-luna","session_id":SESSION,"provider_returned_model":None,"backing_image_model":None},
        "history_limit":"Persistent role/reviewer know previous case; not blind, n1each, not independent samples; backing model/seed unexposed.",
        "owner_acceptance":"NOT_REVIEWED","recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    save(BASE / "contracts/trial-v1.json",contract)
    core = """Anatomical RIGHT hand gripping the single sword, not a mirrored or left hand.
Edit one transparent 1024x1024 local scene window. Keep its camera, scale and on-canvas registration. Reference1 is the editable hand/wrist target; reference2 shows the ORIGINAL sword in exactly the same local coordinates, including any pixels absent in reference1. Reference3 is global placement context only; reference4 is the complete original right arm for identity and finish, not a request to fit that full arm inside this window.
Make one coherent hand-and-visible-hilt contact region: natural continuous curved fingers, thumb and palm around the original grip, attached to the original gray wrist/bracer. Preserve readable thumb/finger overlap and continuous finger contours. Do not split finger interiors into skin islands or dark cuts. Retain the original guard wings, pommel and visible blade/hilt geometry and their image positions from reference2. Show only the physically visible sword portions at the fingers; do not draw hidden sword through the skin.
This is a fixed crop, not a full-character or full-sword image: the SAME blade continues through the top edge and the SAME forearm through the bottom edge at their original positions. The whole hand, guard and pommel fit inside; keep them intact. Do not recenter, enlarge, rotate, mirror or shorten parts. Do not add a body, another hand, weapon, effect, scene or background. Match the original navy sleeve, gray bracer, warm skin, crisp2D ink and flat cel shading. Output only this one transparent local-window PNG; genuine alpha, no caption or guides."""
    (BASE / "contracts/common-core.txt").write_bytes(core.encode())
    for group in "AB":
        job = BASE / "attempts" / JOBS[group];job.mkdir()
        refs = [
            BASE/"inputs"/f"01-{group}-{'hand' if group=='A' else 'contact'}-window.png",
            BASE/"inputs/02-weapon-window.png",BASE/"inputs/source-whole-hand-front1024.png",BASE/"inputs/source-arm-native.png"]
        reference_rows=[{"order":i+1,"role":contract["reference_roles"][i],"path":str(p),"sha256":sha(p)} for i,p in enumerate(refs)]
        prompt=core+"\n\nINPUT REFERENCES (in this order; inspect only these four current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in reference_rows)
        (job/"prompt.txt").write_bytes(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job.name,"group":group,"round":"R036","role":"CONTINUOUS_CONTACT_WINDOW",
            "references":reference_rows,"contract_path":"evidence/experiments/R036/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
            "coordinate_mapping":mapping,"expected_canvas":[1024,1024],"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[str(p) for p in refs],"transparent_background":True})
    board=Image.new("RGBA",(1600,610),"#edf2ef");draw=ImageDraw.Draw(board);font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",20)
    for i,(name,label) in enumerate([("01-A-hand-window.png","A：主底只有手；原劍另見ref2"),("01-B-contact-window.png","B：主底加同位原劍"),("02-weapon-window.png","兩組共用ref2：原位完整柄段")]):
        im=Image.open(BASE/"inputs"/name).convert("RGBA");bg=Image.new("RGBA",im.size,"#007f7f");bg.alpha_composite(im);board.alpha_composite(bg.resize((512,512),Image.Resampling.NEAREST),(i*530+15,50));draw.text((i*530+15,15),label,font=font,fill="#203e43")
    draw.text((15,575),"相同96視窗；刃從上緣、前臂從下緣延伸。這些是本次實際送入的2D底圖，尚無新產圖。",font=font,fill="#203e43")
    board.save(BASE/"previews/actual-input-windows.png")
    for name in ["capture_call.py","verify_exact_artifact.py"]:
        code=(BASE.parent/"R031"/name).read_text("utf-8").replace("R031","R036").replace("ARM_HAND","CONTACT")
        (BASE/name).write_bytes(code.encode())
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT).decode().strip()
    remote=subprocess.check_output(["git","ls-remote","origin","refs/heads/main"],cwd=ROOT).decode().split()[0]
    assert head==remote=="920bee1ead0e932caaa5804dca27340fee997203"
    save(BASE/"inputs/source-receipt.json",{"base_commit":head,"remote_main_equal":True,"sources":rows,
        "previous_turn_classification":"PROGRESS: R034 stopped under fixed gate;R035 control supported/rejected3partitions, method0.25, L0436cards,43posts,111tests26replay, frozen55/131files, commit/push/readback920bee1. Full objective incomplete.",
        "skill_basis":"Existing imagegen built-in +gameart/game2dart, same Luna/Astra, no sharedSkill edits",
        "new_calls":0,"tool_capability":"Root image_gen__imagegen exposed; existing Luna health check requested, no generation yet","backing_image_model":None})
    sys.path.insert(0,str(APP/"tools"))
    from record_workflow_step import record_event
    from build_stage_board import build
    record_event(APP,{"event_id":"R036-S01-CONTACT-CONTEXT-DESIGN","round_id":"R036","actor":"root","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"固定兩組96握持視窗上下文對照，預算各1call","reason":"前指核心拆分造成假接縫，改測連續手柄接觸生成；完整父來源與舊未知保留",
        "inputs":["METHOD.md","evidence/experiments/R035/outcome.json"],"outputs":["evidence/experiments/R036/contracts/trial-v1.json","evidence/experiments/R036/checks/input-window.json"],"checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0}]})
    data=build(APP);print(json.dumps({"status":"R036_PREPARED_NO_CALL","contract_sha256":sha(BASE/"contracts/trial-v1.json"),"jobs":JOBS,"runs":len(data["runs"]),"warnings":len(data["warnings"])}))


if __name__=="__main__":main()
