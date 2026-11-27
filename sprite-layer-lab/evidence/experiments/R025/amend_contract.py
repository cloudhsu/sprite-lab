"""Retain v1 and remove inherited normalization ambiguity before any image call."""
from pathlib import Path
import json
import hashlib

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def save(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")


def main():
    assert not list((BASE/"attempts").glob("*/raw.png"))
    old=BASE/"contracts/trial-v1.json"
    value=json.loads(old.read_text(encoding="utf-8"))
    value["id"]="R025-FIXED-VIEWPORT-v2"
    value["geometry"]["native_conversion"]="Unique authority: viewport[group].origin/side and declared pixel-center inverse; canonical=origin+(native_index+0.5)*side/raw_side-0.5; uncertainty_radius*=side/raw_side"
    value["pixel_convention_change_from_R024"]="For the SAME viewport and returned side, center-vs-boundary correction magnitude=abs(0.5*(side/raw_side-1)); unknown raw side prevents a universal bound. Origin/side viewport inverse itself is not a half-pixel correction. No historical rewrite."
    value["previous_revision"]={"path":"contracts/trial-v1.json","sha256":sha(old),"reason":"Inherited geometry.native_conversion conflicted with fixed viewport inverse; caught by existing Astra before0calls"}
    path=BASE/"contracts/trial-v2.json"
    save(path,value)
    changed=[]
    for job in sorted((BASE/"attempts").iterdir()):
        p=job/"inputs.json";before=p.read_bytes()
        with (job/"inputs-v1-not-submitted.json").open("xb") as stream:stream.write(before)
        data=json.loads(before);data["contract_path"]="evidence/experiments/R025/contracts/trial-v2.json";data["contract_sha256"]=sha(path)
        p.write_bytes((json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode())
        changed.append({"path":p.relative_to(BASE).as_posix(),"sha256":sha(p)})
    history=BASE/"history/before-contract-v2";history.mkdir(parents=True)
    for p in [BASE/"measure_geometry.py",ROOT/"tests/test_r025_viewport.py"]:
        with (history/p.name).open("xb") as stream:stream.write(p.read_bytes())
        s=p.read_text(encoding="utf-8")
        assert 'contracts/trial-v1.json' in s
        p.write_bytes(s.replace('contracts/trial-v1.json','contracts/trial-v2.json').encode())
    save(BASE/"contracts/amendment-001.json",{"id":"R025-AMD-001","status":"APPLIED_BEFORE0CALLS","new_contract_sha256":sha(path),
        "reason":"Use one unique group-aware pixel-center map, remove inherited incompatible formula",
        "changed_inputs":changed,"prompts_changed":False,"reference_pixels_changed":False,"image_calls":0,
        "measure_code_sha256_after_path_only_change":sha(BASE/"measure_geometry.py")})
    print(json.dumps({"contract":"v2","prompt_and_reference_changes":0,"image_calls":0,"hash":sha(path)}))


if __name__=="__main__":main()
