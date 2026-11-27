"""Bind actual pre-call source-feature observations and exact two-job artifacts."""
from pathlib import Path
import hashlib
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text("utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    save(BASE/"reviews/astra-design-review.json",{"source":"Actual existing Astra R036 design and native-source review;root transcription",
        "status":"MAY_PREPARE_EXACT_PREFLIGHT_NOT_YET_ALLOWED_TO_CALL",
        "actual_refs_seen":["Aprimary","Bprimary","same-coordinateweapon","globalcontext","completeoriginalarm"],
        "scope":"Both arms see weapon in refs2/3, compare adding it to editable primary; n1each, sameSE/F03 only",
        "required_recipe_check":"InsideRGBA exactly matches fixed-downsampled candidate; outsideRGBA exactly oldbaseline, no candidate-alpha-as-mask",
        "still_unknown":["Internalgripaxis andfingerdepth","Oldarmproportion","Productionassemblypermission"]})
    points={
        "guard_screen_left":{"xy":[238,494],"uncertainty_radius_px":16,"feature_kind":"VISIBLE_GUARD_LONG_AXIS_ROUND_TIP","source_file":"02-weapon-window.png","evidence":"左下銀灰翼沿護手長軸向外至圓端封口；避開抗鋸齒色塊"},
        "guard_screen_right":{"xy":[686,307],"uncertainty_radius_px":17,"feature_kind":"VISIBLE_GUARD_LONG_AXIS_ROUND_TIP","source_file":"02-weapon-window.png","evidence":"右上銀灰翼長軸與完整圓端外輪廓交點；高光偏離長軸"},
        "pommel_center":{"xy":[570,821],"uncertainty_radius_px":15,"feature_kind":"VISIBLE_WHOLE_METAL_CAP_CENTER","source_file":"02-weapon-window.png","evidence":"整片獨立金屬端帽估中，含陰影與亮面"},
        "cuff_boundary_midpoint":{"xy":[466,653],"uncertainty_radius_px":17,"feature_kind":"VISIBLE_SKIN_CUFF_BOUNDARY_MIDPOINT","source_file":"01-A-hand-window.png","evidence":"皮膚接觸灰護腕上緣弧線中段，不取護腕另一平行深線"}}
    for p in points.values():p["source_sha256"]=sha(BASE/"inputs"/p["source_file"])
    save(BASE/"contracts/source-feature-anchors-v1.json",{"source":"Actual existing Astra unmarked source observations before calls;root transcription","canvas":[1024,1024],"coordinate_space":"INPUT_WINDOW_PIXEL_CENTER_INDEX","mapping":{"origin":[432,304],"side":96},"feature_points":points,"biological_joints":False,"prior_pose_seen":True,"blind_review":False})
    save(BASE/"contracts/diagnostic-recipe-v1.json",{"scope":"Local scene-window replacement, diagnostic only","baseline":"inputs/source-whole-hand-front1024.png","origin":[432,304],"side":96,"resampling":"PIL_NEAREST_FROM_ACTUAL_SQUARE_RAW","paste":"Unmasked four-channel replacement after fixedmapping; no alpha multiplier","inside_rgba_equals_resampled_window":True,"outside_rgba_equals_baseline":True,"no_bboxfit_translation_or_ring_restore":True,"no_body_or_final_sprite":True})
    files=[APP/"actors.json",APP/"METHOD.md",APP/"ART_BRIEF.md",BASE/"contracts/trial-v1.json",BASE/"contracts/common-core.txt",
        BASE/"contracts/source-feature-anchors-v1.json",BASE/"contracts/diagnostic-recipe-v1.json",BASE/"checks/input-window.json",BASE/"reviews/luna-health.json",
        BASE/"dispatch.py",BASE/"contact_core.py",BASE/"capture_call.py",BASE/"verify_exact_artifact.py",BASE.parent/"R031/measurement_core.py"]
    files += sorted((BASE/"inputs").iterdir())
    for group in "AB":files+=sorted((BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01").iterdir())
    assert all(p.is_file() for p in files)
    proof={"id":"R036-PREFLIGHT-CANDIDATE-v1","status":"PENDING_EXISTING_ASTRA_EXACT_REVIEW","session_id":"01a1ec7e-b958-7c41-a61c-63f19eba1669","requested_model":"gpt-6-luna","backing_image_model":None,
        "job_ids":{g:f"R036-SE-F03-CONTACT-{g}-A01" for g in "AB"},"budget":{"total_image_calls":2,"per_job":1,"automatic_retry":0},
        "bound_files":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in files],
        "external_test_source":{"path":"tests/test_r036_contact_window.py","sha256":sha(ROOT/"tests/test_r036_contact_window.py")},
        "selected_prior_model_sources_explicitly_allowed":True,"only_current_four_refs":True,"raw_alpha_and_canvas_unchanged":True}
    save(BASE/"contracts/preflight-candidate-v1.json",proof)
    print(json.dumps({"status":"EXACT_CANDIDATE_READY_NO_CALL","candidate_sha256":sha(BASE/"contracts/preflight-candidate-v1.json"),"bound_files":len(files)}))


if __name__=="__main__":main()
