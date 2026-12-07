"""Bind actual Astra review to unchanged public artifacts and final draft status."""
from pathlib import Path
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parent
APP = BASE.parents[2]
ROOT = APP.parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text(encoding="utf-8"))


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    post_file = APP / "evidence/publications/LAYER-SERIES/posts/L036/post.json"
    post = read(post_file)
    folder = APP / post["folder"]
    reviewed = {
        "evidence/experiments/R022/measure_geometry.py": "91534528fcc357be7105589257f64cec7075c39c5d52e38883fa377ec3065b8c",
        "evidence/experiments/R022/checks/geometry-report.json": "b17743c34028c7078de811064d1acf81a362333a1312d5ed4ee752fbf58236c1",
        "evidence/experiments/R022/checks/geometry-decision-correction.json": "07b7b5dbb1920b8db22895dfd83bcce4542af0d20c2678b296bbb6800e99ac03",
        "evidence/experiments/R022/STATISTICS.md": "a1fd7a7d2032987eb2cdd095b31154039d8e4f259653523ea0f4462629ccbc2d",
        "evidence/experiments/R022/outcome.json": "4bd194d76185fe27b1a308b616df54aa5855116a7ff7e908d7b5d7f9572ae2d0",
        "METHOD.md": "944f0167f851640a68c16cf90b84fb00554006a57702d16fe359c36fac8d3b30"}
    for name, digest in reviewed.items():
        assert sha(APP / name) == digest, name
    assert sha(folder / "發文內容.txt") == "93febac9ca4ca60a7f4663c08389fb15e730fd58f85c7e7b0136796ba80d7651"
    assert sha(post_file) == "46232dc421af9de4bbde16ff457c9d426142618295be622cff7235afdba22a70"
    assert sha(BASE / "source-receipt.json") == "c25a4e042b950bdc07c5dae5962cca359db2a7f501ce7e8268fd3f6178c6ffe5"
    browser = read(BASE / "viewer-browser.json")
    diaries = read(BASE / "browser-diaries/preview-browser.json")
    replay = read(BASE / "checks/replay.json")
    assert browser["status"] == diaries["status"] == replay["status"] == "PASS"
    review = {"id": "R022-L036-ASTRA-FINAL", "status": "AI_REVIEWED_CORRECTIONS_CLOSED",
        "source": "Existing /root/astra_art_review final response; transcribed by root, not a replacement reviewer",
        "reviewer_actions": "Read-only source/code/document and actual TXT plus all six PNG review; no tests or image calls by reviewer",
        "findings_closed": ["computed source scale verdict now derives from interval failures; adoption attributed to review", "visible component completeness2/2 separated from zero adopted sources"],
        "source_result": "A and B FAIL; no final composition",
        "copy_and_six_cards": "NO_BLOCKER_DRAFT_ONLY", "reviewed_hashes": reviewed,
        "public_artifacts": [{"path": p.relative_to(APP).as_posix(), "sha256": sha(p)} for p in sorted(folder.iterdir())],
        "private_metadata_sha256_at_review": sha(post_file), "fact_packet_sha256_at_review": sha(BASE / "source-receipt.json"),
        "later_root_changes": "Draft review-status projection; versioned viewer entry/cached-script fix and ordered diagram format verified by real browser. No source PNG or public TXT changed.",
        "owner_acceptance": "NOT_REVIEWED", "external_publication": "NOT_PERFORMED"}
    save(BASE / "reviews/astra-final-review.json", review)
    save(BASE / "reviews/reviewed-artifacts.json", {"id": "L036-REVIEWED-ARTIFACTS", "files": review["public_artifacts"]})
    history = BASE / "history/final-review-projection"
    history.mkdir(parents=True)
    for source, name in [(post_file, "post-at-astra-review.json"), (BASE / "source-receipt.json", "source-receipt-at-astra-review.json")]:
        with (history / name).open("xb") as stream:
            stream.write(source.read_bytes())
    review_path = (BASE / "reviews/astra-final-review.json").relative_to(APP).as_posix()
    post["independent_review"] = "AI_REVIEWED_DRAFT;OWNER_NOT_REVIEWED"
    post["review_record"] = review_path
    post_file.write_bytes((json.dumps(post, ensure_ascii=False, indent=2) + "\n").encode())
    facts = read(BASE / "source-receipt.json")
    facts["status"] = "DRAFT_AI_REVIEWED_TECHNICALLY_VERIFIED"
    facts["review"] = review_path
    facts["review_sha256"] = sha(BASE / "reviews/astra-final-review.json")
    facts["review_status_projection_only"] = "All asserted source values, public TXT and six PNG unchanged from reviewed packet"
    encoded = (json.dumps(facts, ensure_ascii=False, indent=2) + "\n").encode()
    (BASE / "source-receipt.json").write_bytes(encoded)
    (post_file.parent / "sources.json").write_bytes(encoded)
    sys.path.insert(0, str(ROOT / "tools"))
    from devlog_series import sync
    print(json.dumps(sync(ROOT)))


if __name__ == "__main__":
    main()
