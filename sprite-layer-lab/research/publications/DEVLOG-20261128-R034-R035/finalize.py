"""Register only the independently reviewed L043 draft; keep authored TXT unchanged."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
read = lambda p: json.loads(p.read_text("utf-8-sig"))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2); stream.write("\n")


def write(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+"\n").encode())


def main():
    review = read(BASE / "reviews/astra-final-review.json")
    assert review["draft_integration_approved"] is True
    facts_path = BASE / "source-receipt.json"; facts = read(facts_path)
    assert len(facts["sources"])==26
    for row in facts["sources"]: assert sha(ROOT / row["path"])==row["sha256"],row["path"]
    series_path = APP / "devlogs/series.json"; series = read(series_path)
    assert max(int(v["post_id"][1:]) for v in series["entries"])==42
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L043"; post_path = metadata / "post.json"; story = read(post_path)
    folder = APP / story["folder"]; text_path = folder / "發文內容.txt"
    expected = story["facebook"]+"\n\n"+"═"*22+"\nThreads：主文與依序回覆\n"+"═"*22+"\n\n"+"\n\n".join(story["threads"])+"\n"
    assert text_path.read_text("utf-8-sig")==expected,"Preserve unexpected author edits"
    public_hashes=[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())]
    assert len(public_hashes)==7 and public_hashes==review["final_public_hashes"]
    history = BASE / "history/before-registration"; history.mkdir(parents=True)
    for src in [post_path, BASE/"stories.json", facts_path, metadata/"sources.json", series_path]:
        name = "metadata-sources.json" if src==metadata/"sources.json" else src.name
        with (history/name).open("xb") as stream: stream.write(src.read_bytes())
    story.update(status="draft",production="COMPLETE_DRAFT",independent_review="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED",published_platforms=[])
    write(post_path,story)
    stories=read(BASE/"stories.json");stories["stories"]=[story];write(BASE/"stories.json",stories)
    facts["status"]="AI_REVIEWED_DRAFT";facts["review"]=(BASE/"reviews/astra-final-review.json").relative_to(ROOT).as_posix()
    facts["roles"]["Astra"]="同一既有會話審閱文稿、逐看六PNG、核26來源；可整合草稿，非作者接受"
    write(facts_path,facts);write(metadata/"sources.json",facts)
    series["entries"].append({"post_id":"L043","path":folder.name,"metadata":post_path.relative_to(ROOT).as_posix()});write(series_path,series)
    sys.path.insert(0,str(ROOT/"tools"))
    from devlog_series import sync
    result=sync(ROOT);assert result["topics"]==43 and result["images"]==258 and result["published"]==6 and result["drafts"]==37
    save(BASE/"checks/series-sync.json",result)
    assert public_hashes==[{"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p)} for p in sorted(folder.iterdir())]
    entry=APP/"00_START_HERE.md";content=entry.read_text("utf-8");needle=" · [統計](evidence/experiments/R035/STATISTICS.md)。";assert content.count(needle)==1
    entry.write_bytes(content.replace(needle," · [統計](evidence/experiments/R035/STATISTICS.md) · [L043日誌](devlogs/index.html)（草稿）。").encode())
    sources_path=APP/"evidence/workflows/report-sources.json";sources=read(sources_path)
    assert not any(v["method"]=="L043-publication" for v in sources["sources"])
    sources["sources"].append({"method":"L043-publication","source_md":"evidence/publications/DEVLOG-20261128-R034-R035/WORKFLOW.md"});write(sources_path,sources)
    sys.path.insert(0,str(APP/"tools"))
    from build_workflow_report import build
    build(APP)
    evolution=APP/"evolution.jsonl";event={"event_id":"EV-072","recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "type":"L043_OVERLAP_CONTROL_AND_CORE_PARTITION_FAILURE_REVIEWED_DRAFT","method_after":"0.25","new_posts":1,"new_cards":6,
        "image_calls":0,"new_final_frames":0,"publication_state":"draft","owner_acceptance":"NOT_REVIEWED","record":"evidence/publications/DEVLOG-20261128-R034-R035/source-receipt.json"}
    assert not any(json.loads(line)["event_id"]=="EV-072" for line in evolution.read_text("utf-8").splitlines() if line.strip())
    with evolution.open("a",encoding="utf-8") as stream:stream.write(json.dumps(event,ensure_ascii=False)+"\n")
    print(json.dumps(result))


if __name__=="__main__":main()
