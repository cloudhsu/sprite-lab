"""Register the reviewed L042 draft, preserving authored text and older posts."""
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
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def write(path, value):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode())


def main():
    series_path = APP / "devlogs/series.json"
    series = read(series_path)
    assert max(int(s["post_id"][1:]) for s in series["entries"]) == 41
    facts_path = BASE / "source-receipt.json"
    facts = read(facts_path)
    assert len(facts["sources"]) == 24
    for row in facts["sources"]:
        assert sha(ROOT / row["path"]) == row["sha256"], row["path"]
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L042"
    post_path = metadata / "post.json"
    story = read(post_path)
    folder = APP / story["folder"]
    text_path = folder / "發文內容.txt"
    assert len(list(folder.iterdir())) == 7 and len(list(folder.glob("*.png"))) == 6
    expected = story["facebook"] + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(story["threads"]) + "\n"
    assert text_path.read_text("utf-8-sig") == expected, "Protect author edits"
    history = BASE / "history/before-registration"
    history.mkdir(parents=True)
    for src in [post_path, BASE / "stories.json", facts_path, metadata / "sources.json", series_path]:
        name = "metadata-sources.json" if src == metadata / "sources.json" else src.name
        with (history / name).open("xb") as stream:
            stream.write(src.read_bytes())
    public_hashes = [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sorted(folder.iterdir())]
    save(BASE / "reviews/astra-final-review.json", {
        "status": "AI_REVIEWED_DRAFT_APPROVED_FOR_INTEGRATION",
        "source": "Actual existing /root/astra_art_review final response; root transcription",
        "sources_recomputed": 24,
        "initial_visual_review": "All six native PNGs, FB and three Threads posts",
        "final_visual_review": "Corrected FB/Threads and actual new cards1/3/4/5; cards2/6 byte-identical",
        "closed_findings": [
            "49.5486 is a pixel distance of projected centers on common1024canvas, not3D bone length",
            "64.91 measures distinct visible features; old3source UNKNOWN remains",
            "Card4 separates512x512canvas,107samples and0visible; card5 separates new R031sources and zero-callR032"
        ],
        "research_inventory_sha256": sha(APP / "evidence/experiments/R032/checkpoints/C001/inventory.json"),
        "final_public_hashes": public_hashes,
        "new_characters": 0, "new_animations": 0,
        "next_contact_screen": "NOT_RUN", "owner_acceptance": "NOT_REVIEWED", "publication": "DRAFT"
    })
    story.update(production="COMPLETE_DRAFT", independent_review="AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED", status="draft", published_platforms=[])
    write(post_path, story)
    stories = read(BASE / "stories.json")
    stories["stories"] = [story]
    write(BASE / "stories.json", stories)
    facts["status"] = "AI_REVIEWED_DRAFT"
    facts["review"] = (BASE / "reviews/astra-final-review.json").relative_to(ROOT).as_posix()
    facts["roles"]["Astra"] = "既有會話讀文、實看六卡及修正卡；24來源hash相符，可整合草稿，非作者接受"
    for path in [facts_path, metadata / "sources.json"]:
        write(path, facts)
    series["entries"].append({"post_id": "L042", "path": folder.name, "metadata": post_path.relative_to(ROOT).as_posix()})
    write(series_path, series)
    sys.path.insert(0, str(ROOT / "tools"))
    from devlog_series import sync
    result = sync(ROOT)
    assert result["topics"] == 42 and result["images"] == 252 and result["published"] == 6
    save(BASE / "checks/series-sync.json", result)
    assert [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sorted(folder.iterdir())] == public_hashes
    entry = APP / "00_START_HERE.md"
    text = entry.read_text("utf-8")
    needle = " · [統計](evidence/experiments/R032/STATISTICS.md)。"
    assert text.count(needle) == 1
    text = text.replace(needle, " · [統計](evidence/experiments/R032/STATISTICS.md) · [L042日誌](devlogs/index.html)（草稿）。")
    assert text.count("目前方法見METHOD0.21") == 1
    text = text.replace("目前方法見METHOD0.21", "目前方法見METHOD0.24")
    entry.write_bytes(text.encode())
    evolution = APP / "evolution.jsonl"
    event = {"event_id": "EV-068", "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "type": "L042_POINT_CORRESPONDENCE_CALIBRATION_REVIEWED_DRAFT", "method_after": "0.24",
        "new_posts": 1, "new_cards": 6, "image_calls": 0, "new_final_frames": 0,
        "publication_state": "draft", "owner_acceptance": "NOT_REVIEWED",
        "record": "evidence/publications/DEVLOG-20261128-R031-R032/source-receipt.json"}
    assert not any(json.loads(line)["event_id"] == event["event_id"] for line in evolution.read_text("utf-8").splitlines() if line.strip())
    with evolution.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
