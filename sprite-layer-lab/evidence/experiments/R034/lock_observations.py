"""Actual existing Astra response, frozen before mask construction or outcome."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

BASE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def main():
    contract = BASE / "contracts/trial-v1.json"
    assert sha(contract) == "260d18a3c306c6b8ac0dd92357cee8c797646b4edaa4702bdf73a4cef442db94"
    assert not (BASE / "checks/occlusion-report.json").exists()
    save(BASE / "reviews/astra-protocol-review.json", {"approved": True, "contract_sha256": sha(contract),
        "source": "Actual existing /root/astra_art_review protocol/native annotation response; root transcription",
        "copied_and_original_hashes_verified": 12,
        "scope": "Known support tests compositor only; target core is a hypothesis, not full occluder or hidden palm observation",
        "specific_review_warning": "柄色沿人工內縮多邊形切進連續指腹，應記遮罩人工接縫；可否決分割，拳內深度仍UNKNOWN"})
    reference = {"canvas": [460, 600], "feature_kind": "VISIBLE_FINGER_FOREGROUND_CORE",
        "polygons_native": [
            [[144,153],[173,139],[211,140],[251,158],[241,179],[211,173],[153,178],[140,172]],
            [[124,216],[155,207],[215,208],[241,215],[258,233],[252,249],[218,245],[135,245],[119,235]],
            [[126,279],[160,270],[213,272],[252,283],[253,303],[238,312],[154,308],[126,310],[118,299]],
            [[141,344],[166,337],[219,336],[254,342],[250,362],[227,369],[159,369],[136,362]],
            [[263,185],[279,156],[300,140],[319,145],[319,163],[293,192],[281,206],[264,204]]],
        "upper_exposed_hilt_xy": [226,101], "lower_exposed_hilt_xy": [225,423], "boundary_uncertainty_native_px": 5,
        "visible_finger_core_supported": True,
        "evidence": "上取樣點在銀色護手下方、拳峰上方的深色柄內；下取樣點在最下屈指與銀色柄尾之間。四個屈指內區有分隔墨線，拇指末節從畫面右側壓向最上屈指旁。",
        "unknown_interfaces": ["拳內被遮的柄邊與掌面", "拇指根部和掌側未被輪廓線分開的區域"],
        "limits": "只作參照自身的已知遮擋控制。測試條填入的柄段屬診斷設計。"}
    target = {"canvas": [1254,1254], "feature_kind": "VISIBLE_FINGER_FOREGROUND_CORE",
        "polygons_native": [
            [[593,141],[607,136],[632,138],[650,147],[656,157],[644,168],[627,160],[597,153],[589,151]],
            [[574,170],[585,165],[610,175],[632,185],[632,196],[642,207],[629,213],[608,202],[577,188],[568,185],[568,178]],
            [[561,205],[573,202],[604,215],[623,228],[632,242],[627,253],[615,251],[597,238],[564,224],[556,218]],
            [[550,243],[563,240],[581,249],[604,261],[619,275],[618,284],[606,286],[584,275],[555,265],[546,257]],
            [[649,185],[659,176],[672,171],[689,165],[692,177],[682,190],[668,200],[654,198],[649,193]]],
        "boundary_uncertainty_native_px": 4, "visible_finger_core_supported": True,
        "evidence": "四個屈指的明暗面由連續黑線分開；畫面右上另有帶甲面線的拇指末節。各內區依這張閉拳原圖逐一定位，掌根、護腕和指間墨線均留在核心之外。",
        "unknown_interfaces": ["原圖拳內的握柄通道與握軸", "屈指後方的掌面", "拇指末節向根部過渡處與假設柄段的真實遮擋次序"],
        "limits": "四像素是核心邊界的原生讀圖與擾動尺度。核心之外仍有前指皮膚；補集放在劍後只是一個待檢查的疊序。"}
    reference["raw_sha256"] = sha(BASE / "inputs/reference-grip.png")
    target["raw_sha256"] = sha(BASE / "inputs/arm-raw.png")
    path = BASE / "reviews/astra-visible-core-observations.json"
    save(path, {"source": "Actual existing Astra separate native image observations; root transcription",
        "contract_sha256": sha(contract), "reference": reference, "target": target,
        "prior_pose_and_targets_seen": True, "blind_review": False, "new_masks_or_partition_results_seen": False})
    save(BASE / "checks/observation-lock.json", {"status": "LOCKED_BEFORE_MASKS_AND_OUTPUTS", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "observations_sha256": sha(path), "contract_sha256": sha(contract), "driver_sha256": sha(BASE / "partition_layers.py"),
        "post_reveal_annotation_tuning_allowed": False, "image_calls": 0})
    print(sha(path))


if __name__ == "__main__":
    main()
