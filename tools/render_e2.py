"""ATOM reel compositor. All times are in MASTER-AUDIO seconds (the cut voice track)."""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = sys.argv[1]                      # scratchpad dir
OUT = sys.argv[2]                    # output video (no audio)
ONLY = sys.argv[3] if len(sys.argv) > 3 else None   # optional "t0:t1" preview range
SRC = f"{S}/e2/src"
W, H, FPS = 1080, 1920, 30
F_BLACK = f"{S}/fonts/InterTight-900.ttf"
F_BOLD = f"{S}/fonts/InterTight-700.ttf"
F_ITAL = f"{S}/fonts/Playfair-Italic-600.ttf"
GOLD = (245, 194, 66); RED = (229, 38, 43); WHITE = (255, 255, 255); INK = (14, 14, 16)
SAFE = (96, 232, 984, 1393)
DELAY = 0.10                          # on-screen text never before spoken word + 0.1 s
GRADE = ("eq=contrast=1.12:saturation=0.86:gamma=0.95:brightness=-0.015,"
         "curves=master='0/0 0.10/0.05 0.5/0.47 0.9/0.93 1/1',colorbalance=bs=0.035:bm=0.01:rh=0.02")


# ---------------- audio EDL (source, in, out) -> master timeline ----------------
AUD = [("hook", 4.88, 5.32), ("hook", 5.48, 8.90), ("hook", 9.06, 9.92),
       ("body_voice", 2.78, 9.95), ("body_voice", 11.50, 14.27), ("body_voice", 14.45, 15.49), ("body_voice", 15.71, 17.98),
       ("body_voice", 20.69, 22.48), ("body_voice", 22.54, 23.89), ("body_voice", 24.04, 26.42),
       ("body_voice", 26.62, 32.52),
       ("sta", 0.98, 3.83), ("sta", 3.93, 5.14)]
TAIL = 0.60
segs, m = [], 0.0
for n, a, b in AUD:
    segs.append((n, a, b, m)); m += b - a
TOTAL = m + TAIL

def M(name, t):
    for n, a, b, m0 in segs:
        if n == name and t < b:
            return m0 + max(0.0, t - a)
    raise ValueError((name, t))

def P(src, *items):
    return [(w, M(src, t) + DELAY, k) for w, t, k in items]
PHR = [
 P("hook", ("Бұл", 4.90, 0), ("бізде", 5.50, 0), ("720", 5.98, 1), ("Гц", 6.36, 1)),
 P("hook", ("көрсететін", 7.04, 0), ("мониторымыз,", 7.56, 0)),
 P("hook", ("ал", 8.12, 0), ("бұл", 8.24, 0), ("біздің", 8.46, 0)),
 P("hook", ("ELITE", 9.08, 1), ("зонамыз", 9.44, 0)),
 P("body_voice", ("Ең", 2.83, 0), ("қуатты", 3.06, 0), ("комптарымыз", 3.50, 0)),
 P("body_voice", ("осы", 4.16, 0), ("залда", 4.54, 0)),
 P("body_voice", ("Ryzen", 4.94, 1), ("9", 5.38, 1), ("9800X3D", 5.72, 1)),
 P("body_voice", ("процессоры,", 7.86, 0)),
 P("body_voice", ("RTX", 8.64, 1), ("5070", 8.92, 1), ("видеокартасы", 11.50, 0)),
 P("body_voice", ("және", 12.36, 0), ("32", 13.06, 1), ("ГБ", 13.38, 1)),
 P("body_voice", ("жедел", 14.51, 0), ("жады", 14.80, 0), ("бар", 15.18, 0)),
 P("body_voice", ("Мына", 15.77, 0), ("үш", 15.92, 1), ("монитор —", 16.12, 0)),
 P("body_voice", ("ZOWIE,", 16.68, 1), ("600", 17.22, 1), ("Гц", 17.56, 1)),
 P("body_voice", ("Ал", 20.75, 0), ("мына", 20.85, 0), ("бір", 21.00, 0), ("орынға", 21.30, 0)),
 P("body_voice", ("ASUS", 21.68, 1), ("ROG", 22.10, 1)),
 P("body_voice", ("720", 22.60, 1), ("Гц", 22.90, 1), ("қойылған", 23.34, 0)),
 P("body_voice", ("Залда", 24.10, 0), ("сымсыз", 24.44, 1)),
 P("body_voice", ("HyperX", 24.84, 1), ("наушниктері мен", 25.40, 0)),
 P("body_voice", ("Noblechairs", 26.68, 1), ("креслосы", 27.34, 0), ("бар", 27.86, 0)),
 P("body_voice", ("720", 28.26, 1), ("Гц", 28.60, 1), ("мониторда", 29.24, 0)),
 P("body_voice", ("ойнағың", 29.82, 0), ("келсе,", 30.52, 0)),
 P("body_voice", ("дәл", 30.98, 0), ("қазір", 31.20, 0)),
 P("body_voice", ("бронь", 31.75, 1), ("жасаңыз", 32.00, 0)),
 P("sta", ("Командаңыз", 1.03, 0), ("түгел", 1.83, 0)),
 P("sta", ("дайын", 2.12, 0), ("болып", 2.38, 0), ("жатса,", 2.60, 0)),
 P("sta", ("бронь", 2.88, 1), ("жасау", 3.26, 0), ("үшін", 3.50, 0)),
 P("sta", ("WhatsApp-қа", 3.95, 1), ("жазыңыз", 4.52, 0)),
]
for i, ph in enumerate(PHR):
    start = ph[0][1]
    nxt = PHR[i + 1][0][1] if i + 1 < len(PHR) else TOTAL
    PHR[i] = (ph, start, min(nxt, ph[-1][1] + 0.9))

B = lambda t: M("body_voice", t)
st = lambda t: M("sta", t)
hk = lambda t: M("hook", t)
VID = [
 (0.0,        hk(5.48),  "cam", "hook.MOV", 4.88, 1.0, {"hooktitle": 1}),
 (hk(5.48),   hk(8.12),  "cam", "hook.MOV", 5.48, 1.0, {"hooktitle": 1}),
 (hk(8.12),   hk(9.06),  "cam", "hook.MOV", 8.12, 1.2, {"hooktitle": 1}),
 (hk(9.06),   B(2.78),   "cam", "hook.MOV", 9.06, 1.2, {"hooktitle": 1}),
 (B(2.78),    B(4.16),   "cam", "IMG_0707.MOV", 0.30, 1.0, {}),
 (B(4.16),    B(4.94),   "cam", "IMG_0719.MOV", 0.50, 1.0, {}),
 (B(4.94),    B(8.64),   "cam", "IMG_0706.MOV", 0.30, 1.0, {"card": [("RYZEN", B(4.94)), ("9", B(5.38)), ("9800X3D", B(5.72))]}),
 (B(8.64),    B(12.36),  "cam", "IMG_0710.MOV", 0.30, 1.0, {"card": [("RTX", B(8.64)), ("5070", B(8.92))]}),
 (B(12.36),   B(15.71),  "uicount", None, 0, 1.0, {"num": 32, "tn": B(13.06), "unit": "ГБ", "tu": B(13.38), "sub": "жедел жады", "ts": B(14.51)}),
 (B(15.71),   B(16.12),  "cam", "IMG_0711.MOV", 0.50, 1.0, {}),
 (B(16.12),   B(16.68),  "cam", "IMG_0717.MOV", 0.60, 1.0, {}),
 (B(16.68),   B(20.69),  "cam", "IMG_0718.MOV", 0.40, 1.0, {"card": [("ZOWIE", B(16.68)), ("600", B(17.22)), ("ГЦ", B(17.56))]}),
 (B(20.69),   B(21.68),  "cam", "IMG_0705.MOV", 0.40, 1.0, {}),
 (B(21.68),   B(22.60),  "cam", "IMG_0703.MOV", 0.40, 1.0, {"card": [("ASUS", B(21.68)), ("ROG", B(22.10))]}),
 (B(22.60),   B(24.04),  "uicount", None, 0, 1.0, {"num": 720, "tn": B(22.60), "unit": "Гц", "tu": B(22.90), "sub": None, "ts": 0}),
 (B(24.04),   B(24.84),  "cam", "IMG_0716.MOV", 0.40, 1.0, {}),
 (B(24.84),   B(26.62),  "cam", "IMG_0709.MOV", 0.40, 1.0, {"card": [("HYPERX", B(24.84))]}),
 (B(26.62),   B(28.24),  "cam", "IMG_0720.MOV", 0.40, 1.0, {"card": [("NOBLECHAIRS", B(26.68))]}),
 (B(28.24),   B(29.82),  "cam", "IMG_0704.MOV", 0.40, 1.0, {"card": [("720", B(28.26)), ("ГЦ", B(28.60))]}),
 (B(29.82),   B(30.98),  "cam", "IMG_0705.MOV", 2.00, 1.0, {}),
 (B(30.98),   st(0.98),  "cam", "IMG_0716.MOV", 2.40, 1.0, {"chips": [("БРОНЬ", B(31.75))]}),
 (st(0.98),   st(2.88),  "cam", "sta.MOV", 0.98, 1.0, {}),
 (st(2.88),   st(3.93),  "cam", "sta.MOV", 2.88, 1.2, {}),
 (st(3.93),   TOTAL,     "cam", "sta.MOV", 3.93, 1.0, {}),
]
for a, b in zip(VID, VID[1:]):
    assert abs(a[1] - b[0]) < 1e-6, (a, b)


# ---------------- helpers ----------------
def ease(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def text_img(txt, fnt, fill, stroke=0, stroke_fill=(0, 0, 0), shadow=False):
    l, t, r, b = fnt.getbbox(txt, stroke_width=stroke)
    pad = 24
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + 6), txt, font=fnt, fill=(0, 0, 0, 150),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
    d.text((pad - l, pad - t), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im, pad

# ----- subtitles: fixed layout per phrase, words appear one by one with a short pop -----
SUB_N, SUB_K = 66, 84
def word_img(txt, fnt, fill, stroke=5):
    """Baseline-anchored word: baseline sits at y = pad + BASE in the image."""
    l = fnt.getbbox(txt, stroke_width=stroke)[0]
    w = int(fnt.getlength(txt)) + 2 * stroke
    pad = 24
    im = Image.new("RGBA", (w + 2 * pad, BASE + 40 + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad + stroke, pad + BASE + 6), txt, font=fnt, anchor="ls", fill=(0, 0, 0, 150),
                            stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((pad + stroke, pad + BASE), txt, font=fnt, anchor="ls", fill=fill,
                            stroke_width=stroke, stroke_fill=(0, 0, 0))
    return im, pad
BASE = 100   # max ascent for the keyword size
_layout = {}
def phrase_layout(pi):
    if pi in _layout: return _layout[pi]
    ph = PHR[pi][0]
    items = []
    for w, t, k in ph:
        f = font(F_BLACK, SUB_K if k else SUB_N)
        im, pad = word_img(w, f, GOLD if k else WHITE)
        items.append([im, pad, t, k, f.getlength(w)])
    maxw = SAFE[2] - SAFE[0] - 20
    lines, cur, cw = [], [], 0
    gap = 20
    for it in items:
        ww = it[4]
        if cur and cw + gap + ww > maxw:
            lines.append(cur); cur, cw = [], 0
        cw = cw + (gap if cur else 0) + ww; cur.append(it)
    lines.append(cur)
    lh = 102
    total_h = lh * len(lines)
    y0 = 1300 - total_h // 2 - 20          # block centred ~1280, bottom < 1393
    placed = []
    for li, ln in enumerate(lines):
        lw = sum(i[4] for i in ln) + gap * (len(ln) - 1)
        x = W / 2 - lw / 2
        yb = y0 + li * lh + lh - 24        # common baseline
        for im, pad, t, k, ww in ln:
            placed.append((im, pad, t, x, yb))
            x += ww + gap
    _layout[pi] = placed
    return placed

def draw_subs(frame, t):
    for pi, (ph, s0, s1) in enumerate(PHR):
        if not (s0 <= t < s1): continue
        for im, pad, wt, x, yb in phrase_layout(pi):
            if t < wt: continue
            p = ease((t - wt) / 0.12)
            sc = 0.86 + 0.14 * p
            im2 = im if sc > 0.999 else im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            cx = x + (im.width - 2 * pad) / 2
            py = int(yb - (pad + BASE) * sc)       # baseline-aligned
            px = int(cx - im2.width / 2)
            if p < 1:
                a = im2.split()[3].point(lambda v: int(v * min(1, p * 1.6)))
                im2 = im2.copy(); im2.putalpha(a)
            frame.alpha_composite(im2, (max(0, px), max(0, py)))

# ----- white/red interface card on top of B-roll -----
def draw_card(frame, t, words, idx):
    t0 = words[0][1]
    if t < t0: return
    p = ease((t - t0) / 0.22)
    fs = 96
    while font(F_BLACK, fs).getlength(" ".join(w for w, _ in words)) + 110 > SAFE[2] - SAFE[0]: fs -= 4
    f = font(F_BLACK, fs)
    shown = [w for w, wt in words if t >= wt]
    txt = " ".join(shown)
    full = " ".join(w for w, _ in words)
    cw = int(f.getlength(full)) + 2 * 44 + 22
    ch = 200
    card = Image.new("RGBA", (cw + 30, ch + 30), (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 18, cw + 10, ch + 18), 30, fill=(0, 0, 0, 120))
    card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw, ch), 30, fill=WHITE)
    d.rounded_rectangle((0, 0, 22, ch), 11, fill=RED)
    d.rectangle((11, 0, 22, ch), fill=RED)
    fl = font(F_BOLD, 34)
    d.text((44 + 22, 26), f"{idx:02d}", font=fl, fill=RED)
    d.line((44 + 22 + fl.getlength(f"{idx:02d}") + 14, 46, 44 + 22 + fl.getlength(f"{idx:02d}") + 74, 46), fill=RED, width=4)
    d.text((44 + 22, 66), txt, font=f, fill=INK)
    x = SAFE[0] + int((1 - p) * -60)
    a = card.split()[3].point(lambda v: int(v * p))
    card.putalpha(a)
    frame.alpha_composite(card, (max(0, x), 300))

def draw_chips(frame, t, chips):
    f = font(F_BLACK, 78)
    y = 300
    for w, wt in chips:
        if t < wt: y += 140; continue
        p = ease((t - wt) / 0.2)
        cw = int(f.getlength(w)) + 80
        chip = Image.new("RGBA", (cw, 118), (0, 0, 0, 0))
        d = ImageDraw.Draw(chip)
        d.rounded_rectangle((0, 0, cw - 1, 117), 59, fill=RED)
        d.text((40, 14), w, font=f, fill=WHITE)
        chip.putalpha(chip.split()[3].point(lambda v: int(v * p)))
        frame.alpha_composite(chip, (SAFE[0] + int((1 - p) * -60), y))
        y += 140

# ----- full-screen white UI scenes -----
def ui_bg(t):
    im = Image.new("RGBA", (W, H), (246, 245, 242, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line((x, 0, x, H), fill=(228, 226, 222), width=2)
    for y in range(0, H, 90): d.line((0, y, W, y), fill=(228, 226, 222), width=2)
    d.rectangle((0, 0, W, 14), fill=RED)
    return im

def ui320(t, ex):
    im = ui_bg(t); d = ImageDraw.Draw(im)
    if t >= ex["t320"] + DELAY:
        p = ease((t - ex["t320"] - DELAY) / 0.45)
        n = int(round(320 * p))
        f = font(F_BLACK, 360)
        s = str(n); tw = f.getlength("320")
        d.text((W / 2 - tw / 2, 560), s, font=f, fill=RED)
    if t >= ex["tgc"] + DELAY:
        p = ease((t - ex["tgc"] - DELAY) / 0.2)
        f2 = font(F_ITAL, 200)
        lay = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2 - f2.getlength("Гц") / 2, 40), "Гц", font=f2, fill=INK)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, 960 + int((1 - p) * 30)))
    return im

def uicta(t, ex):
    im = ui_bg(t); d = ImageDraw.Draw(im)
    if t >= ex["twa"] + DELAY:
        p = ease((t - ex["twa"] - DELAY) / 0.25)
        f = font(F_BLACK, 120)
        bw, bh = int(f.getlength("WhatsApp")) + 140, 220
        btn = Image.new("RGBA", (bw + 40, bh + 50), (0, 0, 0, 0))
        sh = Image.new("RGBA", btn.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20, 34, bw + 20, bh + 34), 110, fill=(120, 0, 0, 110))
        btn = Image.alpha_composite(btn, sh.filter(ImageFilter.GaussianBlur(14)))
        bd = ImageDraw.Draw(btn)
        bd.rounded_rectangle((20, 10, bw + 20, bh + 10), 110, fill=RED)
        bd.text((90, 10 + 46), "WhatsApp", font=f, fill=WHITE)
        btn.putalpha(btn.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(btn, (int(W / 2 - btn.width / 2), 560 + int((1 - p) * 40)))
    if t >= ex["tdown"] + DELAY:
        p = ease((t - ex["tdown"] - DELAY) / 0.25)
        bob = 18 * math.sin((t - ex["tdown"]) * 2 * math.pi * 1.2)   # gentle, slow bob
        f2 = font(F_ITAL, 130)
        lay = Image.new("RGBA", (W, 700), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.text((W / 2 - f2.getlength("жазыңыз") / 2, 20), "жазыңыз", font=f2, fill=INK)
        cx, y0 = W / 2, 260 + bob
        ld.line((cx, y0, cx, y0 + 180), fill=RED, width=18)
        ld.polygon([(cx - 70, y0 + 140), (cx + 70, y0 + 140), (cx, y0 + 240)], fill=RED)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, 860))
    return im

# ----- hook title behind the head -----
def hook_layer(t, ex_t, front=False):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def put(txt, fnt, fill, y, t0, x=None):
        if t < t0: return
        p = ease((t - t0) / 0.18)
        im, pad = text_img(txt, fnt, fill, shadow=True)
        im.putalpha(im.split()[3].point(lambda v: int(v * p)))
        xx = int(W / 2 - im.width / 2) if x is None else x - pad
        lay.alpha_composite(im, (xx, int(y - pad + (1 - p) * 40)))
    if front:      # italic line sits in front of the speaker
        f = font(F_ITAL, 124)
        full = "Elite зона"
        x0 = int(W / 2 - f.getlength(full) / 2)
        put("Elite", f, RED, 300, hk(9.08) + DELAY, x0)
        put("зона", f, RED, 300, hk(9.44) + DELAY, x0 + int(f.getlength("Elite ")))
        return lay
    size = 330
    while font(F_BLACK, size).getlength("720 ГЦ") > (SAFE[2] - SAFE[0]) - 10: size -= 4
    f = font(F_BLACK, size)
    x0 = int(W / 2 - f.getlength("720 ГЦ") / 2)
    put("720", f, WHITE, 480, hk(5.98) + DELAY, x0)
    put("ГЦ", f, WHITE, 480, hk(6.36) + DELAY, x0 + int(f.getlength("720 ")))
    return lay

def uicount(t, ex):
    im = ui_bg(t); d = ImageDraw.Draw(im)
    f = font(F_BLACK, 330); tw = f.getlength(str(ex["num"]))
    if t >= ex["tn"] + DELAY:
        p = ease((t - ex["tn"] - DELAY) / 0.45)
        d.text((W / 2 - tw / 2, 520), str(int(round(ex["num"] * p))), font=f, fill=RED)
    def fade_text(txt, fnt, y, t0, fill=INK):
        if t < t0 + DELAY: return
        p = ease((t - t0 - DELAY) / 0.2)
        lay = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2 - fnt.getlength(txt) / 2, 40), txt, font=fnt, fill=fill)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, y + int((1 - p) * 30)))
    fade_text(ex["unit"], font(F_ITAL, 200), 900, ex["tu"])
    if ex.get("sub"): fade_text(ex["sub"], font(F_BLACK, 84), 1170, ex["ts"], RED)
    return im

def uihx(t, ex):
    im = ui_bg(t); d = ImageDraw.Draw(im)
    if t >= ex["th"] + DELAY:
        p = ease((t - ex["th"] - DELAY) / 0.3)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        cx, cy, r = W // 2, 640, 210          # simple headphone glyph (animation, no real footage)
        ld.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=INK, width=34)
        for sx in (-1, 1):
            x = cx + sx * r
            ld.rounded_rectangle((x - 62, cy - 10, x + 62, cy + 230), 46, fill=RED)
            ld.rounded_rectangle((x - 30 - sx * 50, cy + 30, x + 30 - sx * 50, cy + 190), 24, fill=INK)
        f = font(F_BLACK, 170)
        ld.text((W / 2 - f.getlength("HyperX") / 2, 930), "HyperX", font=f, fill=INK)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, int((1 - p) * 40)))
    if t >= ex["tn"] + DELAY:
        p = ease((t - ex["tn"] - DELAY) / 0.2)
        f2 = font(F_ITAL, 110)
        lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2 - f2.getlength("наушниктері") / 2, 20), "наушниктері", font=f2, fill=RED)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, 1160))
    return im

# ---------------- frame sources ----------------
def reader(file, s_in, n, zoom):
    vf = (f"crop=iw/{zoom}:ih/{zoom}," if zoom != 1.0 else "") + f"scale={W}:{H}:flags=lanczos,{GRADE}"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{s_in:.3f}", "-i", f"{SRC}/{file}", "-frames:v", str(n),
           "-vf", vf, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    last = None
    for _ in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = buf
        yield np.frombuffer(last, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()

_seg = None
def person_mask(rgb):
    global _seg
    from rembg import new_session, remove
    if _seg is None: _seg = new_session("u2net_human_seg")
    small = Image.fromarray(rgb).resize((540, 960), Image.BILINEAR)
    m = remove(small, session=_seg, only_mask=True, post_process_mask=True)
    m = m.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))
    return m

# ---------------- main loop ----------------
r0, r1 = (0, TOTAL)
if ONLY: r0, r1 = map(float, ONLY.split(":"))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                        "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-colorspace", "bt709", OUT], stdin=subprocess.PIPE)
card_idx = 0
log = []
for m0, m1, kind, file, s_in, zoom, ex in VID:
    f0, f1 = round(m0 * FPS), round(m1 * FPS)
    if "card" in ex: card_idx += 1
    if f1 / FPS <= r0 or f0 / FPS >= r1: continue
    a, b = max(f0, round(r0 * FPS)), min(f1, round(r1 * FPS))
    n = b - a
    log.append(dict(m0=round(m0, 3), m1=round(m1, 3), kind=kind, file=file, src_in=s_in, zoom=zoom))
    src_start = s_in + (a / FPS - m0)
    frames = reader(file, src_start, n, zoom) if kind == "cam" else None
    for i in range(n):
        t = (a + i) / FPS
        if kind == "cam":
            rgb = next(frames)
            fr = Image.fromarray(rgb).convert("RGBA")
            if ex.get("hooktitle"):
                lay = hook_layer(t, None)
                if lay.getbbox():
                    fr.alpha_composite(lay)
                    person = Image.fromarray(rgb).convert("RGBA")
                    person.putalpha(person_mask(rgb))
                    fr.alpha_composite(person)
                fr.alpha_composite(hook_layer(t, None, front=True))
            if "card" in ex: draw_card(fr, t, ex["card"], card_idx)
            if "chips" in ex: draw_chips(fr, t, ex["chips"])
            draw_subs(fr, t)
        elif kind == "uicount":
            fr = uicount(t, ex)
        elif kind == "uihx":
            fr = uihx(t, ex)
        else:
            fr = uicta(t, ex)
        enc.stdin.write(fr.convert("RGB").tobytes())
    print(f"done {kind} {file} {m0:.2f}-{m1:.2f}", flush=True)
enc.stdin.close(); enc.wait()
json.dump(dict(total=TOTAL, audio=[dict(src=n, src_in=a, src_out=b, master_in=round(m0, 3)) for n, a, b, m0 in segs],
               video=log, subs=[[(w, round(t, 3), k) for w, t, k in ph] for ph, _, _ in PHR]),
          open(OUT + ".edl.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", TOTAL)
