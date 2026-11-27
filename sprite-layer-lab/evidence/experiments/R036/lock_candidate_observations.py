"""Actual unmarked native-image observations, recorded before numeric comparison."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json

BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    definitions=json.loads((BASE/"contracts/source-feature-anchors-v1.json").read_text("utf-8"))["feature_points"]
    coords={
        "A":{"guard_screen_left":([308,539],9,"完整左下圓端外墨線，沿翼身中線延伸"),
             "guard_screen_right":([818,321],10,"右翼外弧與中線交點，不取亮面"),
             "pommel_center":([684,1025],8,"完整金屬帽含下暗面估中"),
             "cuff_boundary_midpoint":([511,831],18,"小指底接灰護腕上弧；柄側較難分離")},
        "B":{"guard_screen_left":([287,604],10,"寬翼中線穿出左下端"),
             "guard_screen_right":([828,351],11,"較長圓弧與翼身中線交點"),
             "pommel_center":([694,1015],9,"含右下暗面的封閉整片帽形"),
             "cuff_boundary_midpoint":([531,825],20,"拳底接灰護腕可見弧中段；右側掌柄遮擋")}}
    prose={
        "A":{"hand":"掌側、帶甲面拇指由畫面右方彎入，四指從相對側依序屈回，支持RIGHT",
             "grip":"上下露柄、四指輪廓連續、拇指在握區前，未見柄穿指腹；下段柄較長",
             "wrist_status":"PARTIALLY_SUPPORTED","wrist":"拳底左側接護腕上弧，右腕掌被柄遮；完整腕走向未知",
             "boundary":"上刃兩側連續，有細小階差；窗底新增navy布及黑布緣，接窗外銀灰護臂，形成第二布邊，完整1024可見",
             "disposition":"FAIL_LOCAL_WINDOW_JOIN"},
        "B":{"hand":"拇指甲朝外，根接右側掌肉，橫壓食指側；四指有可辨屈指順序，支持RIGHT",
             "grip":"近側指遮護手下緣，拇指在前，下掌緣遮柄後柄再露出接帽；未見指腹被細縫畫開",
             "wrist_status":"SUPPORTED_VISIBLE_PORTION","wrist":"拳底接護腕上緣，前臂延至拳底；近柄掌根自然遮擋",
             "boundary":"上刃兩側接回，放大有細小階梯，完整圖未見斷刃或突寬；下緣灰明暗及兩側輪廓延續，無A額外navy帶",
             "disposition":"LOCAL_VISUAL_SUPPORT_PENDING_FEATURE_INTERVALS"}}
    for group in "AB":
        job=BASE/"attempts"/f"R036-SE-F03-CONTACT-{group}-A01";p=prose[group]
        points={key:{"xy":xy,"uncertainty_radius_px":r,"feature_kind":definitions[key]["feature_kind"],"evidence":evidence} for key,(xy,r,evidence) in coords[group].items()}
        row={"source":"Actual existing Astra unmarked native1254 and3background/window diagnostic review;root transcription",
            "canvas":[1254,1254],"raw_sha256":sha(job/"raw.png"),"feature_points":points,
            "handedness":{"status":"RIGHT_SUPPORTED","evidence":p["hand"]},
            "visible_grip":{"status":"SUPPORTED_2D","evidence":p["grip"],"limits":"Visible image interfaces only; internalgripaxis and true fingerdepthUNKNOWN"},
            "wrist_continuity":{"status":p["wrist_status"],"evidence":p["wrist"]},
            "boundary_review":{"evidence":p["boundary"],"native_alpha_edges":"No obvious continuous white/colour halo or bakedbackground on reviewed light/navy/teal; not allpixel certificate"},
            "candidate_disposition":p["disposition"],"production_composite_allowed":False,"prior_targets_and_pose_seen":True,"blind_review":False,
            "new_numeric_errors_or_markers_seen_before_observation":False,"old_arm_proportion":"UNKNOWN_UNCHANGED","actual_grasp_axis":"UNKNOWN","owner_acceptance":"NOT_REVIEWED"}
        save(BASE/"reviews"/f"astra-{group}-observations.json",row)
    save(BASE/"checks/candidate-observation-lock.json",{"status":"LOCKED_BEFORE_FEATURE_ERROR_COMPUTATION","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "A_sha256":sha(BASE/"reviews/astra-A-observations.json"),"B_sha256":sha(BASE/"reviews/astra-B-observations.json"),"post_error_radius_tuning_allowed":False,"new_image_calls":0})
    print("Actual native observations locked; compare only after this record")


if __name__=="__main__":main()
