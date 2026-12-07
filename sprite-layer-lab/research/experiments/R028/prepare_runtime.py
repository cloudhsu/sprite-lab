"""Derive reviewed transport guards, retaining an exact lineage for each change."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    lineage=[]
    p=BASE.parent/"R027/dispatch.py";before=p.read_text("utf-8")
    pairs=[('Write-once3-job','Write-once2-job'),
        ('JOBS={"FULL":"R027-SE-F03-FULL-A01","ARM_HAND":"R027-SE-F03-ARM_HAND-B01","WEAPON":"R027-SE-F03-WEAPON-B01"}',
         'JOBS={"A":"R028-SE-F03-WEAPON-A-A01","B":"R028-SE-F03-WEAPON-B-A01"}'),
        ('"total_image_calls":3','"total_image_calls":2'),
        ('if key!="FULL":mapped("FULL","continue-split.json")\n    if key=="WEAPON":mapped("ARM_HAND","continue-WEAPON.json")',
         'if key=="B":mapped("A","continue-B.json")')]
    code=before
    for old,new in pairs:
        assert code.count(old)==1,old;code=code.replace(old,new)
    dest=BASE/"dispatch.py"
    with dest.open("xb") as stream:stream.write(code.encode())
    lineage.append({"source":p.relative_to(APP).as_posix(),"source_sha256":sha(p),"destination":dest.name,"sha256":sha(dest),"changes":[list(x) for x in pairs]})
    for name in ["capture_call.py","prepare_transport.py","close_hold.py"]:
        p=BASE.parent/"R026"/name;before=p.read_text("utf-8");code=before.replace("R026","R028").replace("-RIGHT-","-WEAPON-").replace('"AE"','"AB"').replace('["A", "E"]','["A", "B"]')
        if name=="capture_call.py":
            code=code.replace('before_E','before_B').replace('continue-E.json','continue-B.json')
            code=code.replace('"actual_image_calls_A": 1,','"job_key":"A", "actual_image_calls": 1,').replace('"raw_sha256_A":','"raw_sha256":')
        elif name=="close_hold.py":
            code=code.replace('A/V allowances','A/B allowances').replace('b\'"R025-SE-F03-WEAPON-V-A01"\'','b\'"R027-SE-F03-WEAPON-B01"\'')
            # Original code embeds names as one bytes string rather than a group loop.
            code=code.replace('R028-SE-F03-WEAPON-E-A01','R028-SE-F03-WEAPON-B-A01')
        dest=BASE/name
        with dest.open("xb") as stream:stream.write(code.encode())
        lineage.append({"source":p.relative_to(APP).as_posix(),"source_sha256":sha(p),"destination":dest.name,"sha256":sha(dest),"changes":"Round/job/group identifiers; cap pair A/B. Capture receipt aligns to 2job guard. Close uses original pre-round bytes anchored at prior R027 last completed job."})
    p=BASE.parent/"R027/analyze_sources.py";code=p.read_text("utf-8").replace("R027","R028").replace('(1536,1860)','(1536,1240)').replace('guide-and-source-roles.png','guide-and-source-cap-pair.png')
    code=code.replace('B parts shown separately, not assembled.','Each guide/source group separate; no character or assembly.')
    dest=BASE/"analyze_sources.py"
    with dest.open("xb") as stream:stream.write(code.encode())
    lineage.append({"source":p.relative_to(APP).as_posix(),"source_sha256":sha(p),"destination":dest.name,"sha256":sha(dest),"changes":"Round/board height/output label; A/B job keys supplied by dispatch.JOBS, same fixed fullcanvas normalization and raw diagnostics"})
    for dest,value in [(BASE/"checks/code-lineage.json",{"id":"R028-CODE-LINEAGE","files":lineage,"image_calls":0}),
        (BASE/"contracts/observation-addendum-v1.json",{"id":"R028-OBSERVATION-ADDENDUM-v1","status":"PRECALL_CLARIFICATION_NO_PRIMARY_CRITERIA_CHANGE",
        "primary_pommel":"Visible center of the whole metal endcap, both groups; null/radiusnull if unobservable; not distal edge or leather seam",
        "secondary_material_boundary":"Intersection of actual grip axis and the cap seam facing the guard; separately annotate uncertainty or null if unclear",
        "secondary_not_primary":"Boundary distance to original pommel target is diagnostic only, never substituted into center-based hilt length/position gates",
        "silhouette":"B cap distal edge intentionally beyond old bare rod endpoint; does not itself prove center displacement",
        "source":"Existing Astra actual R028 guide review, root transcription; before either image call"})]:
        with dest.open("x",encoding="utf-8") as stream:json.dump(value,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print("Runtime helpers prepared without generation; original code unchanged")


if __name__=="__main__":main()
