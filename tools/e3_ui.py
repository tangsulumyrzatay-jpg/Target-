_rng = np.random.default_rng(11)
_FL = [(_rng.uniform(0, W), _rng.uniform(0, H), _rng.uniform(35, 95), _rng.uniform(2.5, 7.5),
        _rng.uniform(0.3, 1.0), _rng.uniform(0, 6.28), _rng.integers(110, 215)) for _ in range(85)]

def draw_snow(frame, t, color):
    """slow, soft snowfall (no flashes): each flake falls and sways."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x0, y0, v, r, sw, ph, a in _FL:
        y = (y0 + v * t) % (H + 40) - 20
        x = x0 + 26 * sw * math.sin(t * 0.9 * sw + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=color + (int(a),))
    frame.alpha_composite(lay)

def ui_bg(t):
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 14), fill=RED)
    d.rectangle((48, 200, W - 48, 1440), outline=GOLD2, width=3)
    return im

def _fade(im, lay, p, dy=40, pos=(0, 0)):
    lay.putalpha(lay.split()[3].point(lambda v: int(v * p)))
    im.alpha_composite(lay, (pos[0], pos[1] + int((1 - p) * dy)))

def _ctext(im, txt, fnt, fill, y, t0, t):
    if t < t0: return
    p = ease((t - t0) / 0.22)
    lay = Image.new("RGBA", (W, int(fnt.size * 1.6)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((W / 2 - fnt.getlength(txt) / 2, 0), txt, font=fnt, fill=fill)
    _fade(im, lay, p, pos=(0, y))

def uigift(t, ex):
    im = ui_bg(t)
    _ctext(im, "ЖАҢА ЖЫЛ", font(F_BLACK, 70), RED, 300, ex["tny"], t)
    if t >= ex["tg"]:
        p = ease((t - ex["tg"]) / 0.3)
        lay = Image.new("RGBA", (W, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        cx = W // 2
        d.rounded_rectangle((cx - 230, 300, cx + 230, 640), 18, fill=RED)            # box
        d.rounded_rectangle((cx - 260, 230, cx + 260, 320), 18, fill=(170, 10, 36))   # lid
        d.rectangle((cx - 34, 230, cx + 34, 640), fill=GOLD2)                         # ribbon
        d.rectangle((cx - 230, 430, cx + 230, 480), fill=GOLD2)
        d.ellipse((cx - 170, 120, cx - 10, 240), outline=GOLD2, width=26)             # bow
        d.ellipse((cx + 10, 120, cx + 170, 240), outline=GOLD2, width=26)
        _fade(im, lay, p, pos=(0, 380))
    _ctext(im, "сыйлық", font(F_ITAL, 170), INK, 1080, ex["tg"] + 0.15, t)
    return im

def uikonkurs(t, ex):
    im = ui_bg(t)
    _ctext(im, "Жаңа жыл", font(F_ITAL, 120), GOLD2, 520, ex["tny"], t)
    if t >= ex["tk"]:
        f = font(F_BLACK, 190)
        while f.getlength("КОНКУРС") > SAFE[2] - SAFE[0] - 20: f = font(F_BLACK, f.size - 4)
        _ctext(im, "КОНКУРС", f, RED, 700, ex["tk"], t)
        p = ease((t - ex["tk"] - 0.2) / 0.4)
        d = ImageDraw.Draw(im)
        w = int(420 * p)
        if w > 0: d.rectangle((W // 2 - w, 960, W // 2 + w, 968), fill=GOLD2)
    return im

def _heart(d, cx, cy, s, fill):
    d.ellipse((cx - s, cy - s * 0.75, cx, cy + s * 0.25), fill=fill)
    d.ellipse((cx, cy - s * 0.75, cx + s, cy + s * 0.25), fill=fill)
    d.polygon([(cx - s * 0.97, cy - 0.05 * s), (cx + s * 0.97, cy - 0.05 * s), (cx, cy + s * 1.05)], fill=fill)

def uistep(t, ex):
    im = ui_bg(t)
    if t >= ex["tn"]:
        p = ease((t - ex["tn"]) / 0.25)
        lay = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse((W / 2 - 150, 10, W / 2 + 150, 310), fill=RED)
        f = font(F_BLACK, 210); n = ex["num"]
        d.text((W / 2 - f.getlength(n) / 2, 22), n, font=f, fill=WHITE)
        _fade(im, lay, p, pos=(0, 290))
    y = 700
    for kind, txt, t0 in ex["items"]:
        if t < t0: y += 300; continue
        p = ease((t - t0) / 0.25)
        lay = Image.new("RGBA", (W, 280), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        if kind == "brand":
            f = font(F_ITAL, 150); d.text((W / 2 - f.getlength(txt) / 2, 30), txt, font=f, fill=INK)
        elif kind == "button":
            f = font(F_BLACK, 96); bw = f.getlength(txt) + 140
            d.rounded_rectangle((W / 2 - bw / 2, 40, W / 2 + bw / 2, 220), 90, fill=RED)
            d.text((W / 2 - f.getlength(txt) / 2, 70), txt, font=f, fill=WHITE)
        elif kind == "chips":
            f = font(F_BLACK, 46); cw = f.getlength(txt) + 48; gap = 20
            x = W / 2 - (3 * cw + 2 * gap) / 2
            for k in range(3):
                pk = ease((t - t0 - 0.15 * k) / 0.2)
                if pk <= 0: continue
                c = Image.new("RGBA", (int(cw) + 2, 110), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
                cd.rounded_rectangle((0, 0, cw, 96), 48, outline=GOLD2, width=6, fill=WHITE)
                cd.text((24, 18), txt, font=f, fill=INK)
                c.putalpha(c.split()[3].point(lambda v: int(v * pk)))
                lay.alpha_composite(c, (int(x + k * (cw + gap)), 80))
        elif kind == "heart":
            _heart(d, W / 2 - 170, 120, 90, RED)
            f = font(F_ITAL, 130); d.text((W / 2 - 40, 40), txt, font=f, fill=INK)
        elif kind == "story":
            d.rounded_rectangle((W / 2 - 120, 0, W / 2 + 120, 270), 34, outline=INK, width=10)
            d.rounded_rectangle((W / 2 - 40, 18, W / 2 + 40, 34), 8, fill=INK)
            f = font(F_ITAL, 74); d.text((W / 2 - f.getlength(txt) / 2, 100), txt, font=f, fill=RED)
        _fade(im, lay, p, dy=30, pos=(0, y))
        y += 300
    return im

def uical(t, ex):
    im = ui_bg(t)
    _ctext(im, "конкурс шешімі", font(F_ITAL, 110), GOLD2, 300, ex["ts"], t)
    if t >= ex["t25"]:
        p = ease((t - ex["t25"]) / 0.3)
        lay = Image.new("RGBA", (W, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        x0, x1 = W / 2 - 290, W / 2 + 290
        d.rounded_rectangle((x0 + 12, 22, x1 + 12, 722), 40, fill=(0, 0, 0, 40))
        d.rounded_rectangle((x0, 10, x1, 710), 40, fill=WHITE, outline=(230, 222, 210), width=3)
        d.rounded_rectangle((x0, 10, x1, 200), 40, fill=RED); d.rectangle((x0, 120, x1, 200), fill=RED)
        for rx in (x0 + 140, x1 - 140):
            d.rounded_rectangle((rx - 16, -20, rx + 16, 60), 16, fill=GOLD2)
        f = font(F_BLACK, 330); d.text((W / 2 - f.getlength("25") / 2, 250), "25", font=f, fill=INK)
        if t >= ex["tdec"]:
            fd = font(F_BLACK, 84); d.text((W / 2 - fd.getlength("ДЕКАБРЬ") / 2, 62), "ДЕКАБРЬ", font=fd, fill=WHITE)
        _fade(im, lay, p, pos=(0, 480))
    return im
