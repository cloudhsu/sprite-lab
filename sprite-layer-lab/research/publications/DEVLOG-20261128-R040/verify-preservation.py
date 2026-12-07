"""Read old public artifacts via a single size-framed Git batch and hash inventories."""
from pathlib import Path
import hashlib
import json
import subprocess
import argparse

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
sha=lambda b:hashlib.sha256(b).hexdigest()


def main():
    baseline="75ee364f5ed5e0a8fd5baf369b3484bd3fef7de3"
    names=subprocess.check_output(["git","ls-tree","-rz","--name-only",baseline,"--","sprite-layer-lab/devlogs"],cwd=ROOT).split(b"\0")
    names=[n.decode("utf-8") for n in names if n and n.lower().endswith((b".txt",b".png"))]
    assert len(names)==316
    public_count=sum(len(n.split("/"))==4 for n in names)
    assert public_count==315
    request=b"".join((baseline+":"+n+"\n").encode() for n in names)
    payload=subprocess.check_output(["git","cat-file","--batch"],cwd=ROOT,input=request)
    offset=0
    for name in names:
        end=payload.index(b"\n",offset);header=payload[offset:end].split();assert header[1]==b"blob"
        size=int(header[2]);data=payload[end+1:end+1+size];assert len(data)==size
        assert sha(data)==sha((ROOT/name).read_bytes()),name
        offset=end+size+2
    assert offset==len(payload)
    inventories=[]
    for number in range(17,41):
        r=APP/"evidence/experiments"/f"R{number:03d}";p=r/"checkpoints/C001/inventory.json"
        inv=json.loads(p.read_text("utf-8"));count=0
        for item in inv["files"]:
            assert sha((r/item["path"]).read_bytes())==item["sha256"],(r.name,item["path"])
            count+=1
        inventories.append({"round":r.name,"files":count,"inventory_sha256":sha(p.read_bytes())})
    report={"status":"PASS","baseline_commit":baseline,"prior_TXT_PNG_byte_hash_equal":public_count,"additional_existing_root_TXT_equal":len(names)-public_count,
        "frozen_inventories":inventories,"publications_unchanged":"01-06 FB+Threads, checked separately by canonical ledger projection"}
    parser=argparse.ArgumentParser();parser.add_argument("--receipt-name",default="preservation.json");args=parser.parse_args()
    assert Path(args.receipt_name).name==args.receipt_name and args.receipt_name.endswith(".json")
    p=BASE/"checks"/args.receipt_name
    with p.open("x",encoding="utf-8") as stream:json.dump(report,stream,indent=2);stream.write("\n")
    print(json.dumps({"status":"PASS","prior_public_files":public_count,"all_existing_TXT_PNG":len(names),"frozen_inventory_count":len(inventories)}))


if __name__=="__main__":main()
