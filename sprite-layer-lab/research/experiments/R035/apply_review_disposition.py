"""Project actual visual rejection separately from still-unknown internal depth."""
from pathlib import Path
import copy
import hashlib
import json
import shutil

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    history = BASE / "history/before-review-projection"; history.mkdir(parents=True)
    for name in ["checks/viewer-browser.json", "checks/viewer-progress.png", "verify_viewer.mjs"]:
        shutil.copyfile(BASE / name, history / Path(name).name)
    path = APP / "viewer/catalog.json"; catalog = json.loads(path.read_text("utf-8"))
    version = next(v for v in catalog["versions"] if v["id"]=="R035-DIAG"); before = copy.deepcopy(version)
    version["status"] = "REJECTED_DIAGNOSTIC_PARTITION"
    frame = version["directions"]["SE"]["frames"][0]
    frame["verdict"] = "FAIL_PARTITION_ARTIFICIAL_SEAMS"
    frame["note"] = "既有Astra實看後，三種核心分割因指腹人工接縫均退回。已知控制只支持計算；實際握軸／掌後深度與舊比例仍UNKNOWN。"
    path.write_bytes((json.dumps(catalog,ensure_ascii=False,indent=2)+"\n").replace("\n","\r\n").encode())
    with (BASE / "checks/catalog-review-disposition.json").open("x",encoding="utf-8") as stream:
        json.dump({"status":"AI_REJECTION_PROJECTED_UNKNOWN_DEPTH_RETAINED","before":before,"after":version,"art_pixels_changed":False},stream,ensure_ascii=False,indent=2);stream.write("\n")
    verifier = BASE / "verify_viewer.mjs"; code = verifier.read_text("utf-8")
    needle = "check(frames()[0].layers.length===3,'retained diagnostic parts');"
    assert code.count(needle)==1
    code = code.replace(needle, needle+"\n    check(frames()[0].verdict==='FAIL_PARTITION_ARTIFICIAL_SEAMS','actual AI rejection is visible');")
    verifier.write_bytes(code.encode())
    print("Actual partition rejection projected; unknown anatomy remains separate")


if __name__=="__main__":main()
