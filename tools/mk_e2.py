import sys
S=sys.argv[1]
src=open(f"{S}/tools/render.py").read().split("\n")
# replace lines 20..93 (1-based) with new data block
head=src[:19]; tail=src[93:]
data=r'''
# ---------------- audio EDL (source, in, out) -> master timeline ----------------
AUD = [("hook", 4.88, 5.32), ("hook", 5.48, 8.90), ("hook", 9.06, 9.92),
       ("body_voice", 2.78, 14.27), ("body_voice", 14.45, 15.49), ("body_voice", 15.71, 17.98),
       ("body_voice", 20.69, 22.48), ("body_voice", 22.54, 23.89), ("body_voice", 24.04, 26.42),
       ("body_voice", 26.62, 28.14),
       ("sta", 0.98, 3.83), ("sta", 3.93, 5.14)]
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
 P("body_voice", ("RTX", 8.64, 1), ("5070", 8.92, 1), ("немесе", 9.92, 0)),
 P("body_voice", ("5070", 10.42, 1), ("Ti", 11.04, 1), ("видеокартасы", 11.34, 0)),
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
 (0.0,        hk(8.12),  "cam", "hook.MOV", 4.88, 1.0, {"hooktitle": 1}),
 (hk(8.12),   B(2.78),   "cam", "hook.MOV", 8.12, 1.2, {"hooktitle": 1}),
 (B(2.78),    B(4.16),   "cam", "IMG_0707.MOV", 0.30, 1.0, {}),
 (B(4.16),    B(4.94),   "cam", "IMG_0709.MOV", 0.50, 1.0, {}),
 (B(4.94),    B(8.64),   "cam", "IMG_0706.MOV", 0.30, 1.0, {"card": [("RYZEN", B(4.94)), ("9", B(5.38)), ("9800X3D", B(5.72))]}),
 (B(8.64),    B(10.42),  "cam", "IMG_0710.MOV", 0.30, 1.0, {"card": [("RTX", B(8.64)), ("5070", B(8.92))]}),
 (B(10.42),   B(12.36),  "cam", "IMG_0707.MOV", 2.00, 1.0, {"card": [("RTX 5070", B(10.42)), ("Ti", B(11.04))]}),
 (B(12.36),   B(15.71),  "uicount", None, 0, 1.0, {"num": 32, "tn": B(13.06), "unit": "ГБ", "tu": B(13.38), "sub": "жедел жады", "ts": B(14.51)}),
 (B(15.71),   B(16.12),  "cam", "IMG_0711.MOV", 0.50, 1.0, {}),
 (B(16.12),   B(16.68),  "cam", "IMG_0717.MOV", 0.60, 1.0, {}),
 (B(16.68),   B(20.69),  "cam", "IMG_0718.MOV", 0.40, 1.0, {"card": [("ZOWIE", B(16.68)), ("600", B(17.22)), ("ГЦ", B(17.56))]}),
 (B(20.69),   B(21.68),  "cam", "IMG_0705.MOV", 0.40, 1.0, {}),
 (B(21.68),   B(22.60),  "cam", "IMG_0703.MOV", 0.40, 1.0, {"card": [("ASUS", B(21.68)), ("ROG", B(22.10))]}),
 (B(22.60),   B(24.04),  "uicount", None, 0, 1.0, {"num": 720, "tn": B(22.60), "unit": "Гц", "tu": B(22.90), "sub": None, "ts": 0}),
 (B(24.04),   B(24.84),  "cam", "IMG_0716.MOV", 0.40, 1.0, {}),
 (B(24.84),   B(26.62),  "uihx", None, 0, 1.0, {"th": B(24.84), "tn": B(25.40)}),
 (B(26.62),   st(0.98),  "cam", "IMG_0720.MOV", 0.40, 1.0, {"card": [("NOBLECHAIRS", B(26.68))]}),
 (st(0.98),   st(2.88),  "cam", "sta.MOV", 0.98, 1.0, {}),
 (st(2.88),   st(3.93),  "cam", "sta.MOV", 2.88, 1.2, {}),
 (st(3.93),   TOTAL,     "uicta", None, 0, 1.0, {"twa": st(3.95), "tdown": st(4.52)}),
]
for a, b in zip(VID, VID[1:]):
    assert abs(a[1] - b[0]) < 1e-6, (a, b)
'''.split("\n")
s="\n".join(head+data+tail)
s=s.replace('SRC = f"{S}/src"','SRC = f"{S}/e2/src"')
# card auto-fit
s=s.replace('''    f = font(F_BLACK, 96)
    shown''','''    fs = 96
    while font(F_BLACK, fs).getlength(" ".join(w for w, _ in words)) + 110 > SAFE[2] - SAFE[0]: fs -= 4
    f = font(F_BLACK, fs)
    shown''')
# CTA second line text
s=s.replace('ld.text((W / 2 - f2.getlength("төменде") / 2, 20), "төменде", font=f2, fill=INK)',
            'ld.text((W / 2 - f2.getlength("жазыңыз") / 2, 20), "жазыңыз", font=f2, fill=INK)')
# new hook layer
i=s.index("def hook_layer"); j=s.index("# ---------------- frame sources")
s=s[:i]+'''def hook_layer(t, ex_t, front=False):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def put(txt, fnt, fill, y, t0, x=None):
        if t < t0: return
        p = ease((t - t0) / 0.18)
        im, pad = text_img(txt, fnt, fill, shadow=True)
        im.putalpha(im.split()[3].point(lambda v: int(v * p)))
        xx = int(W / 2 - im.width / 2) if x is None else x - pad
        lay.alpha_composite(im, (xx, int(y - pad + (1 - p) * 40)))
    if front:      # italic line sits in front of the speaker
        f = font(F_ITAL, 92)
        full = "Elite зона"
        x0 = int(W / 2 - f.getlength(full) / 2)
        put("Elite", f, RED, 250, hk(9.08) + DELAY, x0)
        put("зона", f, RED, 250, hk(9.44) + DELAY, x0 + int(f.getlength("Elite ")))
        return lay
    size = 330
    while font(F_BLACK, size).getlength("720 ГЦ") > (SAFE[2] - SAFE[0]) - 10: size -= 4
    f = font(F_BLACK, size)
    x0 = int(W / 2 - f.getlength("720 ГЦ") / 2)
    put("720", f, WHITE, 380, hk(5.98) + DELAY, x0)
    put("ГЦ", f, WHITE, 380, hk(6.36) + DELAY, x0 + int(f.getlength("720 ")))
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

'''+s[j:]
s=s.replace('''                    fr.alpha_composite(person)''','''                    fr.alpha_composite(person)
                fr.alpha_composite(hook_layer(t, None, front=True))''')
s=s.replace('''        elif kind == "ui320":
            fr = ui320(t, ex)''','''        elif kind == "uicount":
            fr = uicount(t, ex)
        elif kind == "uihx":
            fr = uihx(t, ex)''')
open(f"{S}/tools/render_e2.py","w").write(s)
print("written")
