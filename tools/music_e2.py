"""Synthesised game-style (synthwave) bed + soft UI SFX. Writes music.wav and sfx.wav (48 kHz stereo)."""
import sys, json, wave
import numpy as np
S, TOTAL = sys.argv[1], float(sys.argv[2])
EVENTS = json.loads(sys.argv[3])     # [[t, kind], ...] master seconds
SR = 48000; N = int(TOTAL * SR) + SR
rng = np.random.default_rng(7)
BPM = 118; beat = 60 / BPM

def env(n, a, d):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d); return e

def lp(x, a):                       # one-pole low-pass
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y

def saw(f, n, det=0.0):
    t = np.arange(n) / SR
    return sum(2 * ((t * f * (1 + d)) % 1) - 1 for d in (-det, 0, det)) / 3

L = np.zeros(N); R = np.zeros(N)
def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    L[i:j] += sig[:j - i] * g * (1 - pan) ** 0.5; R[i:j] += sig[:j - i] * g * (1 + pan) ** 0.5

# chords Am - F - C - G (one bar each)
roots = [57, 53, 48, 55]
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
bars = int(TOTAL / (4 * beat)) + 2
for b in range(bars):
    t0 = b * 4 * beat; c = b % 4
    # pad (soft, low-passed detuned saws)
    n = int(4 * beat * SR)
    pad = sum(saw(hz(m), n, 0.004) for m in chords[c]) / 3
    pad = lp(pad, 0.035) * env(n, 0.4, 6.0)
    add(pad, t0, -0.3, 0.16); add(pad, t0, 0.3, 0.16)
    for k in range(8):                                 # bass eighths
        tb = t0 + k * beat / 2; nb = int(beat / 2 * SR * 0.9)
        bs = lp(saw(hz(roots[c] - 12), nb), 0.08) * env(nb, 0.005, 0.18)
        add(bs, tb, 0, 0.30)
    arp = [chords[c][i % 3] + 12 * (i // 3 % 2) for i in range(16)]   # 16th arp
    for k, m in enumerate(arp):
        ta = t0 + k * beat / 4; na = int(beat / 4 * SR)
        tt = np.arange(na) / SR
        sq = np.sign(np.sin(2 * np.pi * hz(m + 12) * tt)) * 0.5 + np.sin(2 * np.pi * hz(m + 12) * tt) * 0.5
        add(lp(sq, 0.12) * env(na, 0.002, 0.07), ta, 0.5 if k % 2 else -0.5, 0.06)
    for k in range(4):                                 # kick + hats + clap
        tk = t0 + k * beat; nk = int(0.35 * SR); tt = np.arange(nk) / SR
        f = 45 + 90 * np.exp(-tt * 30)
        add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9), tk, 0, 0.55)
        nh = int(0.05 * SR)
        hat = np.diff(rng.standard_normal(nh + 1)) * env(nh, 0.001, 0.015)
        add(hat, tk + beat / 2, 0.2, 0.07)
        if k in (1, 3):
            nc = int(0.18 * SR)
            add(lp(rng.standard_normal(nc), 0.4) * env(nc, 0.002, 0.05), tk, 0, 0.12)

mus = np.stack([L, R], 1)[:int(TOTAL * SR)]
fi, fo = int(0.25 * SR), int(1.2 * SR)
mus[:fi] *= np.linspace(0, 1, fi)[:, None]; mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
mus /= np.abs(mus).max() + 1e-9; mus *= 0.7

# soft SFX: tick for UI text, airy swish for scene changes to white UI
sfx = np.zeros((int(TOTAL * SR), 2))
for t, kind in EVENTS:
    i = int(t * SR)
    if kind == "tick":
        n = int(0.09 * SR); tt = np.arange(n) / SR
        s = np.sin(2 * np.pi * 1550 * tt) * np.exp(-tt * 55) * 0.5 + np.sin(2 * np.pi * 780 * tt) * np.exp(-tt * 40) * 0.3
    else:
        n = int(0.35 * SR); tt = np.arange(n) / SR
        s = lp(rng.standard_normal(n), 0.06) * np.sin(np.pi * tt / tt[-1]) ** 2 * 1.4
    j = min(len(sfx), i + n); sfx[i:j] += (s[:j - i] * 0.5)[:, None]
sfx /= max(1.0, np.abs(sfx).max())

def wr(path, x):
    x = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
wr(f"{S}/e2/aud/music.wav", mus); wr(f"{S}/e2/aud/sfx.wav", sfx)
print("ok", mus.shape)
