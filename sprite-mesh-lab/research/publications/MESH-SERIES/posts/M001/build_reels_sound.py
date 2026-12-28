"""Music and sword sounds of the vertical film of M001, written for it and made by tools/synth.py. 120 beats per minute, 12 bars of 2 seconds.
usage: python build_reels_sound.py <out.wav>"""
import os
import re
import subprocess
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(LAB, 'tools'), HERE]
from synth import *
from build_reels import HITS, LONG

BEAT, BAR, LOUD = (.5, 2.0, -14.0)
# one chord a bar: bass note, then the notes of the arpeggio
BARS = [(40, (64, 67, 71, 76)), (40, (64, 66, 71, 78)), (36, (64, 67, 72, 76)), (38, (62, 66, 69, 74)), (40, (64, 67, 71, 76)), (43, (62, 67, 71, 74)),
        (38, (62, 66, 69, 78)), (33, (57, 60, 64, 69)), (35, (59, 62, 66, 71)), (36, (64, 67, 72, 76)), (40, (64, 67, 71, 76)), (43, (62, 67, 71, 79))]
STEPS = (0, 2, 1, 3, 2, 1, 3, 2, 0, 3, 2, 1, 3, 1, 2, 3)      # order of the arpeggio in sixteenths
TUNE = {4: ((0, 83), (1.5, 81), (2, 79), (3, 78)), 5: ((0, 79), (1.5, 78), (2, 74), (3, 71)), 6: ((0, 74), (1, 76), (2, 78), (3.5, 81)),
        10: ((0, 83), (1.5, 81), (2, 86), (3, 83)), 11: ((0, 81), (1, 79), (2, 83))}
QUIET, HALF = ({2, 7}, {0, 1, 3, 8})      # bars without drums, bars with the light set


def music():
    drums, tones = (np.zeros((N(LONG), 2)), np.zeros((N(LONG), 2)))
    duck = np.ones(N(LONG))
    for b, (low, notes) in enumerate(BARS):
        t0 = b * BAR
        last = b == 11
        full = b not in QUIET and b not in HALF
        for i in range(16):
            at = t0 + i * BEAT / 4
            if last and at >= t0 + 1.0:
                break
            n = notes[STEPS[i]] + (12 if full and i % 8 == 6 else 0)
            put(tones, pluck(n, .30, .25 if b % 2 else .125), at, -16 + (2 if i % 4 == 0 else 0) - (5 if b == 7 else 0), .45 * np.sin(i * 1.7))
        put(tones, pad([notes[0] - 12, notes[1] - 12, notes[2] - 12], BAR + .1, 900 if b == 7 else 1700, b), t0, -17 if b != 7 else -15)
        for i in range(8):
            at = t0 + i * BEAT / 2
            if last and at >= t0 + 1.0 or (b in QUIET and i % 8) or (b in HALF and i % 2):
                continue
            put(tones, bass(low + (12 if full and i % 4 == 3 else 0), .22 if b not in QUIET else 1.2), at, -9 if full else -11)
        for d, n in TUNE.get(b, ()):
            put(tones, pluck(n, .5, .5, 4200), t0 + d * BEAT, -12, -.12)
        for i in range(4):
            at = t0 + i * BEAT
            if last and at >= t0 + 1.0 or b in QUIET:
                continue
            put(drums, kick(), at, -5 if full else -8)
            duck[N(at):N(at) + N(.16)] = np.minimum(duck[N(at):N(at) + N(.16)], .55 + .45 * np.linspace(0, 1, N(.16)))[:len(duck) - N(at)]
            if full:
                put(drums, clap(3 + i), at, -13) if i % 2 else None
                put(drums, hat(50 + i, open_=i == 3), at + BEAT / 2, -17, .25)
            put(drums, hat(60 + i), at + (BEAT / 4 if full else BEAT / 2), -22 if full else -20, -.3)
    end = pad([55, 62, 67, 71], 1.0, 3000, 90)
    put(tones, end * np.exp(-T(1.0) / .55), 23.0, -8)
    put(tones, bass(31, .9) * np.exp(-T(.9) / .4), 23.0, -8)
    put(drums, kick(), 23.0, -4)
    for i, n in enumerate((67, 71, 74, 79, 83)):
        put(tones, pluck(n, .8, .25, 6000), 23.0 + i * .045, -13, -.4 + .2 * i)
    return tones * duck[:, None] + drums


def effects():
    s = np.zeros((N(LONG), 2))
    for i, (h, who) in enumerate(HITS):
        crowd = len(who.split()) > 1 or who == 'ALL'
        put(s, swish(.46, .5, 380, 4600, 11 + i, 1.0), h - .23, -5 if crowd else -6, {'W': -.25, 'E': .2, 'NE': .2}.get(who, 0))
        put(s, swish(.30, .5, 1400, 7600, 31 + i, 1.0), h - .15, -14, .3 if i % 2 else -.3)
        if crowd:
            for k in (-1, 1):
                put(s, swish(.42, .5, 300, 3600, 51 + i + k, 1.0), h - .21 + .02 * k, -12, .7 * k)
        put(s, ring(.9, 1480 if i % 2 else 1660, 17 + i), h + .012, -20 if not crowd else -18, .15)
    for t, d in ((.5, 0), (1.0, 7), (2.5, 0), (3.0, 7)):
        put(s, blip(76 + d, .16), t, -13)
    for i, t in enumerate((5.0, 5.125, 5.25, 5.375)):
        put(s, snip(23 + i), t, -8, (-.5, .4, -.2, .5)[i])
    put(s, swish(.34, .35, 500, 2600, 71, 1.0), 6.0, -14)
    put(s, swish(.40, .7, 300, 1800, 72, 1.0), 7.0, -13)
    put(s, rise(1.0), 6.9, -12)
    put(s, no(), 14.5, -9)
    put(s, blip(57, .2), 15.0, -10)
    for t in (10.0, 11.0, 12.0, 20.0):
        put(s, swish(.22, .4, 700, 3000, 80 + int(t), 1.0), t - .06, -17)
    return s


def mix():
    """the music steps back for a moment at every slash"""
    t = T(LONG)
    dip = np.zeros(len(t))
    for h, _ in HITS:
        dip = np.maximum(dip, np.exp(-((t - h) / .13) ** 2))
    return room(music(), .6, .12) * db(-1.5 - 5 * dip)[:, None] + room(effects(), .8, .22) * db(5.5)


def loudness(path):
    """integrated loudness and true peak, measured by ffmpeg"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = r[r.rindex('Summary:'):]
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', tail).group(1)), float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', tail).group(1))


def main():
    dst = sys.argv[1]
    x = mix()
    x = x - x.mean(0)
    x[-N(.03):] *= np.linspace(1, 0, N(.03))[:, None]
    gain = 0.0
    for _ in range(5):
        save(dst, limit(x * db(gain)))
        i, peak = loudness(dst)
        if abs(i - LOUD) < .15:
            break
        gain += LOUD - i
    print(f'{i} LUFS, true peak {peak} dB')


if __name__ == '__main__':
    main()
