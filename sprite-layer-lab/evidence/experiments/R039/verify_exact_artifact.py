"""Independently bind the real tool output_hint FULL path to original/raw bytes."""
from pathlib import Path
import argparse
import hashlib
import json
import re

BASE=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


def hint_from_output(output):
    if not isinstance(output,list):raise ValueError("Unknown actual tool-output schema")
    values=[]
    for block in output:
        if not isinstance(block,dict) or block.get("type") not in ("input_text","text"):continue
        text=block.get("text","")
        for line in text.splitlines():
            try:value=json.loads(line)
            except (ValueError,TypeError):continue
            if isinstance(value,dict) and "output_hint" in value:values.append(value["output_hint"])
    if len(values)!=1 or not isinstance(values[0],str):raise ValueError("Ambiguous or absent structured output_hint")
    return values[0]


def exact_path(hint,expected):
    # Skip an earlier directory-only drive path when the hint says "... as C:...".
    # Path collapses repeated backslashes in this Windows tool's escaped hint.
    matches=re.findall(r'[A-Za-z]:[\\/](?:(?![A-Za-z]:[\\/]|["<>\r\n]).)*?\.png',hint)
    paths={Path(value).resolve() for value in matches}
    if len(paths)!=1:raise ValueError("Ambiguous or absent full PNG source path")
    actual=next(iter(paths));expected=Path(expected).resolve()
    if actual!=expected:raise ValueError("Full source path differs despite possible matching basename")
    return actual


def verify_job(job):
    read=lambda p:json.loads(p.read_text(encoding="utf-8"))
    selected=read(job/"selected-execution-evidence.json");gui=read(job/"gui-result.json")
    if selected["actual_image_calls"]!=1 or len(selected["calls"])!=1:raise ValueError("Not a unique actual image call")
    call_id=selected["calls"][0]["call_id"];turn=selected["turn_context"]["turn_id"];current=None;events=[]
    for line in Path(selected["source_trace"]).open(encoding="utf-8"):
        if '"turn_context"' not in line and call_id not in line:continue
        row=json.loads(line);p=row.get("payload",{})
        if row.get("type")=="turn_context":current=p.get("turn_id")
        if p.get("type")=="custom_tool_call_output" and p.get("call_id")==call_id:
            if current!=turn:raise ValueError("Exact output event is outside selected turn")
            events.append((row["timestamp"],hint_from_output(p.get("output"))))
    if len(events)!=1:raise ValueError("Actual call output ambiguous or missing")
    timestamp,hint=events[0];source=exact_path(hint,gui["raw_source"])
    raw=job/"raw.png";digest=sha(source)
    if digest!=sha(raw) or digest!=selected["raw_sha256"] or digest!=gui["raw_sha256"]:raise ValueError("Exact source/raw byte hash differs")
    return {"status":"EXACT_OUTPUT_HINT_FULL_PATH_VERIFIED","attempt_id":job.name,"turn_id":turn,"call_id":call_id,"output_event_timestamp":timestamp,
        "source_trace":selected["source_trace"],"actual_output_hint_literal":hint,"actual_source_full_path":str(source),"raw_sha256":digest,
        "original_and_raw_bytes_equal":True,"basename_only_used":False,"schema":"Only selected actual event structured text, no image/base64 retained",
        "validator_sha256":sha(Path(__file__)),"new_image_calls":0}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("group",choices=["CANDIDATE"]);args=parser.parse_args()
    job=BASE/"attempts"/"R039-SE-F02-BLADE-MATERIAL-A01";receipt=verify_job(job)
    with (BASE/"checks"/(args.group+"-full-artifact-path.json")).open("x",encoding="utf-8") as stream:json.dump(receipt,stream,ensure_ascii=False,indent=2);stream.write("\n")
    print(json.dumps({"status":receipt["status"],"group":args.group,"raw_sha256":receipt["raw_sha256"],"new_image_calls":0}))


if __name__=="__main__":main()
