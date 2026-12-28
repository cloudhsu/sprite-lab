"""Small instruments and sword sounds made from nothing but numpy: no recording, no sample, no borrowed tune.
A track is a float array of shape (n, 2) at 48 kHz. put() adds a sound at a time in seconds with a level in dB and a place from -1 (left) to 1."""
import wave
import numpy as np

SR = 48000
N = lambda s: max(1, int(round(s * SR)))
T = lambda s: np.arange(N(s)) / SR
hz = lambda note: 440.0 * 2 ** ((note - 69) / 12)      # MIDI number to frequency
db = lambda v: 10 ** (v / 20)


def band(x, lo=None, hi=None, soft=.35):
    """filter in the frequency domain with soft edges"""
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    g = np.ones(len(f))
    if lo:
        g /= 1 + np.exp(np.clip(-np.log(f / lo) / soft * 4, -60, 60))
    if hi:
        g /= 1 + np.exp(np.clip(np.log(f / hi) / soft * 4, -60, 60))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def shape(n, attack, release, curve=1.0):
    """rise and fall with straight attack and curved release, seconds"""
    e = np.ones(n)
    a, r = (min(n, N(attack)), min(n, N(release)))
    e[:a] = np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r) ** curve
    return e


def saw(f, s, voices=1, spread=.004, seed=0):
    """band limited saw by adding partials; several slightly detuned voices make it wide"""
    t, out = (T(s), 0)
    rng = np.random.default_rng(seed)
    for v in range(voices):
        f1 = f * (1 + spread * (v - (voices - 1) / 2))
        ph = rng.random() * 2 * np.pi
        k = np.arange(1, max(2, min(60, int(9000 / f1))))
        out = out + sum(np.sin(2 * np.pi * f1 * q * t + ph * q) / q for q in k)
    return out / voices * .6


def pulse(f, s, duty=.25):
    """the square tone of old game machines, band limited"""
    t = T(s)
    k = np.arange(1, max(2, min(40, int(11000 / f))))
    return sum(np.sin(np.pi * q * duty) * np.cos(2 * np.pi * f * q * t) / q for q in k) * .8


def pluck(note, s=.32, duty=.25, bright=5200):
    x = pulse(hz(note), s, duty) * np.exp(-T(s) / (s * .32))
    return band(x, 120, bright) * shape(N(s), .002, .03)


def bass(note, s=.24):
    x = band(saw(hz(note), s, 2, .006, note), None, 620) + .7 * np.sin(2 * np.pi * hz(note) * T(s))
    return x * shape(N(s), .004, min(.09, s / 2)) * .8


def pad(notes, s, bright=1500, seed=1):
    x = sum(saw(hz(n), s, 3, .007, seed + i) for i, n in enumerate(notes)) / len(notes)
    return band(x, 160, bright) * shape(N(s), min(.12, s / 4), min(.35, s / 3))


def kick(s=.26):
    t = T(s)
    f = 48 + 120 * np.exp(-t / .028)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .085) + .25 * np.exp(-t / .0025) * np.sin(2 * np.pi * 1800 * t)


def clap(seed=3, s=.2):
    t, rng = (T(s), np.random.default_rng(seed))
    e = sum(np.exp(-np.clip(t - d, 0, None) / w) * (t >= d) for d, w in ((0, .006), (.011, .006), (.022, .055))) / 1.6
    return band(rng.normal(size=N(s)), 900, 6500) * e * .7


def hat(seed=5, s=.05, open_=False):
    s = .16 if open_ else s
    return band(np.random.default_rng(seed).normal(size=N(s)), 7200, None) * np.exp(-T(s) / (.05 if open_ else .012)) * .5


def swish(s=.46, peak=.5, low=420, high=4300, seed=11, body=1.0):
    """a blade through air: noise whose colour rises to the fastest moment (at peak of its length) and falls again"""
    n, rng = (N(s), np.random.default_rng(seed))
    x = np.linspace(0, 1, n)
    v = np.where(x < peak, x / peak, (1 - x) / (1 - peak)) ** 2.1
    out = np.zeros(n)
    bands = np.geomspace(low, high * 1.6, 14)
    noise = rng.normal(size=n)
    centre = low * (high / low) ** v
    for f in bands:
        out += band(noise, f / 1.22, f * 1.22, .12) * np.exp(-(np.log(centre / f) / .38) ** 2)
    out *= v ** 1.3
    return out / np.abs(out).max() * body


def ring(s=.9, base=1480, seed=17):
    """thin steel after the cut: partials that do not fit one another"""
    t, rng = (T(s), np.random.default_rng(seed))
    return sum(a * np.sin(2 * np.pi * base * r * t + rng.random() * 6.28) * np.exp(-t / (s * d)) for r, a, d in ((1, .5, .32), (1.51, .38, .26), (2.27, .3, .18), (3.13, .22, .12), (4.39, .15, .08))) * shape(N(s), .003, .05) * .6


def snip(seed=23):
    """scissors: two short bites and a scrape of metal"""
    s = .13
    t, rng = (T(s), np.random.default_rng(seed))
    e = np.exp(-t / .004) + .8 * np.exp(-np.clip(t - .052, 0, None) / .005) * (t >= .052) + .16 * np.sin(np.pi * np.clip(t / .06, 0, 1))
    return band(rng.normal(size=N(s)), 2300, 11000) * e * .8


def blip(note, s=.12):
    return np.sin(2 * np.pi * hz(note) * T(s)) * np.exp(-T(s) / .035) * shape(N(s), .002, .02)


def no(s=.42):
    """two falling low tones: this does not work"""
    a, b = (pulse(hz(50), s / 2, .5), pulse(hz(45), s / 2, .5))
    return band(np.concatenate([a * shape(len(a), .004, .04), b * shape(len(b), .004, .12)]), 90, 1500) * .8


def rise(s, seed=31):
    n = N(s)
    x = np.linspace(0, 1, n)
    noise = np.random.default_rng(seed).normal(size=n)
    return sum(band(noise, f / 1.3, f * 1.3, .15) * np.exp(-(np.log(300 * 24 ** x / f) / .4) ** 2) for f in np.geomspace(300, 7200, 10)) * x ** 2 * .5


def put(track, x, at, level=0.0, place=0.0):
    i = int(round(at * SR))
    if i < 0:
        x, i = (x[-i:], 0)
    x = x[:max(0, len(track) - i)]
    g = db(level)
    a = (place + 1) * np.pi / 4
    track[i:i + len(x), 0] += x * g * np.cos(a) * 1.414
    track[i:i + len(x), 1] += x * g * np.sin(a) * 1.414


def room(track, s=.7, amount=.16, seed=41):
    """short soft room, different noise left and right"""
    n = N(s)
    rng = np.random.default_rng(seed)
    out = track.copy()
    m = len(track) + n
    for c in (0, 1):
        ir = band(rng.normal(size=n), 300, 5200) * np.exp(-T(s) / (s * .22))
        ir /= np.sqrt((ir ** 2).sum())
        out[:, c] += amount * np.fft.irfft(np.fft.rfft(track.mean(1) * .5 + track[:, c] * .5, m) * np.fft.rfft(ir, m), m)[:len(track)]
    return out


def limit(track, ceiling=-1.5, look=.004):
    """turns peaks down before they come, so that nothing is cut flat; peaks are looked for between the samples too"""
    c = db(ceiling)
    up = np.zeros(len(track))
    for ch in (0, 1):
        f = np.fft.rfft(track[:, ch])
        four = np.fft.irfft(np.concatenate([f, np.zeros(2 * len(track) + 1 - len(f))]), 4 * len(track)) * 4
        up = np.maximum(up, np.abs(four).reshape(-1, 4).max(1))
    need = np.minimum(1, c / np.maximum(up, 1e-9))
    w = N(look)
    p = np.pad(need, (w, w), 'edge')
    low = np.lib.stride_tricks.sliding_window_view(p, 2 * w + 1).min(1)
    k = np.hanning(2 * w + 1)
    g = np.convolve(np.pad(low, (w, w), 'edge'), k / k.sum(), 'valid')
    return track * np.minimum(g, need)[:, None]


def save(path, track):
    x = (np.clip(track, -1, 1) * 32767).round().astype('<i2')
    with wave.open(path, 'wb') as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(x.tobytes())
