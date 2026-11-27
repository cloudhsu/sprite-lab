"""Register one completed six-card draft, then refresh the existing reader."""
from pathlib import Path
import json
import sys

BASE=Path(__file__).resolve().parent
APP=BASE.parents[2]
ROOT=APP.parent
read=lambda p:json.loads(p.read_text(encoding="utf-8"))


def main():
    path=APP/"devlogs/series.json"
    series=read(path)
    assert max(int(e["post_id"][1:]) for e in series["entries"])==37
    post_path=APP/"evidence/publications/LAYER-SERIES/posts/L038/post.json"
    story=read(post_path)
    folder=APP/story["folder"]
    assert len(list(folder.iterdir()))==7 and len(list(folder.glob("*.png")))==6
    history=BASE/"history/before-register"
    history.mkdir(parents=True)
    for source,name in [(path,"series.json"),(post_path,"post.json")]:
        with (history/name).open("xb") as stream:stream.write(source.read_bytes())
    story["production"]="COMPLETE_DRAFT"
    story["independent_review"]="COPY_AND_SIX_CARDS_REVIEWED;PRECISION_CORRECTION_RECHECK_PENDING"
    story["status"]="draft"
    story["published_platforms"]=[]
    post_path.write_bytes((json.dumps(story,ensure_ascii=False,indent=2)+"\n").encode())
    series["entries"].append({"post_id":"L038","path":folder.name,"metadata":post_path.relative_to(ROOT).as_posix()})
    path.write_bytes((json.dumps(series,ensure_ascii=False,indent=2)+"\n").encode())
    sys.path.insert(0,str(ROOT/"tools"))
    from devlog_series import sync
    print(json.dumps(sync(ROOT)))
    current=read(post_path)
    assert current["production"]=="COMPLETE_DRAFT" and len(current["images"])==6
    assert current["status"]=="draft" and current["published_platforms"]==[]


if __name__=="__main__":
    main()
