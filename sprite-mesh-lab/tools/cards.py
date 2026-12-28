"""Cards of the diary films of the M series from M002 on: one look, 1920x1080 drawn, 1280x720 saved, no sound."""
import json
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

HERE_ = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE_, os.path.join(HERE_, '..', '..', 'tools')]
import add_cover_logo
from story_art import *

W, H, FPS, X = (1920, 1080, 30, 110)


def put(im, fig, xy=(0, 0)):
    im.paste(fig, (round(xy[0]), round(xy[1])), fig)


def sheet(title, number, size=84):
    im = Image.new('RGB', (W, H), PAPER)
    text(im, (X, 54), f'2D 精靈圖研究｜單張原圖拆件動畫實驗-{number}', 32, TEAL)
    text(im, (W - X, 54), f'Mesh Lab · M{number:03d}', 32, TEAL, anchor='ra')
    ImageDraw.Draw(im).line([X, 112, W - X, 112], fill=LINE, width=2)
    if title:
        text(im, (X, 160), title, size, INK, 2)
    return im


def bars(im, rows, y=330, step=206, x=X):
    """points of a card: [(head, line, colour)]"""
    for i, (a, b, c) in enumerate(rows):
        ImageDraw.Draw(im).rounded_rectangle([x, y + i * step, x + 12, y + i * step + 140], 6, fill=c)
        text(im, (x + 50, y + i * step - 4), a, 60, INK, 1)
        text(im, (x + 50, y + i * step + 84), b, 44, SUB)


def faded(im, k):
    im = im.copy()
    im.putalpha(im.getchannel('A').point(lambda v: round(v * max(0.0, min(1.0, k)))))
    return im


_scene = {}


def _one(a):
    i, t = a
    return _scene[i](t).tobytes()


def film(scenes, dst, crf=20, moving_after=None):
    """scenes: [(seconds, function of the time in the scene, seconds after which the picture stands still)]"""
    _scene.update({i: s[1] for i, s in enumerate(scenes)})
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=1280:720:flags=lanczos',
                          '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-map_metadata', '-1', dst], stdin=subprocess.PIPE)
    n = 0
    with Pool(4) as pool:
        for i, (seconds, _, still) in enumerate(scenes):
            k = round(seconds * FPS)
            live = min(k, max(1, round(still * FPS) + 1))
            last = None
            for last in pool.imap(_one, [(i, j / FPS) for j in range(live)], chunksize=3):
                p.stdin.write(last)
            for _ in range(k - live):
                p.stdin.write(last)
            n += k
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg failed')
    return n


def stills(scenes, out):
    os.makedirs(out, exist_ok=True)
    for i, (seconds, f, still) in enumerate(scenes):
        f(min(seconds, still)).save(f'{out}/{i:02d}.png')
