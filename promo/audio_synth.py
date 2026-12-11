"""Synthesized soundtrack + SFX for the Cosmo 9D promo (no external samples)."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000


def env_exp(n, decay):
    t = np.arange(n) / SR
    return np.exp(-t / decay)


def lowpass(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)


def highpass(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def bandsweep_noise(dur, f0, f1, q=1.5, seed=0):
    """Noise through a sweeping band-pass (whoosh)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    blk = 1024
    for i in range(0, n, blk):
        frac = i / n
        fc = f0 * (f1 / f0) ** frac
        lo, hi = fc / (1 + 1 / q), min(fc * (1 + 1 / q), SR / 2 - 100)
        sos = butter(2, [lo, hi], 'band', fs=SR, output='sos')
        seg = noise[max(0, i - 2048):i + blk]
        out[i:i + blk] = sosfilt(sos, seg)[-len(out[i:i + blk]):]
    return out


def kick(n=int(0.45 * SR)):
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.18) * 1.0 + 0.3 * np.sin(ph * 2) * np.exp(-t / 0.02)


def hat(seed, n=int(0.06 * SR)):
    rng = np.random.default_rng(seed)
    return highpass(rng.standard_normal(n), 7000) * env_exp(n, 0.015) * 0.35


def snare(seed, n=int(0.25 * SR)):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    nz = highpass(rng.standard_normal(n), 1500) * np.exp(-t / 0.09)
    return 0.4 * body + 0.6 * nz


def saw(freq, n, detune=(0, 0.06, -0.07)):
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in detune:
        f = freq * 2 ** (d / 12)
        out += 2 * ((t * f) % 1.0) - 1
    return out / len(detune)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[:j - i]


def music(total, bpm=124):
    """Driving cosmic synth track. Intro (0-3s) is a riser, drop at 3s."""
    n = int(total * SR)
    mix = np.zeros(n)
    beat = 60 / bpm
    drop = 3.0
    # progression in A minor: Am F C G
    prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [67, 71, 74])]
    bar = 4 * beat
    # pad throughout
    t0 = 0.0
    k = 0
    while t0 < total:
        root, chord = prog[k % 4]
        ln = int(bar * SR)
        pad = sum(saw(note(m), ln) for m in chord) / 3
        pad = lowpass(pad, 1800 if t0 >= drop else 700)
        a = np.minimum(1, np.arange(ln) / (0.3 * SR)) * np.minimum(1, (ln - np.arange(ln)) / (0.2 * SR))
        add(mix, pad * a * 0.10, t0)
        t0 += bar
        k += 1
    # intro riser
    ris = bandsweep_noise(drop, 300, 9000, seed=1) * np.linspace(0, 1, int(drop * SR)) ** 2
    add(mix, ris * 0.35, 0)
    # drums + bass from drop until the final hit
    end_groove = total - 4.6
    i = 0
    t = drop
    while t < end_groove:
        add(mix, kick() * 0.85, t)
        if i % 2 == 1:
            add(mix, snare(i) * 0.35, t)
        add(mix, hat(i), t + beat / 2)
        add(mix, hat(i + 99) * 0.6, t + beat / 4 * 3)
        # offbeat bass
        root = prog[int((t - drop) / bar) % 4][0]
        bl = int(beat / 2 * SR)
        b = lowpass(saw(note(root - 12), bl, (0, 0.1)), 500) * env_exp(bl, 0.12)
        add(mix, b * 0.45, t + beat / 2)
        t += beat
        i += 1
    # breakdown riser into final
    rr = 2.0
    ris2 = bandsweep_noise(rr, 400, 10000, seed=7) * np.linspace(0, 1, int(rr * SR)) ** 2
    add(mix, ris2 * 0.3, end_groove - rr + 0.3)
    # final big chord
    fl = int(4.6 * SR)
    fin = sum(saw(note(m), fl) for m in [57, 64, 69, 72, 76, 81]) / 6
    fin = lowpass(fin, 2500) * env_exp(fl, 1.8)
    add(mix, fin * 0.25, end_groove)
    add(mix, kick() * 1.0, end_groove)
    return mix


def sfx_track(total, events):
    n = int(total * SR)
    mix = np.zeros(n)
    for kind, at in events:
        if kind == 'whoosh':          # ticket flies toward viewer
            d = 1.3
            w = bandsweep_noise(d, 250, 6000, q=2, seed=3)
            e = np.sin(np.linspace(0, np.pi, len(w))) ** 1.5
            add(mix, w * e * 1.1, at)
        elif kind == 'swoosh':        # short cut transition
            d = 0.35
            w = bandsweep_noise(d, 3000, 700, q=1.2, seed=int(at * 10))
            e = np.sin(np.linspace(0, np.pi, len(w)))
            add(mix, w * e * 0.5, at - 0.15)
        elif kind == 'impact':        # flash transition
            ln = int(1.5 * SR)
            tt = np.arange(ln) / SR
            boom = np.sin(2 * np.pi * np.cumsum(35 + 60 * np.exp(-tt / 0.1)) / SR) * np.exp(-tt / 0.5)
            nz = lowpass(np.random.default_rng(5).standard_normal(ln), 3000) * np.exp(-tt / 0.15)
            add(mix, boom * 0.9 + nz * 0.4, at)
        elif kind == 'portal':        # shimmering portal opening
            ln = int(1.6 * SR)
            tt = np.arange(ln) / SR
            s = np.zeros(ln)
            for f in [880, 1320, 1760, 2640]:
                s += np.sin(2 * np.pi * f * tt + 3 * np.sin(2 * np.pi * 6 * tt))
            s *= np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - 0.6) / 0.5) * 0.06
            add(mix, s, at)
        elif kind == 'pop':           # text pop-in
            ln = int(0.12 * SR)
            tt = np.arange(ln) / SR
            add(mix, np.sin(2 * np.pi * (900 + 1500 * tt / 0.12) * tt) * np.exp(-tt / 0.03) * 0.25, at)
    return mix


def save(path, x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    wavfile.write(path, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
