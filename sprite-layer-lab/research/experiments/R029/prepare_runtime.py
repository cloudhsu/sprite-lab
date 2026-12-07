"""Reuse frozen pair transport; extend only coordinate mapping for this viewport."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
PARENT=BASE.parent/"R028"
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def write(path,text):
    with path.open("xb") as stream:stream.write(text.encode())


def main():
    records=[]
    for name in ["dispatch.py","capture_call.py","prepare_transport.py","close_hold.py"]:
        source=PARENT/name;code=source.read_text("utf-8").replace("R028","R029")
        if name=="close_hold.py":
            assert code.count('b\'"R027-SE-F03-WEAPON-B01"\'')==1
            code=code.replace('b\'"R027-SE-F03-WEAPON-B01"\'','b\'"R028-SE-F03-WEAPON-B-A01"\'')
        destination=BASE/name;write(destination,code)
        records.append({"source":source.relative_to(APP).as_posix(),"source_sha256":sha(source),"destination":name,"sha256":sha(destination),
            "change":"R028->R029 identifiers only; close-hold prior anchor explicitly changed fromR027 to currentR028 completed B-A01"})
    source=BASE.parent/"R027/measure_parts.py"
    core=source.read_text("utf-8").split("\ndef main():")[0]
    old='JOBS={"FULL":"R027-SE-F03-FULL-A01","ARM_HAND":"R027-SE-F03-ARM_HAND-B01","WEAPON":"R027-SE-F03-WEAPON-B01"}'
    assert core.count(old)==1;core=core.replace(old,'KNOWN_ROLES={"FULL","ARM_HAND","WEAPON"}')
    core=core.replace('def analyze_job(key,observed,contract):','def analyze_job(key,observed,contract,mapping):').replace('if key not in JOBS:','if key not in KNOWN_ROLES:')
    assert core.count('factor=1024/width')==1
    core=core.replace('factor=1024/width','origin=mapping["origin"];side=mapping["side"]\n    if len(origin)!=2 or side<=0 or not all(math.isfinite(v) for v in [*origin,side]):raise ValueError("Invalid fixed viewport")\n    factor=side/width')
    old='"xy":[(v+0.5)*factor-0.5 for v in value["xy"]]';new='"xy":[o+(v+0.5)*factor-0.5 for v,o in zip(value["xy"],origin)]'
    assert core.count(old)==1;core=core.replace(old,new)
    write(BASE/"measurement_core.py",core.rstrip()+"\n")
    records.append({"source":source.relative_to(APP).as_posix(),"source_sha256":sha(source),"destination":"measurement_core.py","sha256":sha(BASE/"measurement_core.py"),
        "change":"Pure functions before original main retained; role names without obsolete jobIDs; analyze_job requires contract mapping, point transform becomes origin+(n+.5)*side/raw_side-.5, radius factor side/raw_side. All verdict/length/axis/unknown logic retained."})
    source=PARENT/"analyze_sources.py";code=source.read_text("utf-8").replace("R028","R029").replace("guide-and-source-cap-pair.png","guide-and-source-viewports.png")
    needle='    font=ImageFont.truetype("C:/Windows/Fonts/msjh.ttc",19)'
    assert code.count(needle)==1;code=code.replace(needle,'    contract=json.loads((BASE/"contracts/trial-v1.json").read_text(encoding="utf-8"))\n'+needle)
    old='target=Image.open(BASE/"inputs"/f"01-{key}-target1024.png").convert("RGBA")\n        canonical=image.resize((1024,1024),Image.Resampling.NEAREST)'
    new='target=Image.open(BASE/"inputs/01-A-target1024.png").convert("RGBA")\n        mapping=contract["coordinate_mapping"][key]\n        canonical=Image.new("RGBA",(1024,1024),(0,0,0,0))\n        canonical.paste(image.resize((mapping["side"],mapping["side"]),Image.Resampling.NEAREST),tuple(mapping["origin"]))\n        report["jobs"][key]["display_inverse"]=mapping\n        report["jobs"][key]["raw_bbox_used_for_scale"]=False'
    assert code.count(old)==1;code=code.replace(old,new).replace('3D target / not art','common canonical target / not art')
    write(BASE/"analyze_sources.py",code)
    records.append({"source":source.relative_to(APP).as_posix(),"source_sha256":sha(source),"destination":"analyze_sources.py","sha256":sha(BASE/"analyze_sources.py"),
        "change":"Round/output IDs; raw canvas maps through contract viewport into canonical canvas; both guide columns use common canonical guide, actual cropped inputs remain separate"})
    source=PARENT/"contracts/observation-addendum-v1.json";value=json.loads(source.read_text("utf-8"));value["id"]="R029-OBSERVATION-ADDENDUM-v1"
    value["inherited_policy_source"]={"path":source.relative_to(APP).as_posix(),"sha256":sha(source)}
    with (BASE/"contracts/observation-addendum-v1.json").open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")
    with (BASE/"checks/code-lineage.json").open("x",encoding="utf-8") as stream:json.dump({"id":"R029-CODE-LINEAGE","files":records,"image_calls":0},stream,ensure_ascii=False,indent=2);stream.write("\n")
    print("R029 helpers prepared; fixed canonical mapping applied to points and display, no generation")


if __name__=="__main__":main()
