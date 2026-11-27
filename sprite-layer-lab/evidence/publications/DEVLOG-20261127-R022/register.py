"""Register the completed six-card draft once; normal refresh is devlog_series."""
from pathlib import Path
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def main():
    series_path = APP / "devlogs/series.json"
    series = read(series_path)
    assert not any(e["post_id"] == "L036" for e in series["entries"])
    story_file = APP / "evidence/publications/LAYER-SERIES/posts/L036/post.json"
    story = read(story_file)
    folder = APP / story["folder"]
    assert len(list(folder.glob("*.png"))) == 6 and len(list(folder.iterdir())) == 7
    story["production"] = "COMPLETE_DRAFT"
    story["independent_review"] = "COPY_AND_SIX_CARDS_REVIEWED;CODE_CORRECTION_RECHECK_PENDING"
    story_file.write_bytes((json.dumps(story, ensure_ascii=False, indent=2) + "\n").encode())
    source_path = BASE / "source-receipt.json"
    old = source_path.read_bytes()
    with (BASE / "source-receipt-v1-retained.json").open("xb") as stream:
        stream.write(old)
    source = json.loads(old)
    for item in source["sources"]:
        item["sha256"] = sha(ROOT / item["path"])
    source["status"] = "DRAFT_COPY_IMAGES_REVIEWED_PENDING_DELIVERY_CHECK"
    source["source_refresh"] = "Geometry verdict attribution fixed before freeze; original report retained; point/length/location values and PNG/TXT unchanged"
    source["review"] = "existing /root/astra_art_review read copy and all six cards; no copy/image blocker; code attribution fix awaiting recheck"
    encoded = (json.dumps(source, ensure_ascii=False, indent=2) + "\n").encode()
    source_path.write_bytes(encoded)
    (story_file.parent / "sources.json").write_bytes(encoded)
    series["entries"].append({"post_id": "L036", "path": folder.name,
                              "metadata": story_file.relative_to(ROOT).as_posix()})
    series_path.write_bytes((json.dumps(series, ensure_ascii=False, indent=2) + "\n").encode())
    sys.path.insert(0, str(ROOT / "tools"))
    from devlog_series import sync
    print(json.dumps(sync(ROOT)))


if __name__ == "__main__":
    main()
