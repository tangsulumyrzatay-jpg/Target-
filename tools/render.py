"""ATOM reel compositor. All times are in MASTER-AUDIO seconds (the cut voice track)."""
import json, math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = sys.argv[1]                      # scratchpad dir
OUT = sys.argv[2]                    # output video (no audio)
ONLY = sys.argv[3] if len(sys.argv) > 3 else None   # optional "t0:t1" preview range
SRC = f"{S}/src"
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
AUD = [("hook", 0.50, 4.93), ("hook", 5.25, 8.86),
       ("body_voice", 0.60, 14.06), ("body_voice", 14.27, 17.05), ("body_voice", 17.28, 18.46),
       ("sta", 0.86, 2.49), ("sta", 2.60, 3.85), ("sta", 4.09, 4.55)]
TAIL = 0.90
segs, m = [], 0.0
for n, a, b in AUD:
    segs.append((n, a, b, m)); m += b - a
TOTAL = m + TAIL

def M(name, t):
    for n, a, b, m0 in segs:
        if n == name and t < b:
            return m0 + max(0.0, t - a)
    raise ValueError((name, t))

# ---------------- subtitles: phrases of (word, src, src_time, key) ----------------
def P(src, *items):
    return [(w, M(src, t) + DELAY, k) for w, t, k in items]
PHR = [
 P("hook", ("Бір", .55, 0), ("каткаға", 1.26, 1), ("кіріп", 1.66, 0), ("шығамын", 1.88, 0)),
 P("hook", ("дегендер,", 2.14, 0), ("мына", 2.80, 0), ("залды", 3.04, 0), ("көріңіздер!", 3.42, 0)),
 P("hook", ("Бұл", 4.14, 0), ("біздің", 4.38, 0), ("стандарт", 5.30, 1), ("зонамыз.", 5.82, 1)),
 P("hook", ("Мұнда", 6.10, 0), ("бізде", 6.36, 0), ("28", 6.70, 1), ("ойын", 7.24, 0)),
 P("hook", ("компьютері", 8.06, 0), ("бар.", 8.56, 0)),
 P("body_voice", ("Комптар", .66, 0), ("Ryzen 5", .86, 1)),
 P("body_voice", ("процессорларымен", 1.46, 0), ("және", 2.26, 0)),
 P("body_voice", ("RTX", 2.48, 1), ("5060,", 2.72, 1)),
 P("body_voice", ("5060", 4.10, 1), ("Ti", 4.60, 1)),
 P("body_voice", ("видеокарталарымен", 4.96, 0), ("жабдықталған.", 6.10, 0)),
 P("body_voice", ("Мониторлар —", 6.86, 0), ("320", 7.54, 1), ("Гц.", 7.90, 1)),
 P("body_voice", ("Мынау —", 8.68, 0), ("A9", 9.08, 1), ("Air", 9.60, 1), ("мышкасы,", 9.96, 0)),
 P("body_voice", ("Dark", 10.60, 1), ("Project", 10.84, 1), ("клавиатурасы", 11.18, 0)),
 P("body_voice", ("және", 12.02, 0), ("HyperX", 12.20, 1), ("наушнигі.", 13.32, 0)),
 P("body_voice", ("Отырып,", 14.33, 0), ("CS2,", 14.70, 1), ("Dota 2", 15.26, 1)),
 P("body_voice", ("немесе", 15.46, 0), ("PUBG-ді", 15.76, 1), ("қосасыз да,", 16.28, 0)),
 P("body_voice", ("ойынды", 17.34, 0), ("бастайсыз.", 17.64, 0)),
 P("sta", ("Достарыңызбен", 1.00, 1), ("бірге", 1.58, 0), ("келіңіздер!", 1.76, 0)),
 P("sta", ("Бронь", 2.62, 1), ("жасау", 2.82, 0), ("үшін —", 3.10, 0)),
 P("sta", ("WhatsApp", 3.36, 1), ("төменде.", 4.15, 0)),
]
for i, ph in enumerate(PHR):          # phrase lifetime
    start = ph[0][1]
    nxt = PHR[i + 1][0][1] if i + 1 < len(PHR) else TOTAL
    PHR[i] = (ph, start, min(nxt, ph[-1][1] + 0.9))

# ---------------- video EDL ----------------
B = lambda t: M("body_voice", t)
st = lambda t: M("sta", t)
hk = lambda t: M("hook", t)
VID = [
 # (m0, m1, kind, file, src_in, zoom, extras)
 (0.0,        hk(2.80), "cam", "hook.MOV", 0.50, 1.0, {}),
 (hk(2.80),   hk(4.14), "cam", "IMG_0672.MOV", 0.40, 1.0, {}),
 (hk(4.14),   hk(4.93), "cam", "hook.MOV", 4.14, 1.0, {}),
 (hk(5.25),   B(0.60),  "cam", "hook.MOV", 5.25, 1.2, {"hooktitle": 1}),
 (B(0.60),    B(2.48),  "cam", "IMG_0665.MOV", 0.30, 1.0, {"card": [("RYZEN 5", B(.86))]}),
 (B(2.48),    B(4.10),  "cam", "IMG_0661.MOV", 0.30, 1.0, {"card": [("RTX", B(2.48)), ("5060", B(2.72))]}),
 (B(4.10),    B(6.86),  "cam", "IMG_0659.MOV", 0.40, 1.0, {"card": [("RTX 5060", B(4.10)), ("Ti", B(4.60))]}),
 (B(6.86),    B(7.54),  "cam", "IMG_0664.MOV", 0.40, 1.0, {}),
 (B(7.54),    B(8.66),  "ui320", None, 0, 1.0, {"t320": B(7.54), "tgc": B(7.90)}),
 (B(8.66),    B(10.60), "cam", "IMG_0675.MOV", 0.40, 1.0, {"card": [("A9", B(9.08)), ("AIR", B(9.60))]}),
 (B(10.60),   B(12.20), "cam", "IMG_0674.MOV", 0.30, 1.0, {"card": [("DARK", B(10.60)), ("PROJECT", B(10.84))]}),
 (B(12.20),   B(14.06), "cam", "IMG_0670.MOV", 0.40, 1.0, {"card": [("HYPERX", B(12.20))]}),
 (B(14.27),   B(14.70), "cam", "IMG_0657.MOV", 0.60, 1.0, {}),
 (B(14.70),   B(17.28), "cam", "IMG_0666.MOV", 0.40, 1.0, {"chips": [("CS2", B(14.70)), ("DOTA 2", B(15.26)), ("PUBG", B(15.76))]}),
 (B(17.28),   st(0.86), "cam", "IMG_0667.MOV", 0.50, 1.0, {}),
 (st(0.86),   st(2.60), "cam", "sta.MOV", 0.86, 1.0, {}),
 (st(2.60),   st(3.36), "cam", "sta.MOV", 2.60, 1.2, {}),
 (st(3.36),   TOTAL,    "uicta", None, 0, 1.0, {"twa": st(3.36), "tdown": st(4.15)}),
]
# shot starts must be continuous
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
    f = font(F_BLACK, 96)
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
        ld.text((W / 2 - f2.getlength("төменде") / 2, 20), "төменде", font=f2, fill=INK)
        cx, y0 = W / 2, 260 + bob
        ld.line((cx, y0, cx, y0 + 180), fill=RED, width=18)
        ld.polygon([(cx - 70, y0 + 140), (cx + 70, y0 + 140), (cx, y0 + 240)], fill=RED)
        lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
        im.alpha_composite(lay, (0, 860))
    return im

# ----- hook title behind the head -----
def hook_layer(t, ex_t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t_std, t_zon, t_28 = hk(5.30) + DELAY, hk(5.82) + DELAY, hk(6.70) + DELAY
    def put(txt, fnt, fill, y, t0):
        if t < t0: return
        p = ease((t - t0) / 0.18)
        im, pad = text_img(txt, fnt, fill, shadow=True)
        im.putalpha(im.split()[3].point(lambda v: int(v * p)))
        lay.alpha_composite(im, (int(W / 2 - im.width / 2), int(y - pad + (1 - p) * 40)))
    fb = font(F_BLACK, 1)
    # fit "СТАНДАРТ" to the safe width
    size = 200
    while font(F_BLACK, size).getlength("СТАНДАРТ") > (SAFE[2] - SAFE[0]) - 10: size -= 4
    put("28 ойын компьютері", font(F_ITAL, 76), RED, 250, t_28)
    put("СТАНДАРТ", font(F_BLACK, size), WHITE, 370, t_std)
    put("ЗОНА", font(F_BLACK, int(size * 1.35)), WHITE, 370 + int(size * 1.02), t_zon)
    return lay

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
            if "card" in ex: draw_card(fr, t, ex["card"], card_idx)
            if "chips" in ex: draw_chips(fr, t, ex["chips"])
            draw_subs(fr, t)
        elif kind == "ui320":
            fr = ui320(t, ex)
        else:
            fr = uicta(t, ex)
        enc.stdin.write(fr.convert("RGB").tobytes())
    print(f"done {kind} {file} {m0:.2f}-{m1:.2f}", flush=True)
enc.stdin.close(); enc.wait()
json.dump(dict(total=TOTAL, audio=[dict(src=n, src_in=a, src_out=b, master_in=round(m0, 3)) for n, a, b, m0 in segs],
               video=log, subs=[[(w, round(t, 3), k) for w, t, k in ph] for ph, _, _ in PHR]),
          open(OUT + ".edl.json", "w"), ensure_ascii=False, indent=1)
print("TOTAL", TOTAL)
