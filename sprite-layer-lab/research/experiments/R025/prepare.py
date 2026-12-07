"""Predeclare a guide-only viewport and inverse map before fresh A/V image calls."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R024"
ROI=(144,128,848,832)
SIDE=704
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    for name in ("inputs","contracts","checks","reviews","attempts","previews","layers","composites"):(BASE/name).mkdir(exist_ok=False)
    originals=[("01-RIGHT-target1024.png","01-A-target1024.png"),("02-material-only.png","02-material-only.png"),
        ("03-A-original-grip.png","03-original-grip.png"),("04-neutral-body-context1024.png","04-A-body1024.png")]
    for old,new in originals:
        shutil.copyfile(PARENT/"inputs"/old,BASE/"inputs"/new)
        assert sha(PARENT/"inputs"/old)==sha(BASE/"inputs"/new)
    pixel_checks=[]
    for name,new in [("01-A-target1024.png","01-V-target1024.png"),("04-A-body1024.png","04-V-body1024.png")]:
        original=Image.open(BASE/"inputs"/name).convert("RGBA")
        assert original.size==(1024,1024)
        a=np.array(original);mask=np.zeros((1024,1024),dtype=bool);mask[ROI[1]:ROI[3],ROI[0]:ROI[2]]=True
        assert not np.any(a[:,:,3][~mask]),"Chosen viewport clips nontransparent guide"
        crop=original.crop(ROI)
        transformed=crop.resize((1024,1024),Image.Resampling.NEAREST)
        transformed.save(BASE/"inputs"/new)
        pixel_checks.append({"source":name,"source_sha256":sha(BASE/"inputs"/name),"alpha_bbox":list(original.getchannel("A").getbbox()),
            "outside_ROI_nonzero_alpha":int(np.count_nonzero(a[:,:,3][~mask])),"crop_nonzero_alpha":int(np.count_nonzero(np.array(crop)[:,:,3])),
            "output":new,"output_sha256":sha(BASE/"inputs"/new),"expected_resample_exact":np.array_equal(np.array(transformed),np.array(original.crop(ROI).resize((1024,1024),Image.Resampling.NEAREST)))})
    mapping={"id":"R025-GUIDE-ONLY-VIEWPORT", "selected_from":"Existing source guide alpha bounds only, before new raw; same ROI covers whole target and body",
        "canonical_canvas":[1024,1024],"request_canvas":[1024,1024],"ROI_xyxy_exclusive":list(ROI),"ROI_side":SIDE,
        "A":{"origin":[0,0],"side":1024},"V":{"origin":[144,128],"side":704},
        "forward_boundary_coordinates":"request=(canonical-origin)*1024/side",
        "native_inverse_boundary_coordinates":"canonical=origin+native*side/raw_side",
        "annotation_pixel_centers":"Observed integer index denotes pixel center; canonical=origin+(index+0.5)*side/raw_side-0.5",
        "point_uncertainty":"canonical_radius=native_radius*side/raw_side",
        "resampling":"Pillow NEAREST source704 to request1024; deterministic sampling of pixel centers, no bbox fit",
        "native_side_unknown_before_return":True,"read_new_raw_to_select_ROI":False,
        "limits":"Viewport occupancy and effective raster resolution jointly change; not pure attention or independent source anatomy",
        "pixel_checks":pixel_checks}
    save(BASE/"checks/viewport-input-report.json",mapping)
    parent=read(PARENT/"contracts/trial-v1.json")
    contract={"id":"R025-FIXED-VIEWPORT-v1","status":"FROZEN_TRIAL","method_used":"0.20","action":"atk01","direction":"SE","frame":"F03",
        "purpose":"Test predeclared guide-only viewport, retaining completeRIGHT grouping and full source content",
        "groups":{"A":"Fresh full1024canvas control","V":"Fresh704viewport enlarged to1024request; fixed inverse"},
        "changed_factor":"Common viewport/resampling of primary target and same-coordinate body context, including corresponding coordinate expressions only",
        "fixed":["canonical geometry and pose","all original nontransparent target/body content","material and full original grip bytes",
            "reference order","completeRIGHT grouping","semantic prompt excluding necessary mapped coordinate expressions","transparent output","same existing Luna","one call per group"],
        "budgets":{"image_calls_per_group":1,"total_image_calls":2,"automatic_retries":0},"execution_order":["A","V"],
        "geometry":parent["geometry"],"criteria":parent["criteria"],"measurement_policy":parent["measurement_policy"],
        "viewport":mapping,"normalization_policy":"Mark untouched native raw. Use pixel-center inverse for BOTH groups, same canonical1024 units; never infer multiplier/origin from output bbox or landmarks",
        "pixel_convention_change_from_R024":"R024 used x*1024/raw_side. R025 declares integer-center correction for both new groups before calls; maximum difference below0.5 canonical px; historical results not rewritten",
        "registration":"Translation-only diagnostic after raw lengths; sleeve-root fit not validation. No production fit/warp/rescale from returned geometry",
        "raw_evaluation":parent["raw_evaluation"],"compositing":parent["compositing"],"stop":parent["stop"]+["Viewport output clips any complete source endpoint"],
        "ratio_policy":parent["ratio_policy"],"transport":parent["transport"],"same_executor_history":"Persistent role, not blind/independent; newA required; previous failed raw not reference",
        "source_trial_adoption":"Source geometry necessary only; AI hand/axis/alpha review and owner acceptance separate; UNKNOWN never adoption pass",
        "owner_acceptance":"NOT_REVIEWED","backing_image_model":None,"recorded_at_utc":datetime.now(timezone.utc).isoformat()}
    save(BASE/"contracts/trial-v1.json",contract)
    core=(PARENT/"contracts/prompt-core.txt").read_text(encoding="utf-8")
    old="Right shoulder attachment is near(451.03,466.59), elbow bend(449.17,417.07), grip-axis reference(480.17,358.61), crossguard center(475.54,341.07), blade tip(428.03,161.02), pommel center(485.72,379.65) on the1024 square."
    assert core.count(old)==1
    template=core.replace(old,"__TARGET_COORDINATES__")
    with (BASE/"contracts/prompt-core-template.txt").open("x",encoding="utf-8") as stream:stream.write(template)
    coords=parent["geometry"]["target_points"]
    roles=["EDIT_TARGET_COMPLETE_RIGHT_WITH_OPTIONAL_GRAY_CONTEXT","MATERIAL_ONLY","RIGHT_GRIP_TOPOLOGY_NOT_CAMERA","SEPARATE_NEUTRAL_BODY_CONTEXT"]
    for group in "AV":
        space=mapping[group];origin,side=space["origin"],space["side"]
        mapped={k:[(v[i]-origin[i]+0.5)*1024/side-0.5 for i in range(2)] for k,v in coords.items()}
        xy=lambda key:"("+",".join(f"{v:.2f}" for v in mapped[key])+")"
        line="Right shoulder attachment is near"+xy("Rshoulder")+", elbow bend"+xy("Relbow")+", grip-axis reference"+xy("grip_axis_proxy")+", crossguard center"+xy("guard")+", blade tip"+xy("tip")+", pommel center"+xy("pommel")+" on the1024 square."
        group_core=template.replace("__TARGET_COORDINATES__",line)
        job=BASE/"attempts"/f"R025-SE-F03-RIGHT-{group}-A01";job.mkdir()
        names=[f"01-{group}-target1024.png","02-material-only.png","03-original-grip.png",f"04-{group}-body1024.png"]
        refs=[{"order":i+1,"role":role,"path":str(BASE/"inputs"/name),"sha256":sha(BASE/"inputs"/name)} for i,(role,name) in enumerate(zip(roles,names))]
        prompt=group_core+"\n\nINPUT REFERENCES (in this order; inspect only these current-call files):\n"+"\n".join(f"Image{x['order']} [{x['role']}]: {x['path']}" for x in refs)
        with (job/"prompt.txt").open("xb") as stream:stream.write(prompt.encode())
        save(job/"inputs.json",{"attempt_id":job.name,"group":group,"round":"R025","action":"atk01","direction":"SE","frame":"F03","role":"RIGHT_COMPLETE",
            "expected_canvas":[1024,1024],"references":refs,"contract_path":"evidence/experiments/R025/contracts/trial-v1.json","contract_sha256":sha(BASE/"contracts/trial-v1.json"),
            "common_prompt_template_sha256":sha(BASE/"contracts/prompt-core-template.txt"),"mapped_target_points":mapped,"transparent_background":True,"backing_image_model":None})
        save(job/"tool-packet.json",{"prompt":prompt,"referenced_image_paths":[r["path"] for r in refs],"transparent_background":True})
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",22)
    board=Image.new("RGBA",(1060,1140),"#eef2ef");draw=ImageDraw.Draw(board)
    for row,part in enumerate(["target","body"]):
        for col,g in enumerate("AV"):
            name=f"01-{g}-target1024.png" if part=="target" else f"04-{g}-body1024.png"
            im=Image.open(BASE/"inputs"/name).convert("RGBA").resize((500,500),Image.Resampling.NEAREST)
            bg=Image.new("RGBA",im.size,"#007f7f");bg.alpha_composite(im);board.alpha_composite(bg,(20+col*530,45+row*550))
            draw.text((20+col*530,10+row*550),g+"／"+part+"輸入，非成品",font=font,fill="#203e43")
    draw.text((20,1100),"V為固定導引704方窗；回圖不依bbox或錨點fit。",font=font,fill="#203e43")
    board.save(BASE/"previews/actual-input-viewports.png")
    save(BASE/"inputs/source-receipt.json",{"base_commit":"6d165da482c5363129af047e078bb01c53ec4b03",
        "source_files":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [APP/"METHOD.md",PARENT/"outcome.json",PARENT/"contracts/trial-v1.json"]],
        "requested_model":"gpt-6-luna","existing_session":"01a1ec7e-b958-7c41-a61c-63f19eba1669","backing_image_model":None,"image_calls":0})
    sys.path.insert(0,str(APP/"tools"))
    from record_workflow_step import record_event
    record_event(APP,{"event_id":"R025-S01-FIXED-VIEWPORT","round_id":"R025","actor":"root","action":"atk01","direction":"SE","frame":"F03","stage":"design","execution":"DONE","verdict":"REVIEW",
        "operation":"Freeze guide-only viewport and pixel-center inverse before fresh A/V","reason":"R024 reference reduction failed; keep source grouping, change viewport only",
        "inputs":["evidence/experiments/R024/outcome.json","METHOD.md"],"outputs":["evidence/experiments/R025/contracts/trial-v1.json","evidence/experiments/R025/checks/viewport-input-report.json","evidence/experiments/R025/previews/actual-input-viewports.png"],"checks":[{"name":"image_calls","verdict":"NOT_RUN","value":0}]})
    print(json.dumps({"status":"PREPARED_NO_CALL","viewport":list(ROI),"all_original_nontransparent_content_retained":True}))


if __name__=="__main__":main()
