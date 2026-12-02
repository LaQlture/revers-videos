# Croquis minimalistes Revers : 2 directions (Papier / Nuit)
import math
from PIL import Image, ImageDraw, ImageFont
W, H, S = 1080, 1920, 2
FI = "/usr/share/fonts/opentype/inter/"
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
def F(n, s): return ImageFont.truetype(FI + n, int(s * S))
def L(s): return ImageFont.truetype(LORA, int(s * S))
THEMES = {
    "papier": dict(bg=(239, 235, 227), ink=(20, 20, 20), mute=(150, 144, 134), acc=(214, 38, 61), good=(30, 140, 90)),
    "nuit": dict(bg=(11, 11, 13), ink=(242, 240, 235), mute=(110, 110, 118), acc=(255, 214, 10), good=(52, 211, 120), bad=(239, 45, 60)),
}
def new(th):
    im = Image.new("RGB", (W * S, H * S), th["bg"]); return im, ImageDraw.Draw(im)
def P(*v): return [x * S for x in v]
def T(d, xy, s, f, c, a="mm"): d.text((xy[0] * S, xy[1] * S), s, font=f, fill=c, anchor=a)
def line(d, pts, c, w=5): d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint="curve")
def sub(d, th, words, cy=1330):
    f = F("InterDisplay-Bold.otf", 84)
    ws = [(w, c, d.textlength(w, font=f) / S) for w, c in words]
    x = 480 - (sum(l for _, _, l in ws) + 24 * (len(ws) - 1)) / 2
    for w, c, l in ws:
        T(d, (x, cy), w, f, c, "lm"); x += l + 24
def kicker(d, th, s, y=250):  # petit surtitre
    T(d, (480, y), s.upper(), F("Inter-SemiBold.otf", 30), th["mute"])
    line(d, [(440, y + 40), (520, y + 40)], th["mute"], 3)
def crt(d, th, cx, cy, w=380):
    h = w * 0.8; c = th["ink"]
    d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=34 * S, outline=c, width=5 * S)
    d.rounded_rectangle(P(cx - w / 2 + 34, cy - h / 2 + 34, cx + w / 2 - 34, cy + h / 2 - 70), radius=20 * S, outline=c, width=4 * S)
    line(d, [(cx - 60, cy + h / 2), (cx - 80, cy + h / 2 + 50), (cx + 80, cy + h / 2 + 50), (cx + 60, cy + h / 2)], c, 5)
    return cx, cy - 30
def jacket(d, th, cx, cy, s=1.0):
    pts = [(-70, -90), (-25, -105), (0, -80), (25, -105), (70, -90), (120, -20), (95, 0), (70, -30), (70, 100), (-70, 100), (-70, -30), (-95, 0), (-120, -20), (-70, -90)]
    line(d, [(cx + x * s, cy + y * s) for x, y in pts], th["ink"], 4)
    line(d, [(cx, cy - 80 * s), (cx, cy + 100 * s)], th["ink"], 3)
def orbit(d, th, cx, cy, r):
    d.arc(P(cx - r, cy - r * 0.28, cx + r, cy + r * 0.28), 15, 165, fill=th["acc"], width=5 * S)
    a = math.radians(165); x, y = cx + r * math.cos(a), cy + r * 0.28 * math.sin(a)
    d.polygon(P(x - 16, y - 2, x + 10, y - 16, x + 8, y + 14), fill=th["acc"])
def curve(d, th, pts, split, label, lab_side=1):
    up, down = pts[:split + 1], pts[split:]
    line(d, up, th["ink"], 5); line(d, down, th.get("bad", th["acc"]), 5)
    x, y = pts[-1]
    d.ellipse(P(x - 12, y - 12, x + 12, y + 12), fill=th.get("bad", th["acc"]))
    T(d, (x - 20 * lab_side, y + 50), label, L(40), th["mute"], "rm" if lab_side > 0 else "lm")
    line(d, [(80, 1700), (880, 1700)], th["mute"], 2)
def arrow(d, th):  # flèche abonnement (version épurée de la C)
    pts = []
    for i in range(41):
        k = i / 40
        pts.append((560 + 320 * k, 1290 - 200 * math.sin(k * math.pi / 2) ** 0.8))
    for i in range(0, 40, 3):
        line(d, pts[i:i + 2], th["acc"], 7)
    x, y = 895, 1095
    line(d, [(x - 34, y - 28), (x, y), (x - 34, y + 28)], th["acc"], 7)

def frames(name):
    th = THEMES[name]; out = []; acc = th["acc"]; bad = th.get("bad", acc)
    # 1. accroche : un chiffre, du vide
    im, d = new(th)
    kicker(d, th, "Boo.com · 1999", 330)
    T(d, (480, 720), "250 000 $", F("InterDisplay-Black.otf", 150), th["ink"])
    T(d, (480, 840), "brûlés chaque jour.", L(56), bad)
    for i, h in enumerate([60, 95, 70]):  # flamme minimale : 3 traits
        x = 440 + i * 40
        line(d, [(x, 560), (x + 8, 560 - h * 0.5), (x, 560 - h)], bad, 5)
    sub(d, th, [("135", th["ink"]), ("millions", th["ink"])])
    out.append(im)
    # 2. le récit : un objet dessiné au trait
    im, d = new(th)
    kicker(d, th, "QG : Carnaby Street", 330)
    cx, cy = crt(d, th, 480, 760)
    jacket(d, th, cx, cy - 10, 0.75); orbit(d, th, cx, cy + 40, 125)
    T(d, (480, 1060), "360°", F("InterDisplay-Black.otf", 72), acc)
    sub(d, th, [("en", th["ink"]), ("3D,", th.get("good", acc))])
    out.append(im)
    # 3. la chute : le fil
    im, d = new(th)
    kicker(d, th, "Trésorerie", 330)
    pts = [(90, 1000), (250, 960), (400, 900), (540, 820), (620, 790), (690, 900), (760, 1080), (830, 1200)]
    curve(d, th, pts, 4, "mai 2000")
    T(d, (480, 560), "FAILLITE", F("InterDisplay-Black.otf", 120), bad)
    sub(d, th, [("liquidation,", bad)], cy=1450)
    out.append(im)
    # 4. fin : la question + la signature
    im, d = new(th)
    for i, s in enumerate(["3 s ?", "10 s ?", "1 min ?"]):
        T(d, (480, 520 + i * 130), s, F("InterDisplay-Black.otf", 110), th["ink"] if i < 2 else acc)
    T(d, (480, 960), "Réponds en commentaire", L(44), th["mute"])
    T(d, (480, 1140), "REVERS", F("InterDisplay-Black.otf", 64), th["ink"])
    arrow(d, th)
    sub(d, th, [("histoire.", th["ink"])], cy=1450)
    out.append(im)
    return [o.resize((W, H), Image.LANCZOS) for o in out]

INK = (20, 20, 20)
sheet = Image.new("RGB", (4 * 420 + 5 * 24, 2 * (747 + 90) + 40), (250, 249, 246))
ds = ImageDraw.Draw(sheet)
for r, (name, title) in enumerate([("papier", "A · PAPIER  —  fond crème, trait noir fin, rouge en accent"),
                                   ("nuit", "B · NUIT  —  fond noir, trait blanc fin, jaune en accent")]):
    fr = frames(name); y = 30 + r * (747 + 90)
    ds.text((24, y + 18), title, font=ImageFont.truetype(FI + "Inter-Bold.otf", 26), fill=INK)
    for i, f in enumerate(fr):
        f.save(f"/tmp/mini_{name}_{i + 1}.jpg", quality=92)
        sheet.paste(f.resize((420, 747), Image.LANCZOS), (24 + i * 444, y + 60))
        ds.rectangle((24 + i * 444, y + 60, 24 + i * 444 + 419, y + 60 + 746), outline=(200, 196, 188))
sheet.save("/tmp/planche_mini.jpg", quality=92)
print("ok")
