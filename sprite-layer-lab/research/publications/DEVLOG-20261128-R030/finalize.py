"""Integrate the reviewed L041 draft without changing any existing author post."""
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


def main():
    series_path = APP / "devlogs/series.json"; series = read(series_path)
    assert max(int(s["post_id"][1:]) for s in series["entries"]) == 40
    facts_path = BASE / "source-receipt.json"; facts = read(facts_path)
    assert len(facts["sources"]) == 19
    for row in facts["sources"]:
        assert sha(ROOT / row["path"]) == row["sha256"], row["path"]
    metadata = APP / "evidence/publications/LAYER-SERIES/posts/L041"
    post_path = metadata / "post.json"; story = read(post_path)
    folder = APP / story["folder"]; text_path = folder / "發文內容.txt"
    assert len(list(folder.iterdir())) == 7 and len(list(folder.glob("*.png"))) == 6
    original = story["facebook"] + "\n\n" + "═"*22 + "\nThreads：主文與依序回覆\n" + "═"*22 + "\n\n" + "\n\n".join(story["threads"]) + "\n"
    assert text_path.read_text("utf-8-sig") == original, "Preserve unexpected author edits"
    reviewed_hashes = [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sorted(folder.iterdir())]
    history = BASE / "history/before-final-copy-amendment"; history.mkdir(parents=True)
    for src in [text_path, post_path, BASE / "stories.json", facts_path, metadata / "sources.json", series_path]:
        name = "metadata-sources.json" if src == metadata / "sources.json" else src.name
        with (history / name).open("xb") as stream: stream.write(src.read_bytes())
    # Actual Astra review approved the six cards/copy, with an optional clearer
    # sentence. Root applies only that suggested sentence; images are unchanged.
    old = "我們保留原RGBA，沒有看到透明像素的RGB很怪，就整批刪除。"
    new = "三種底色都沒有重現那些灰彩雜塊，所以我們保留了原圖的RGBA。"
    assert story["facebook"].count(old) == 1
    story["facebook"] = story["facebook"].replace(old, new)
    changed_text = original.replace(old, new)
    text_path.write_bytes(b"\xef\xbb\xbf" + changed_text.encode())
    story["production"] = "COMPLETE_DRAFT"; story["independent_review"] = "AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED"
    story["status"] = "draft"; story["published_platforms"] = []
    post_path.write_bytes((json.dumps(story, ensure_ascii=False, indent=2) + "\n").encode())
    stories = read(BASE / "stories.json"); stories["stories"] = [story]
    (BASE / "stories.json").write_bytes((json.dumps(stories, ensure_ascii=False, indent=2) + "\n").encode())
    save(BASE / "reviews/astra-final-review.json", {"status": "DRAFT_APPROVED_OPTIONAL_COPY_CLARIFICATION_APPLIED", "source": "Actual existing /root/astra_art_review final response; root transcription",
        "sources_recomputed": 19, "actual_visual_review": "All six native PNGs, FB and three Threads posts", "research_inventory_sha256": sha(APP / "evidence/experiments/R030/checkpoints/C001/inventory.json"),
        "facts_supported": ["2calls/2sources, FAIL1 UNKNOWN1, no adoption or assembly", "54.06 center closer but48.55-59.58 crosses56.99", "hand support, unobservable grasp-axis and contact not tested distinct", "common inverse/crop preserves A/B size difference, enlarged reading panel labeled"],
        "reviewed_public_hashes_before_optional_amendment": reviewed_hashes, "optional_copy_suggestion": {"old": old, "adopted": new},
        "root_amendment_scope": "Only suggested FB sentence; Threads and all6PNG unchanged. This is not a new AI review of amended copy.", "final_public_hashes": [{"path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in sorted(folder.iterdir())], "owner_acceptance": "NOT_REVIEWED"})
    facts["status"] = "AI_REVIEWED_DRAFT"; facts["review"] = (BASE / "reviews/astra-final-review.json").relative_to(ROOT).as_posix()
    facts["roles"]["Astra"] = "同一既有審查者，已讀文稿及實看六卡；可整合草稿，非使用者美術接受"
    for path in [facts_path, metadata / "sources.json"]:
        path.write_bytes((json.dumps(facts, ensure_ascii=False, indent=2) + "\n").encode())
    series["entries"].append({"post_id": "L041", "path": folder.name, "metadata": post_path.relative_to(ROOT).as_posix()})
    series_path.write_bytes((json.dumps(series, ensure_ascii=False, indent=2) + "\n").encode())
    sys.path.insert(0, str(ROOT / "tools"))
    from devlog_series import sync
    result = sync(ROOT); assert result["topics"] == 41 and result["images"] == 246 and result["published"] == 6
    save(BASE / "checks/series-sync.json", result)
    entry = APP / "00_START_HERE.md"; text = entry.read_text("utf-8")
    needle = " · [統計](evidence/experiments/R030/STATISTICS.md)。"
    assert text.count(needle) == 1
    text = text.replace(needle, " · [統計](evidence/experiments/R030/STATISTICS.md) · [L041日誌](devlogs/index.html)（草稿）。")
    entry.write_bytes(text.encode())
    evolution = APP / "evolution.jsonl"
    event = {"event_id": "EV-065", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "type": "L041_ARM_VIEWPORT_IMPROVED_BUT_UNKNOWN_REVIEWED_DRAFT", "method_after": "0.23", "new_posts": 1, "new_cards": 6, "image_calls": 0, "new_final_frames": 0, "publication_state": "draft", "owner_acceptance": "NOT_REVIEWED", "record": "evidence/publications/DEVLOG-20261128-R030/source-receipt.json"}
    assert not any(json.loads(line)["event_id"] == event["event_id"] for line in evolution.read_text("utf-8").splitlines() if line.strip())
    with evolution.open("a", encoding="utf-8") as stream: stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
