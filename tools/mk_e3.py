import sys
S=sys.argv[1]
s=open(f"{S}/tools/render_e2.py").read()
s=s.replace('SRC = f"{S}/e2/src"','SRC = f"{S}/e3/src"')
s=s.replace('GOLD = (245, 194, 66); RED = (229, 38, 43)','GOLD = (240, 196, 92); RED = (200, 16, 46); CREAM = (251, 246, 238); GOLD2 = (190, 150, 70)')
i=s.index("GRADE = ("); j=s.index("\n\n",i)
s=s[:i]+'''GRADE = ("eq=contrast=1.05:saturation=1.06:gamma=1.02:brightness=0.01,"
         "colorbalance=rs=0.02:bs=-0.025:rm=0.025:bm=-0.02:rh=0.015:bh=-0.02")'''+s[j:]
i=s.index("# ---------------- audio EDL"); j=s.index("# ---------------- helpers")
data=open(f"{S}/tools/e3_data.py").read()
s=s[:i]+data+"\n"+s[j:]
s=s.replace("frame.alpha_composite(card, (max(0, x), 300))","frame.alpha_composite(card, (max(0, x), CARD_Y))")
# new ui background + scenes, hook layer
i=s.index("def ui_bg(t):"); j=s.index("def ui320(t, ex):")
s=s[:i]+open(f"{S}/tools/e3_ui.py").read()+"\n"+s[j:]
i=s.index("def hook_layer"); j=s.index("def uicount(t, ex):")
s=s[:i]+'''def hook_layer(t, ex_t, front=False):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if front: return lay
    def put(txt, fnt, fill, y, t0, x=None):
        if t < t0: return
        p = ease((t - t0) / 0.18)
        st = 3 if fnt.path.endswith("Playfair-Italic-600.ttf") else 0
        im, pad = text_img(txt, fnt, fill, stroke=st, stroke_fill=(60, 30, 20), shadow=True)
        im.putalpha(im.split()[3].point(lambda v: int(v * p)))
        xx = int(W / 2 - im.width / 2) if x is None else x - pad
        lay.alpha_composite(im, (xx, int(y - pad + (1 - p) * 40)))
    fi = font(F_ITAL, 84)
    full = "Мэрилин Монро көйлегі"
    while fi.getlength(full) > SAFE[2] - SAFE[0] - 20: fi = font(F_ITAL, fi.size - 4)
    x0 = int(W / 2 - fi.getlength(full) / 2)
    put("Мэрилин Монро", fi, GOLD, 560, H_(1.62) + DELAY, x0)
    put("көйлегі", fi, GOLD, 560, H_(2.34) + DELAY, x0 + int(fi.getlength("Мэрилин Монро ")))
    size = 220
    while font(F_BLACK, size).getlength("БҰЙЫРАДЫ?") > SAFE[2] - SAFE[0] - 10: size -= 4
    put("КІМГЕ", font(F_BLACK, size), WHITE, 680, H_(3.38) + DELAY)
    put("БҰЙЫРАДЫ?", font(F_BLACK, size), WHITE, 680 + int(size * 1.05), H_(3.74) + DELAY)
    return lay

'''+s[j:]
# snow on footage, generic ui dispatch
s=s.replace('''            draw_subs(fr, t)
        elif kind == "uicount":''','''            draw_snow(fr, t, WHITE)
            draw_subs(fr, t)
        elif kind.startswith("ui") and kind in globals():
            fr = globals()[kind](t, ex)
            draw_snow(fr, t, (214, 186, 130))
        elif kind == "uicount":''')
open(f"{S}/tools/render_e3.py","w").write(s); print("ok")
