"""Transcribe actual existing Astra response, then lock before any pair calculation."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    contract = BASE / "contracts/trial-v2.json"
    assert sha(contract) == "25bbe927d68dfd8391af363448f28656d2e448f8347a9365ca5b19671a231e02"
    assert not (BASE / "checks/contact-report.json").exists()
    save(BASE / "reviews/astra-protocol-review.json", {"approved": True, "contract_sha256": sha(contract),
        "source": "Actual existing /root/astra_art_review v2 response; root transcription", "fixed_before_observations": ["Entire hilt including both crossguard wings", "1e-8numericalepsilon and no contact PASS"],
        "prior_input_hash_review": "13sources verified at v1, unchanged in v2", "paired_images_or_distances_seen": False})
    regions = {
        "arm-A": {"box_native_xyxy": [534, 124, 728, 346], "boundary_uncertainty_native_px": 6,
            "evidence": "上界取拳峰墨線，左界含屈指外沿，右界含拇指球外側，下界取掌根與斜向護腕相接處的共用墨線。四指、拇指和可見掌根均收在框內。",
            "limits": "腕口共用墨線的歸屬及外沿抗鋸齒構成主要邊界誤差。拳內握軸與被指節遮住的接觸面不可定位。"},
        "arm-B": {"box_native_xyxy": [527, 130, 731, 351], "boundary_uncertainty_native_px": 6,
            "evidence": "上方拳峰、畫面左側屈指外線與右側拇指球均可追蹤。下界包含掌根收向護腕右端的深色交界，整個拳手位於畫布內。",
            "limits": "掌根與護腕末端的墨線相連，故下界取到交界外側並保留誤差。框內含背景及部分袖口，無法由框內像素推知拳內握軸。"},
        "weapon": {"box_native_xyxy": [589, 710, 747, 929], "boundary_uncertainty_native_px": 3,
            "evidence": "左翼外尖構成左界，向右上翹的另一翼構成上界和右界。沿兩翼間的護手中央往下可見完整深色握柄，底界取銀色柄尾最下方墨線。兩翼與柄尾都未裁切。",
            "limits": "此框保守涵蓋整組護手、握柄及柄尾，也包入少量刃根與背景。它無法區分框內哪一處可供手指實際接觸。兩個配對均應沿用這一筆武器觀測。"}}
    for key, item in regions.items():
        item.update(feature_kind="VISIBLE_COMPONENT_ENVELOPE", complete_visible_envelope_supported=True,
            raw_sha256=sha(BASE / "inputs" / (key+"-raw.png")), canvas=[1254, 1254])
    path = BASE / "reviews/astra-region-observations.json"
    save(path, {"source": "Actual existing /root/astra_art_review native3source response; root transcription", "regions": regions,
        "coordinate_space": "RAW_NATIVE_1254_INCLUSIVE_PIXEL_INDEX", "expected_pose_seen": True, "blind_review": False,
        "paired_overlay_seen_before_observation": False, "pair_distances_computed_before_observation": False,
        "actual_grasp_axis": "UNKNOWN", "finger_palm_depth": "UNKNOWN", "actual_contact": "UNKNOWN", "owner_acceptance": "NOT_REVIEWED"})
    save(BASE / "checks/observation-lock.json", {"status": "LOCKED_BEFORE_PAIR_CALCULATION_OR_OVERLAY", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "observations_sha256": sha(path), "contract_sha256": sha(contract), "image_calls": 0,
        "post_reveal_bounds_tuning_allowed": False})
    print(sha(path))


if __name__ == "__main__":
    main()
