"""Verify existing Layer endpoints and trace NW's low-alpha speckles; read only."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image, __version__ as pillow_version

SIDES = "N NE E SE S SW W NW".split()
BASE = "f313938c5299a974597d8b72e9609f521daa3fc8"

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def rgba(path):
    with Image.open(path) as image:
        return image.convert("RGBA")

def count_bbox(mask):
    return {"pixels": int(mask.sum()), "bbox_xyxy_exclusive": Image.fromarray(mask.astype("uint8")).getbbox()}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--staged-fixtures", type=Path, help="Optional read-only mirror of pinned inputs")
    args = p.parse_args()
    APP = Path(__file__).resolve().parents[3] if not args.staged_fixtures else Path(".")
    source = APP / "research/experiments/R051/composites/INTEGRATED"
    reports = {}
    for d in SIDES:
        names = [args.staged_fixtures / f"{d}-{f}" if args.staged_fixtures else source / d / f for f in ("F01", "F08")]
        read = [n.with_suffix(".png") for n in names]
        recipes = [n.with_suffix(".json") for n in names]
        a, b = [json.loads(p.read_bytes()) for p in recipes]
        assert [a["frame"], b["frame"]] == ["F01","F08"] and a["direction"] == b["direction"] == d
        assert sha(read[0]) == a["final_sha256"] and sha(read[1]) == b["final_sha256"]
        assert read[0].read_bytes() == read[1].read_bytes() and a["layers"] == b["layers"]
        assert a["pivot"] == b["pivot"] and a["canvas"] == b["canvas"]
        im = rgba(read[0]); pixels = np.array(im); alpha = pixels[:,:,3]
        reports[d] = {"same_frame_bytes": True, "same_ordered_layers": True,
                      "f01_png_sha256": sha(read[0]), "f08_png_sha256": sha(read[1]),
                      "recipe_sha256": [sha(p) for p in recipes],
                      "canvas": a["canvas"], "pivot_xy": a["pivot"],
                      "alpha_thresholds": {t: count_bbox(alpha >= t) for t in (1,2,16,128)}}
        if d != "NW": continue
        x0,y0,x1,y1 = reports[d]["alpha_thresholds"][2]["bbox_xyxy_exclusive"]
        outside = alpha > 0
        outside[y0:y1, x0:x1] = False
        composed = Image.new("RGBA", im.size)
        donors = {}
        for i, layer in enumerate(a["layers"]):
            path = args.staged_fixtures / f"NW-layer-{i}.png" if args.staged_fixtures else APP / layer["source"].replace("evidence/", "research/", 1)
            assert sha(path) == layer["sha256"] and layer["paste_xy"] == [0, 0]
            img = rgba(path)
            donors[layer["id"]] = {"count": int((np.array(img)[:,:,3][outside] > 0).sum()), "sha256": sha(path)}
            composed.alpha_composite(img)
        assert composed.tobytes() == im.tobytes()
        assert (alpha[outside] == 1).all()
        reports[d]["outside_alpha_ge_2_bbox"] = {"alpha_1_pixels": int(outside.sum()),
              "contributors": donors, "rgba_replay_diff_pixels": 0}
    assert len({tuple(r["pivot_xy"]) for r in reports.values()}) == 1
    print(json.dumps({"base_commit": BASE, "pillow": pillow_version, "numpy": np.__version__,
                      "owner_review": {"status":"NOT_REVIEWED"},
                      "new_art_candidates":0, "image_generation_calls":0, "new_clips": 0,
                      "directions": reports}, indent=2))

if __name__ == "__main__":
    main()
