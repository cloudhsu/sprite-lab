"""Read-only raw inspection; no cleanup, fitting or source overwrite.

Fixed whole-canvas display normalization is diagnostic only. It is not a fit to
the component bounding box, and none of these boards is a production sprite.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
FONT = ImageFont.truetype("C:/Windows/Fonts/msjh.ttc", 22)
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def image_save(path, value):
    if path.exists():
        raise FileExistsError(path)
    value.save(path)


def main():
    report = {"id": "R026-RAW-PIXEL-CHECK", "image_mutation": False,
              "art_or_anatomy_certified": False, "groups": {}}
    contract = json.loads((BASE / "contracts/trial-v1.json").read_text(encoding="utf-8"))
    panels = [("3D target / guide only", Image.open(BASE / "inputs/01-RIGHT-target1024.png").convert("RGBA"))]
    for group in "AE":
        path = BASE / "attempts" / f"R026-SE-F03-RIGHT-{group}-A01/raw.png"
        original = Image.open(path)
        image = original.convert("RGBA")
        pixels = np.asarray(image)
        alpha = pixels[:, :, 3]
        visible = alpha > 0
        ys, xs = np.nonzero(visible)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if len(xs) else None
        row = {"raw_sha256": sha(path), "mode": original.mode, "size": list(image.size),
               "square": image.width == image.height, "bbox_alpha_gt0": bbox,
               "transparent_pixels": int(np.count_nonzero(alpha == 0)),
               "fractional_alpha_pixels": int(np.count_nonzero((alpha > 0) & (alpha < 255))),
               "opaque_pixels": int(np.count_nonzero(alpha == 255)),
               "edge_visible_pixels": int(np.count_nonzero(alpha[0])) + int(np.count_nonzero(alpha[-1]))
                                      + int(np.count_nonzero(alpha[1:-1, 0])) + int(np.count_nonzero(alpha[1:-1, -1])),
               "source_geometry": "PENDING_ACTUAL_OBSERVATIONS", "handedness": "NOT_YET_REVIEWED",
               "alpha_counts_are_not_halo_truth": True}
        report["groups"][group] = row
        if not row["square"]:
            raise ValueError("Contract square normalization cannot apply to non-square raw")
        space = contract["coordinate_mapping"][group]
        normalized = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
        sample = image.resize((space["side"], space["side"]), Image.Resampling.NEAREST)
        normalized.paste(sample, tuple(space["origin"]))
        row["canonical_display_inverse"] = {"origin": space["origin"], "side": space["side"], "source_bbox_used": False, "display_only": True}
        panels.append((group + " / fixed inverse", normalized))
        board = Image.new("RGBA", (1536, 610), "#f4f5ee")
        draw = ImageDraw.Draw(board)
        for i, (label, color) in enumerate([("light", "#eef2ef"), ("navy", "#202934"), ("teal", "#007f7f")]):
            bg = Image.new("RGBA", image.size, color)
            bg.alpha_composite(image)
            board.alpha_composite(bg.resize((512, 512), Image.Resampling.NEAREST), (i * 512, 48))
            draw.text((i * 512 + 12, 10), group + " / " + label, font=FONT, fill="#203e43")
        draw.text((12, 575), "Raw alpha preserved; whole canvas display only; no cleanup or component fit.", font=FONT, fill="#203e43")
        image_save(BASE / "previews" / f"{group}-raw-three-backgrounds.png", board)
    board = Image.new("RGBA", (1536, 620), "#f4f5ee")
    draw = ImageDraw.Draw(board)
    for i, (label, image) in enumerate(panels):
        bg = Image.new("RGBA", image.size, "#007f7f")
        bg.alpha_composite(image)
        board.alpha_composite(bg.resize((512, 512), Image.Resampling.NEAREST), (i * 512, 60))
        draw.text((i * 512 + 12, 16), label, font=FONT, fill="#203e43")
    draw.text((12, 585), "Predeclared inverse display, no bbox fit; native raw retained; not anatomy truth.", font=FONT, fill="#203e43")
    image_save(BASE / "previews/guide-A-E-canonical.png", board)
    save(BASE / "checks/raw-pixel-report.json", report)
    print(json.dumps({"groups": report["groups"]}))


if __name__ == "__main__":
    main()
