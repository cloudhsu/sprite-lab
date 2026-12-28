"""Reads both films of M001 back from the finished files. usage: python check_films.py [--write checks.json]
Pictures: count, length, black or frozen ends. Sound: loudness, peak, clipped samples, where it ends. Slashes: when the picture moves most and when the
blade sound is strongest, both against the planned moment. It says nothing about whether the film looks good or sounds good."""
import json
import os
import re
import subprocess
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(LAB, 'tools'), HERE]
from build_reels import HITS
from build_reels_sound import loudness

RATE = 48000


def pictures(path, w, h, fps=None):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', path, '-vf', (f'fps={fps},' if fps else '') + f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'])
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def main():
    from pathlib import Path
    folder = next((Path(LAB) / 'devlogs').glob('M001_*'))
    diary, reels = (str(folder / '影片日誌_720p.mp4'), str(folder / '直式Reels_720p.mp4'))
    out = {}
    a = pictures(diary, 160, 90, 10)
    out['diary'] = {'pictures_read_at_10fps': len(a), 'black_pictures': int((a.mean((1, 2)) < 16).sum()), 'last_picture_brightness': round(float(a[-1].mean()), 1)}
    v = pictures(reels, 180, 320)
    move = np.r_[0, np.abs(np.diff(v, axis=0)).mean((1, 2))]
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', reels, '-f', 'f32le', '-ac', '2', '-ar', str(RATE), '-']), np.float32).reshape(-1, 2)
    lufs, peak = loudness(reels)
    level = lambda q: round(float(20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)), 1)
    f = np.fft.rfft(x.mean(1))
    hz = np.fft.rfftfreq(len(x), 1 / RATE)
    blade = np.convolve(np.fft.irfft(f * ((hz > 1500) & (hz < 7600)), len(x)) ** 2, np.ones(1920) / 1920, 'same')
    out['reels'] = {'pictures': len(v), 'black_pictures': int((v.mean((1, 2)) < 8).sum()), 'sound_seconds': round(len(x) / RATE, 3), 'loudness_LUFS': lufs, 'true_peak_dB': peak,
                    'samples_at_full_scale': int((np.abs(x) >= .9999).sum()), 'offset': round(float(np.abs(x.mean(0)).max()), 5),
                    'level_dB_of_the_last_four_quarter_seconds': [level(x[-RATE // 4 * k:len(x) - RATE // 4 * (k - 1)]) for k in (4, 3, 2, 1)], 'slashes': []}
    for t, who in HITS:
        i = round(t * 30)
        w = np.arange(i - 4, i + 6)
        w = w[(w > 0) & (w < len(v))]
        s = np.arange(round((t - .2) * RATE), min(len(x), round((t + .25) * RATE)))
        out['reels']['slashes'].append({'at': t, 'who': who, 'picture_moves_most_ms': round(float(w[move[w].argmax()] / 30 - t) * 1000), 'sound_strongest_ms': round(float(s[blade[s].argmax()] / RATE - t) * 1000),
                                        'sound_over_the_second_around_dB': round(float(10 * np.log10(blade[s].max() / np.median(blade[max(0, s[0] - RATE // 3):s[-1] + RATE // 3]))), 1)})
    text = json.dumps(out, ensure_ascii=False, indent=2)
    print(text)
    if '--write' in sys.argv:
        open(sys.argv[sys.argv.index('--write') + 1], 'w', encoding='utf-8', newline='\n').write(text + '\n')


if __name__ == '__main__':
    main()
