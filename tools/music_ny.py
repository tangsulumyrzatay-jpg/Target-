"""Original festive New-Year bed (celesta/bells, pizzicato bass, sleigh shaker, soft kick) + soft chime SFX."""
import sys, json, wave
import numpy as np
S, OUTDIR, TOTAL = sys.argv[1], sys.argv[2], float(sys.argv[3])
EVENTS = json.loads(sys.argv[4])
SR = 48000; N = int(TOTAL * SR) + 2 * SR
rng = np.random.default_rng(3)
BPM = 104; beat = 60 / BPM
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
L = np.zeros(N); R = np.zeros(N)

def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or j <= i: return
    L[i:j] += sig[:j - i] * g * (1 - pan) ** 0.5; R[i:j] += sig[:j - i] * g * (1 + pan) ** 0.5

def bell(m, dur, bright=1.0):          # celesta / glockenspiel-like additive tone
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    s = (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.0)
         + 0.45 * bright * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 5.0)
         + 0.22 * bright * np.sin(2 * np.pi * f * 3.01 * tt) * np.exp(-tt * 8.0)
         + 0.10 * bright * np.sin(2 * np.pi * f * 5.43 * tt) * np.exp(-tt * 12.0))
    s *= np.minimum(1, tt / 0.003)
    return s

def pluck(m, dur):                      # pizzicato-ish bass
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    s = sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.3 for k in range(1, 6)) * np.exp(-tt * 7)
    return s * np.minimum(1, tt / 0.004)

def pad(ms, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * hz(m) * tt + 0.3 * np.sin(2 * np.pi * 4.5 * tt)) for m in ms) / len(ms)
    e = np.minimum(1, tt / 0.5) * np.minimum(1, (dur - tt) / 0.5)
    return s * e

# C - Am - F - G (two bars each), original melody on C major pentatonic
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
roots = [48, 45, 41, 43]
mel = [[76, 79, 81, 79, 76, 74, 72, 74], [72, 76, 74, 72, 69, 72, 74, 76],
       [77, 76, 74, 72, 74, 76, 79, 77], [79, 81, 79, 76, 74, 72, 74, 79]]
bar = 4 * beat
for b in range(int(TOTAL / bar) + 2):
    t0 = b * bar; c = (b // 2) % 4
    if b % 2 == 0: add(pad(chords[c], 2 * bar), t0, 0, 0.18)
    for k in range(4):                                                    # bass on beats 1 & 3, fifth on 2 & 4
        add(pluck(roots[c] + (0 if k % 2 == 0 else 7), 0.5), t0 + k * beat, -0.1, 0.32)
    notes = mel[c] if b % 2 == 0 else mel[c][::-1]
    for k, m in enumerate(notes):                                         # celesta eighths
        if b < 1 and k < 4: continue
        add(bell(m, 1.2, 0.8), t0 + k * beat / 2, 0.35 if k % 2 else -0.35, 0.13)
    for k in range(8):                                                    # sleigh shaker on eighths
        nh = int(0.07 * SR); tt = np.arange(nh) / SR
        sh = np.diff(rng.standard_normal(nh + 1)) * np.exp(-tt * 45) * (1.0 if k % 2 else 0.6)
        add(sh, t0 + k * beat / 2, 0.25, 0.05)
    if b >= 1:
        for k in (0, 2):                                                  # soft kick
            nk = int(0.3 * SR); tt = np.arange(nk) / SR
            f = 50 + 70 * np.exp(-tt * 28)
            add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10), t0 + k * beat, 0, 0.35)
    if b % 4 == 0:                                                        # sparkle bell at phrase start
        for k, m in enumerate([84, 88, 91]): add(bell(m, 1.6), t0 + k * 0.06, 0.5, 0.06)

mus = np.stack([L, R], 1)[:int(TOTAL * SR)]
fi, fo = int(0.3 * SR), int(1.5 * SR)
mus[:fi] *= np.linspace(0, 1, fi)[:, None]; mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
mus /= np.abs(mus).max() + 1e-9; mus *= 0.7

sfx = np.zeros((int(TOTAL * SR), 2))
for t, kind in EVENTS:
    i = int(t * SR)
    if kind == "tick":
        s = bell(91, 0.6, 0.6) * 0.5
    else:
        n = int(0.4 * SR); tt = np.arange(n) / SR
        s = (bell(96, 0.4, 0.3) * 0.25 + bell(100, 0.4, 0.3) * 0.2)[:n]
        s[: len(s)] += 0
    j = min(len(sfx), i + len(s)); sfx[i:j] += (s[:j - i] * 0.5)[:, None]
sfx /= max(1.0, np.abs(sfx).max())

def wr(path, x):
    x = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
wr(f"{OUTDIR}/music.wav", mus); wr(f"{OUTDIR}/sfx.wav", sfx)
print("ok")
