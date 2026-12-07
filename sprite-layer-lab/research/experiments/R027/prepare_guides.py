"""Whole unoccluded part guides from the unchanged R004 mesh; never final art."""
from pathlib import Path
import hashlib
import importlib.util
import json
import shutil

import numpy as np
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R026"
MODEL=BASE.parent/"R004/variants/V05"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    for name in ("inputs","contracts","checks","reviews","attempts","previews","layers","composites"):(BASE/name).mkdir(exist_ok=False)
    renderer=BASE.parent/"R004/pose3d_renderer.py"
    spec=importlib.util.spec_from_file_location("r027_frozen_renderer",renderer);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    camera=read(MODEL/"projection/camera.json");meshes=read(MODEL/"model/F03-mesh.json")["parts"]
    size=camera["cell"][0];yaw=camera["views"]["SE"]
    project=lambda xyz:module.camera_project(xyz,yaw,camera["pitch_degrees"])
    render=lambda selected:module.render_triangles(selected,project,size,camera["scale_px_per_unit"],camera["origin"])
    full_items=[m for m in meshes if m["id"] in (11,12,13,14,15,16)]
    arm_items=[m for m in meshes if m["id"] in (11,12,13)]
    weapon_items=[m for m in meshes if m["id"] in (14,15,16)]
    full,fd,fids=render(full_items);arm,ad,aids=render(arm_items);weapon,wd,wids=render(weapon_items)
    rebuilt=arm.copy();take=(weapon[:,:,3]>0)&(wd>ad+1e-10);rebuilt[take]=weapon[take]
    assert np.array_equal(rebuilt,full),"Per-pixel depth recombination must equal original mesh group"
    original=np.array(Image.open(MODEL/"renders/SE/F03/complete-right-arm-sword.png").convert("RGBA"))
    assert np.array_equal(original,full),"Frozen guide changed"
    scale_image=lambda a:Image.fromarray(a).resize((1024,1024),Image.Resampling.NEAREST)
    assert np.array_equal(np.array(scale_image(full)),np.array(Image.open(PARENT/"inputs/01-RIGHT-target1024.png").convert("RGBA")))
    names=[("01-FULL-target1024.png",full),("01-ARM_HAND-target1024.png",arm),("01-WEAPON-target1024.png",weapon)]
    for name,array in names:scale_image(array).save(BASE/"inputs"/name)
    hidden=(weapon[:,:,3]>0)&(arm[:,:,3]>0)&(ad>=wd-1e-10)
    hidden_hand=hidden&(aids==13)
    for name,mask in [("ARM_HAND-alpha1024.png",arm[:,:,3]>0),("WEAPON-alpha1024.png",weapon[:,:,3]>0),("WEAPON-hidden-by-armhand1024.png",hidden),("WEAPON-hidden-by-handproxy1024.png",hidden_hand)]:
        scale_image((mask*255).astype("uint8")).save(BASE/"inputs"/name)
    for old,new in [("02-material-only.png","02-material-only.png"),("03-original-grip.png","03-original-grip.png"),("04-neutral-body-context1024.png","04-neutral-body-context1024.png")]:
        shutil.copyfile(PARENT/"inputs"/old,BASE/"inputs"/new)
        assert sha(PARENT/"inputs"/old)==sha(BASE/"inputs"/new)
    original_grip=Image.open(BASE/"inputs/03-original-grip.png").convert("RGBA")
    # Disconnected finish samples only; no full hand sent to WEAPON.
    crops=[("guard",(30,8,430,73),(20,10)),("pommel",(169,479,278,549),(175,100))]
    style=Image.new("RGBA",(460,185),(0,0,0,0));crop_records=[]
    for name,box,xy in crops:
        sample=original_grip.crop(box)
        sample.save(BASE/"inputs"/("03-weapon-"+name+"-crop.png"))
        style.paste(sample,xy)
        crop_records.append({"part":name,"source_xyxy_exclusive":list(box),"paste_xy":list(xy),"sample_size":list(sample.size),"rescale":False,"crop_sha256":sha(BASE/"inputs"/("03-weapon-"+name+"-crop.png"))})
    style.save(BASE/"inputs/03-weapon-finish-swatches.png")
    save(BASE/"checks/weapon-reference-routing.json",{"status":"PREPARED_PENDING_NO_SKIN_VISUAL_REVIEW","source":"inputs/03-original-grip.png","source_sha256":sha(BASE/"inputs/03-original-grip.png"),
        "crops":crop_records,"board_canvas":[460,185],"board_sha256":sha(BASE/"inputs/03-weapon-finish-swatches.png"),"routing":"FULL/ARM_HAND original full grip;WEAPON only disconnected metal finish swatches, no hand topology reference",
        "limits":"Source grouping plus part-specific reference routing policy; not pure layer-count causality; swatches not pose/size/length guides"})
    report={"id":"R027-FULL-MESH-GUIDE-CHECK","status":"PASS_GUIDE_ONLY","frame":"SE/F03","mesh_sha256":sha(MODEL/"model/F03-mesh.json"),"camera_sha256":sha(MODEL/"projection/camera.json"),"renderer_sha256":sha(renderer),
        "mesh_camera_unchanged":True,"native512_to1024":"2x NEAREST, same origin and camera, not per-part bbox recenter","part_ids":{"ARM_HAND":[11,12,13],"WEAPON":[14,15,16]},
        "whole_parts_independently_rendered":True,"visible_id_crop_used":False,"recombined_depth_pixels_equal_full":True,"full_target_equal_R026":True,
        "alpha_pixels1024":{"FULL":int(np.count_nonzero(full[:,:,3]))*4,"ARM_HAND":int(np.count_nonzero(arm[:,:,3]))*4,"WEAPON":int(np.count_nonzero(weapon[:,:,3]))*4},
        "weapon_pixels_hidden_by_armhand1024":int(hidden.sum())*4,"weapon_pixels_hidden_by_handproxy1024":int(hidden_hand.sum())*4,
        "limits":"Guide geometry only; proxy13 has no finger anatomy and model has no separate pommel decorationID; no handedness/contact/bone certification",
        "sources":[{"path":p.relative_to(APP).as_posix(),"sha256":sha(p)} for p in [MODEL/"model/F03-mesh.json",MODEL/"projection/camera.json",renderer,PARENT/"inputs/01-RIGHT-target1024.png"]]}
    save(BASE/"checks/guide-render-report.json",report)
    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",19)
    board=Image.new("RGBA",(1536,620),"#eef2ef");draw=ImageDraw.Draw(board)
    for i,(name,a) in enumerate(names):
        bg=Image.new("RGBA",(512,512),"#007f7f");bg.alpha_composite(Image.fromarray(a));board.alpha_composite(bg,(i*512,50));draw.text((i*512+12,15),name,font=font,fill="#203e43")
    draw.text((12,580),"同mesh／相機／畫布；完整部件各自渲出，非可見ID裁切；全為導引，尚非AI人物。",font=font,fill="#203e43")
    board.save(BASE/"previews/actual-source-group-guides.png")
    print(json.dumps({"status":"GUIDES_PREPARED_NO_MODEL_CALL","alpha":report["alpha_pixels1024"],"preserved_hidden_weapon_pixels":report["weapon_pixels_hidden_by_armhand1024"]}))


if __name__=="__main__":main()
