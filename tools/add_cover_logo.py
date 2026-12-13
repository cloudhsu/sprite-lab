"""Composite the CloudBox logo onto devlog covers (01_主題封面.png).

Owner 2026-12-13: every lab devlog cover carries the CloudBox logo; covers are
overwritten in place (Git history keeps the as-posted bytes).

Placement is one rule for all current cover families (layer light, layer dark,
pose): top-right, inside the blank band right of the series title, above the
key art. Before writing, the target box must be plain background; a box that
already shows the logo is skipped, anything else is refused, so the logo never
covers title or art and reruns are no-ops.

Usage (repo root):
  python tools/add_cover_logo.py                 # all registered series covers
  python tools/add_cover_logo.py --list covers.txt --receipt out.json
  python tools/add_cover_logo.py --check         # report only, write nothing

After writing, refresh projections: python tools/devlog_series.py --lab <lab>.
Runs on Python 3.7+ with Pillow.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LOGO = ROOT / 'shared/brand/cloudbox_logo_transparent.png'
COVER_NAME = '01_主題封面.png'
COVER_SIZE = (1080, 1350)
LOGO_HEIGHT = 150          # trimmed logo height in cover pixels
RIGHT_MARGIN = 40
TOP = 125
BLUE_PIXELS_FOR_LOGO = 500  # cloud body is strongly blue; covers' blank band is not


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registered_covers():
    registry = json.loads((ROOT / 'lab-registry.json').read_text(encoding='utf-8'))
    covers = []
    for lab in registry['labs']:
        series_path = ROOT / lab['series']
        if not series_path.exists():
            continue
        series = json.loads(series_path.read_text(encoding='utf-8'))
        for entry in series.get('entries') or []:
            cover = ROOT / lab['devlogs'] / entry['path'] / COVER_NAME
            if cover.exists():
                covers.append((lab['id'], entry['post_id'], cover))
    return covers


def prepared_logo():
    logo = Image.open(LOGO).convert('RGBA')
    logo = logo.crop(logo.getbbox())
    width = round(logo.width * LOGO_HEIGHT / logo.height)
    # Resize premultiplied so transparent pixels' colour cannot bleed into a halo.
    return logo.convert('RGBa').resize((width, LOGO_HEIGHT), Image.LANCZOS).convert('RGBA')


def apply(canvas):
    """Composite the logo onto an RGBA cover canvas in place (used by cover builders)."""
    logo = prepared_logo()
    canvas.alpha_composite(logo, dest=target_box(logo)[:2])
    return canvas


def target_box(logo):
    left = COVER_SIZE[0] - RIGHT_MARGIN - logo.width
    return (left, TOP, left + logo.width, TOP + logo.height)


def classify(cover, box):
    """Return 'blank', 'has_logo' or 'occupied' for the target box."""
    region = cover.convert('RGB').crop(box)
    pixels = list(region.getdata())
    blue = sum(1 for r, g, b in pixels if b - r > 60 and b > 150)
    if blue >= BLUE_PIXELS_FOR_LOGO:
        return 'has_logo'
    bg = cover.convert('RGB').getpixel((box[0] - 10, box[1] - 10))
    # Paper texture on the light layer family varies by up to ~36 levels.
    if all(max(abs(p[i] - bg[i]) for i in range(3)) <= 48 for p in pixels):
        return 'blank'
    return 'occupied'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--list', help='text file with one cover path per line (relative to repo root)')
    parser.add_argument('--receipt', help='write a JSON receipt with before/after hashes')
    parser.add_argument('--check', action='store_true', help='classify only; write nothing')
    args = parser.parse_args(argv)

    if args.list:
        lines = Path(args.list).read_text(encoding='utf-8').splitlines()
        covers = [(None, None, ROOT / line.strip()) for line in lines if line.strip()]
    else:
        covers = registered_covers()
    logo = prepared_logo()
    box = target_box(logo)
    rows, refused = [], 0
    for lab_id, post_id, path in covers:
        before = sha256(path)
        cover = Image.open(path)
        if cover.size != COVER_SIZE:
            state = 'wrong_size'
        else:
            state = classify(cover, box)
        row = {'lab': lab_id, 'post_id': post_id, 'cover': path.relative_to(ROOT).as_posix(),
               'state_before': state, 'sha256_before': before, 'sha256_after': before, 'written': False}
        if state == 'blank' and not args.check:
            mode = cover.mode
            out = cover.convert('RGBA')
            out.alpha_composite(logo, dest=box[:2])
            out = out.convert(mode) if mode in ('RGB', 'RGBA') else out.convert('RGB')
            pending = path.with_name(path.name + '.pending')
            out.save(pending, format='PNG')  # same encoder call as tools/build_pose_story.py
            pending.replace(path)
            row.update(sha256_after=sha256(path), written=True)
        if state in ('occupied', 'wrong_size'):
            refused += 1
        rows.append(row)
    summary = {'logo': LOGO.relative_to(ROOT).as_posix(), 'logo_sha256': sha256(LOGO), 'box': list(box),
               'covers': len(rows), 'written': sum(r['written'] for r in rows),
               'already_had_logo': sum(r['state_before'] == 'has_logo' for r in rows),
               'refused': refused, 'check': args.check}
    if args.receipt:
        Path(args.receipt).write_text(json.dumps({**summary, 'rows': rows}, ensure_ascii=False, indent=2) + '\n',
                                      encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))
    return 1 if refused else 0


if __name__ == '__main__':
    sys.exit(main())
