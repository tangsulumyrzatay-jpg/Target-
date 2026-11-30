# ---------------- audio EDL (source, in, out) -> master timeline ----------------
CARD_Y = 560
# pauses (silencedetect -32 dB, >=0.2 s) per source; cut keeps 60 ms either side
SIL = {
 "IMG_1745": [(0.0, 0.91), (3.12, 3.38), (4.56, 6.57)],
 "IMG_1740": [(0.0, 0.74), (2.85, 3.06), (4.75, 5.05), (7.45, 7.78), (9.97, 10.29), (11.51, 12.11), (14.31, 14.60),
              (16.26, 16.62), (18.42, 18.71), (19.19, 19.44), (20.28, 20.67), (21.92, 22.17), (24.00, 24.31),
              (25.26, 26.17), (27.97, 28.25), (29.14, 29.55), (30.33, 30.62), (31.87, 32.19), (33.32, 33.71),
              (34.96, 35.33), (36.44, 36.65), (39.56, 39.86), (40.57, 40.98), (42.53, 42.76), (44.67, 48.4)],
 "IMG_1744": [(0.0, 1.24), (2.84, 4.01)],
 "IMG_1747": [(0.0, 0.58), (2.89, 3.23), (4.22, 4.55), (5.25, 5.84)],
}
def speech(src, a, b, drop=()):
    """[a,b] minus pauses (60 ms pads) minus explicit drop ranges -> list of (src, in, out)."""
    cuts = [(x + 0.06, y - 0.06) for x, y in SIL[src] if y - x >= 0.2] + list(drop)
    cuts = sorted(c for c in cuts if c[1] > a and c[0] < b)
    out, cur = [], a
    for x, y in cuts:
        if x > cur: out.append((src, cur, x))
        cur = max(cur, y)
    if cur < b: out.append((src, cur, b))
    return out

AUD = (speech("IMG_1745", 0.85, 4.62)
       + speech("IMG_1740", 0.70, 20.34)
       + speech("IMG_1744", 1.15, 2.80)
       + speech("IMG_1740", 20.61, 44.73, drop=[(23.30, 26.13)])     # retake "Бірінші, Эм Бархат дүкеніне" removed
       + speech("IMG_1747", 0.52, 5.31))
TAIL = 0.50
segs, m = [], 0.0
for n, a, b in AUD:
    segs.append((n, a, b, m)); m += b - a
TOTAL = m + TAIL

def M(name, t):
    for n, a, b, m0 in segs:
        if n == name and t < b:
            return m0 + max(0.0, t - a)
    raise ValueError((name, t))

def adj(src, t):          # a Whisper start that falls inside a pause is moved to the pause end
    for x, y in SIL[src]:
        if x < t < y: return y
    return t

def P(src, *items):
    return [(w, M(src, adj(src, t)) + DELAY, k) for w, t, k in items]
PHR = [
 P("IMG_1745", ("Қазір", .91, 0), ("бұл", 1.18, 0), ("Мэрилин Монро", 1.62, 1)),
 P("IMG_1745", ("көйлегі", 2.34, 0), ("кімге", 3.04, 0), ("бұйырады", 3.74, 1), ("екен?", 4.16, 0)),
 P("IMG_1740", ("Эм Бархат", 0.74, 1), ("дүкенінде", 1.36, 0)),
 P("IMG_1740", ("сенсация,", 1.80, 1), ("қыздар!", 2.38, 0)),
 P("IMG_1740", ("Мен", 2.82, 0), ("жаңа жыл", 3.38, 1), ("қарсаңында", 4.00, 0)),
 P("IMG_1740", ("сіздерге", 4.64, 0), ("күшті", 5.48, 0), ("сыйлық", 6.02, 1)),
 P("IMG_1740", ("жасағым", 6.46, 0), ("келіп", 6.82, 0), ("жатыр", 7.16, 0)),
 P("IMG_1740", ("Сол", 7.76, 0), ("себепті", 7.96, 0), ("конкурс", 8.50, 1)),
 P("IMG_1740", ("ұйымдастырып", 9.10, 0), ("жатырмын", 9.60, 0)),
 P("IMG_1740", ("Менің", 9.98, 0), ("үстімдегі", 10.58, 0)),
 P("IMG_1740", ("89 мыңға", 12.11, 1), ("тұратын,", 13.16, 0)),
 P("IMG_1740", ("екінші", 13.68, 0), ("65 мыңға", 14.32, 1), ("тұратын", 15.50, 0)),
 P("IMG_1740", ("осы", 16.16, 0), ("Мэрилин Монро", 16.76, 1), ("көйлектерін", 17.68, 0)),
 P("IMG_1740", ("сіздерге", 18.34, 0), ("сыйға", 19.12, 1), ("тартамын", 19.62, 0)),
 P("IMG_1744", ("Мына", 1.24, 0), ("тамаша", 1.52, 0), ("екеулік!", 1.90, 1)),
 P("IMG_1740", ("Ал", 20.18, 0), ("енді", 20.74, 0), ("бұл", 20.92, 0), ("конкурстың", 21.12, 0)),
 P("IMG_1740", ("шарты", 21.78, 0), ("оп-оңай", 22.54, 1)),
 P("IMG_1740", ("Біріншісі,", 26.17, 1)),
 P("IMG_1740", ("Эм Бархат", 26.74, 1), ("парақшасына", 27.28, 0)),
 P("IMG_1740", ("тіркелуіңіз", 27.76, 0), ("керек", 28.80, 0)),
 P("IMG_1740", ("Екіншісі,", 29.22, 1)),
 P("IMG_1740", ("үш құрбыңызды", 30.44, 1), ("белгілеп,", 31.28, 0)),
 P("IMG_1740", ("лайк", 31.84, 1), ("басуыңыз", 32.52, 0), ("керек", 32.98, 0)),
 P("IMG_1740", ("Ал", 33.38, 0), ("үшіншісі,", 33.78, 1)),
 P("IMG_1740", ("осы", 34.88, 0), ("видеоны", 35.66, 0), ("өзіңіздің", 36.24, 0)),
 P("IMG_1740", ("сторисіңізге", 37.06, 1), ("апарып,", 37.80, 0)),
 P("IMG_1740", ("отметка", 38.32, 1), ("жасасаңыз", 38.86, 0)),
 P("IMG_1740", ("болғаны", 39.64, 0)),
 P("IMG_1740", ("Конкурстың", 40.34, 0), ("шешімі", 41.82, 0)),
 P("IMG_1740", ("25 декабрь", 42.42, 1), ("күні,", 43.92, 0), ("қыздар", 44.14, 0)),
 P("IMG_1747", ("Бақтарыңызды", 0.58, 1), ("сынап", 1.32, 0), ("көріңіздер,", 1.66, 0)),
 P("IMG_1747", ("жанымдар,", 2.18, 0)),
 P("IMG_1747", ("баршаларыңызға", 2.86, 0), ("сәттілік!", 4.18, 1)),
]
for i, ph in enumerate(PHR):
    start = ph[0][1]
    nxt = PHR[i + 1][0][1] if i + 1 < len(PHR) else TOTAL
    PHR[i] = (ph, start, min(nxt, ph[-1][1] + 0.9))

def snap(src, t, tol=0.25):
    """move a cut point onto the nearest kept-segment edge of that source (so shot changes sit on audio cuts)."""
    best, bd = t, tol
    for n, a, b, m0 in segs:
        if n != src: continue
        for e in (a, b):
            if abs(e - t) < bd: best, bd = e, abs(e - t)
    return best
H_ = lambda t: M("IMG_1745", adj("IMG_1745", t))
Bd = lambda t: M("IMG_1740", snap("IMG_1740", t))
K_ = lambda t: M("IMG_1744", t)
E_ = lambda t: M("IMG_1747", t)
Wt = lambda t: M("IMG_1740", adj("IMG_1740", t)) + DELAY      # on-screen time of a 1740 word

def spk(src, a, b, zoom, ex=None):
    """speaker shot over source [a,b): one entry per kept audio segment so picture stays in sync."""
    out = []
    a, b = snap(src, a), snap(src, b)
    for n, x, y, m0 in segs:
        if n != src: continue
        lo, hi = max(a, x), min(b, y)
        if hi - lo <= 1e-6: continue
        out.append((m0 + lo - x, m0 + hi - x, "cam", src + ".MOV", lo, zoom, dict(ex or {})))
    return out

VID = []
VID += spk("IMG_1745", 0.85, 4.62, 1.0, {"hooktitle": 1})[:1] + spk("IMG_1745", 0.85, 4.62, 1.2, {"hooktitle": 1})[1:]
VID += spk("IMG_1740", 0.70, 2.82, 1.0)
VID += spk("IMG_1740", 2.82, 5.05, 1.2)
VID += spk("IMG_1740", 5.05, 6.02, 1.0)
VID += [(Bd(6.02), Bd(7.78), "uigift", None, 0, 1.0, {"tny": Wt(3.38), "tg": Wt(6.02)})]
VID += spk("IMG_1740", 7.78, 8.50, 1.2)
VID += [(Bd(8.50), Bd(10.29), "uikonkurs", None, 0, 1.0, {"tny": Wt(3.38), "tk": Wt(8.50)})]
VID += spk("IMG_1740", 10.29, 13.68, 1.0, {"card": [("89 000 ₸", Wt(12.11))]})
VID += [(Bd(13.68), Bd(16.16), "cam", "IMG_1716.MOV", 0.50, 1.0, {"card": [("65 000 ₸", Wt(14.32))]}),
        (Bd(16.16), Bd(17.68), "cam", "IMG_1712.MOV", 0.40, 1.0, {}),
        (Bd(17.68), Bd(18.71), "cam", "IMG_1713.MOV", 0.05, 1.0, {}),
        (Bd(18.71), K_(1.15),  "cam", "IMG_1715.MOV", 0.30, 1.0, {})]
VID += spk("IMG_1744", 1.15, 2.80, 1.0)
VID += spk("IMG_1740", 20.61, 26.13, 1.2)
VID += [(Bd(26.13), Bd(29.55), "uistep", None, 0, 1.0, {"num": "1", "tn": Wt(26.17), "items": [
            ("brand", "M Barhat", Wt(26.74)), ("button", "Тіркелу", Wt(27.76))]}),
        (Bd(29.55), Bd(33.71), "uistep", None, 0, 1.0, {"num": "2", "tn": Wt(29.22), "items": [
            ("chips", "@құрбы", Wt(30.44)), ("heart", "лайк", Wt(31.84))]})]
VID += spk("IMG_1740", 33.71, 35.33, 1.0)
VID += [(Bd(35.33), Bd(39.86), "uistep", None, 0, 1.0, {"num": "3", "tn": Wt(33.78), "items": [
            ("story", "Сторис", Wt(37.06)), ("button", "@ отметка", Wt(38.32))]})]
VID += spk("IMG_1740", 39.86, 42.42, 1.2)
VID += [(Bd(42.42), E_(0.52), "uical", None, 0, 1.0, {"ts": Wt(41.82), "t25": Wt(42.42), "tdec": Wt(42.42) + 0.25})]
VID += spk("IMG_1747", 0.52, 4.49, 1.0) + spk("IMG_1747", 4.49, 5.31, 1.2)
last = VID[-1]
VID[-1] = (last[0], TOTAL) + last[2:]
for a, b in zip(VID, VID[1:]):
    assert abs(a[1] - b[0]) < 1e-6, (a[:5], b[:5])
assert VID[0][0] == 0.0
