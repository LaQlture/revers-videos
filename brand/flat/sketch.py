# Croquis « Revers flat » : motion design vectoriel maison (inspiration, pas copie)
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, S = 1080, 1920, 2
FD = "/usr/share/fonts/opentype/inter/"
F = lambda n, s: ImageFont.truetype(FD + n, s * S)
NAVY, NAVY2, NAVY3 = (16, 21, 40), (28, 37, 68), (44, 56, 98)
CREAM, YEL, RED, GRN, ORA = (243, 235, 221), (255, 214, 10), (239, 45, 60), (52, 211, 120), (255, 140, 30)
INK = (12, 14, 24)

def canvas():
    im = Image.new("RGB", (W * S, H * S), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(0, H * S, 4):  # dégradé vertical léger
        k = y / (H * S)
        c = tuple(int(NAVY[i] * (1 - k) + (10, 12, 26)[i] * k) for i in range(3))
        d.line((0, y, W * S, y), fill=c, width=4)
    return im, d

P = lambda *xy: [v * S for v in xy]

def text(d, xy, s, font, fill, anchor="mm", stroke=0, sc=INK):
    d.text((xy[0] * S, xy[1] * S), s, font=font, fill=fill, anchor=anchor, stroke_width=stroke * S, stroke_fill=sc)

def pill(d, cx, cy, s, fg=CREAM, bg=(0, 0, 0)):
    f = F("Inter-Bold.otf", 40); w = d.textlength(s, font=f) / S + 64
    cx = min(max(cx, 60 + w / 2), 880 - w / 2)  # zone sûre TikTok
    d.rounded_rectangle(P(cx - w / 2, cy - 38, cx + w / 2, cy + 38), radius=38 * S, fill=bg)
    text(d, (cx, cy), s, f, fg)

def title_box(d, s, cy=300):
    f = F("Inter-ExtraBold.otf", 52)
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) / S > 700: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    h = 70 * len(lines) + 40
    d.rounded_rectangle(P(80, cy - h / 2, 880, cy + h / 2), radius=26 * S, fill=(255, 255, 255))
    for i, l in enumerate(lines):
        text(d, (480, cy - h / 2 + 55 + 70 * i), l, f, INK)

def sub(d, words, cy=1310):  # sous-titres style B (1-2 mots, couleur selon le sens)
    f = F("Inter-Black.otf", 104); x = 0
    parts = [(w, c, d.textlength(w, font=f) / S) for w, c in words]
    tot = sum(p[2] for p in parts) + 28 * (len(parts) - 1); x = 480 - tot / 2
    for w, c, l in parts:
        text(d, (x, cy), w, f, c, anchor="lm", stroke=10); x += l + 28

def character(d, cx, base, scale=1.0, mood="ok", tie=YEL, look=0):
    """« Le Fondateur » : personnage générique, formes simples, pas un vrai visage."""
    s = scale
    # corps
    d.rounded_rectangle(P(cx - 95 * s, base - 300 * s, cx + 95 * s, base - 40 * s), radius=int(70 * s * S), fill=CREAM)
    d.polygon(P(cx - 14 * s, base - 290 * s, cx + 14 * s, base - 290 * s, cx + 22 * s, base - 150 * s, cx, base - 125 * s, cx - 22 * s, base - 150 * s), fill=tie)
    # jambes
    d.rounded_rectangle(P(cx - 70 * s, base - 70 * s, cx - 12 * s, base), radius=int(20 * s * S), fill=NAVY3)
    d.rounded_rectangle(P(cx + 12 * s, base - 70 * s, cx + 70 * s, base), radius=int(20 * s * S), fill=NAVY3)
    # tête
    hy = base - 380 * s
    d.ellipse(P(cx - 78 * s, hy - 78 * s, cx + 78 * s, hy + 78 * s), fill=CREAM)
    d.pieslice(P(cx - 82 * s, hy - 86 * s, cx + 82 * s, hy + 60 * s), 180, 360, fill=INK)  # cheveux
    ex = 26 * s + look * 10 * s
    for sx in (-1, 1):
        d.ellipse(P(cx + sx * 28 * s + look * 10 * s - 9 * s, hy + 8 * s, cx + sx * 28 * s + look * 10 * s + 9 * s, hy + 26 * s), fill=INK)
    if mood == "ok":
        d.arc(P(cx - 26 * s, hy + 20 * s, cx + 26 * s, hy + 56 * s), 20, 160, fill=INK, width=int(7 * s * S))
    elif mood == "sad":
        d.arc(P(cx - 24 * s, hy + 44 * s, cx + 24 * s, hy + 74 * s), 200, 340, fill=INK, width=int(7 * s * S))
        d.ellipse(P(cx + 40 * s, hy + 30 * s, cx + 52 * s, hy + 50 * s), fill=(120, 190, 255))  # goutte
    else:
        d.line(P(cx - 20 * s, hy + 48 * s, cx + 20 * s, hy + 48 * s), fill=INK, width=int(7 * s * S))

def crt(d, cx, cy, w=520, screen=(30, 60, 110), gray=False):
    h = w * 0.78
    body = (205, 198, 182) if not gray else (130, 130, 135)
    d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=40 * S, fill=body)
    d.rounded_rectangle(P(cx - w / 2 + 40, cy - h / 2 + 40, cx + w / 2 - 40, cy + h / 2 - 80), radius=26 * S, fill=screen)
    d.rectangle(P(cx - 90, cy + h / 2, cx + 90, cy + h / 2 + 40), fill=body)
    d.rounded_rectangle(P(cx - 170, cy + h / 2 + 34, cx + 170, cy + h / 2 + 62), radius=14 * S, fill=body)
    d.ellipse(P(cx + w / 2 - 80, cy + h / 2 - 60, cx + w / 2 - 60, cy + h / 2 - 40), fill=GRN if not gray else RED)
    return (cx - w / 2 + 40, cy - h / 2 + 40, cx + w / 2 - 40, cy + h / 2 - 80)

def jacket(d, cx, cy, s=1.0, col=(214, 160, 120)):
    pts = [(-70, -90), (-25, -105), (0, -80), (25, -105), (70, -90), (120, -20), (95, 0), (70, -30), (70, 100), (-70, 100), (-70, -30), (-95, 0), (-120, -20)]
    d.polygon([((cx + x * s) * S, (cy + y * s) * S) for x, y in pts], fill=col)
    d.line(P(cx, cy - 80 * s, cx, cy + 100 * s), fill=INK, width=int(5 * s * S))

def rot_arrows(d, cx, cy, r, col=YEL):
    d.arc(P(cx - r, cy - r * 0.32, cx + r, cy + r * 0.32), 10, 170, fill=col, width=8 * S)
    d.polygon(P(cx - r - 14, cy + 6, cx - r + 22, cy + 6, cx - r + 2, cy - 26), fill=col)

def bills(d, cx, cy, n=5, s=1.0):
    for i in range(n):
        x = cx + (i - n / 2) * 70 * s + random.uniform(-10, 10)
        y = cy - (i % 3) * 18 * s
        d.rounded_rectangle(P(x - 90 * s, y - 40 * s, x + 90 * s, y + 40 * s), radius=10 * S, fill=(70, 150, 90), outline=(40, 100, 60), width=4 * S)
        d.ellipse(P(x - 24 * s, y - 24 * s, x + 24 * s, y + 24 * s), outline=(200, 235, 200), width=5 * S)
        text(d, (x, y), "$", F("Inter-Black.otf", int(34 * s)), (200, 235, 200))

def flame(d, cx, base, h, w):
    for col, k in ((RED, 1.0), (ORA, 0.72), (YEL, 0.45)):
        pts = []
        for i in range(0, 181, 12):
            a = math.radians(i)
            r = w / 2 * k
            x = cx - math.cos(a) * r
            y = base - math.sin(a) * h * k * (0.6 + 0.4 * abs(math.sin(a * 3)))
            pts.append((x * S, y * S))
        pts.append((cx * S, (base - h * k * 1.25) * S))
        d.polygon(pts[:8] + [pts[-1]] + pts[8:-1], fill=col)

def signature_curve(d, pts, upto=1.0, col_up=GRN, col_down=RED, label=None):
    """Le fil Revers : la courbe de l'entreprise qui traverse tout l'épisode."""
    n = max(2, int(len(pts) * upto))
    for i in range(n - 1):
        a, b = pts[i], pts[i + 1]
        col = col_up if b[1] <= a[1] else col_down
        d.line(P(*a, *b), fill=col, width=16 * S)
        d.ellipse(P(b[0] - 8, b[1] - 8, b[0] + 8, b[1] + 8), fill=col)
    x, y = pts[n - 1]
    d.ellipse(P(x - 22, y - 22, x + 22, y + 22), fill=CREAM, outline=INK, width=6 * S)
    if label:
        pill(d, x, y - 70, label, fg=INK, bg=CREAM)

def city(d, base, col=NAVY2):
    random.seed(3); x = 0
    while x < W:
        w = random.randint(70, 150); h = random.randint(120, 380)
        d.rectangle(P(x, base - h, x + w, base), fill=col)
        for wy in range(int(base - h + 20), int(base - 20), 46):
            for wx in range(x + 16, x + w - 20, 34):
                if random.random() < 0.35: d.rectangle(P(wx, wy, wx + 14, wy + 20), fill=(60, 72, 120))
        x += w + 6
    # tour d'horloge générique (Londres)
    d.rectangle(P(820, base - 560, 880, base), fill=col)
    d.polygon(P(810, base - 560, 890, base - 560, 850, base - 650), fill=col)
    d.ellipse(P(828, base - 520, 872, base - 476), fill=(255, 230, 160))

def finish(im, path):
    im = im.resize((W, H), Image.LANCZOS)
    random.seed(7)
    g = Image.effect_noise((W, H), 18).convert("RGB")
    im = Image.blend(im, g, 0.04)
    im.save(path, quality=92)
    return im

random.seed(1)
# 1. Ouverture
im, d = canvas()
d.ellipse(P(140, 700, 940, 1500), fill=NAVY2)
flame(d, 540, 1260, 520, 560)
bills(d, 540, 1270, 6, 1.1); bills(d, 520, 1330, 5, 1.1)
title_box(d, "Un des pires flops de la bulle Internet")
text(d, (480, 560), "250 000 $", F("Inter-Black.otf", 150), RED, stroke=10)
text(d, (480, 670), "par jour", F("Inter-ExtraBold.otf", 60), CREAM, stroke=6)
sub(d, [("135", YEL), ("millions", CREAM)], cy=1560)
a = finish(im, "/tmp/flat1.jpg")

# 2. Le Fondateur + le fil Revers qui monte
im, d = canvas()
city(d, 1180)
d.rectangle(P(0, 1180, W, H), fill=(22, 28, 52))
sc = crt(d, 640, 860, 440)
jacket(d, (sc[0] + sc[2]) / 2 / S * S / S if False else 640, 820, 0.9)
rot_arrows(d, 640, 880, 120)
character(d, 270, 1240, 0.95, "ok", look=1)
pill(d, 480, 330, "QG : CARNABY STREET", fg=YEL)
signature_curve(d, [(80, 1640), (240, 1600), (400, 1560), (560, 1470), (700, 1400), (840, 1330)], 1.0, label="1999")
sub(d, [("3D,", GRN), ("et", CREAM)], cy=1310)
b = finish(im, "/tmp/flat2.jpg")

# 3. La chute
im, d = canvas()
d.rectangle(P(0, 1180, W, H), fill=(22, 28, 52))
sc = crt(d, 600, 760, 500, screen=(230, 230, 230), gray=True)
x0, y0, x1, y1 = sc
text(d, ((x0 + x1) / 2, y0 + 70), "CHARGEMENT…", F("Inter-Bold.otf", 34), INK)
d.rounded_rectangle(P(x0 + 40, y0 + 120, x1 - 40, y0 + 160), radius=20 * S, outline=INK, width=4 * S)
d.rounded_rectangle(P(x0 + 46, y0 + 126, x0 + 46 + (x1 - x0 - 92) * 0.14, y0 + 154), radius=14 * S, fill=YEL)
text(d, ((x0 + x1) / 2, y0 + 210), "14 %", F("Inter-Black.otf", 54), INK)
# carton + personnage assis
d.rectangle(P(160, 1080, 420, 1240), fill=(190, 140, 90)); d.line(P(160, 1120, 420, 1120), fill=(150, 105, 65), width=6 * S)
character(d, 290, 1100, 0.8, "sad", tie=RED, look=-1)
signature_curve(d, [(80, 1640), (240, 1600), (400, 1560), (560, 1470), (640, 1450), (700, 1520), (760, 1640), (820, 1780)], 1.0, label="MAI 2000")
im2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
f = F("Inter-Black.otf", 120); tw = d2.textlength("FAILLITE", font=f)
st = Image.new("RGBA", (int(tw + 120 * S), int(200 * S)), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
ds.rounded_rectangle((10, 10, st.width - 10, st.height - 10), radius=24 * S, outline=RED, width=14 * S)
ds.text((st.width / 2, st.height / 2), "FAILLITE", font=f, fill=RED, anchor="mm")
st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
im = im.convert("RGBA"); im.alpha_composite(st, (int(480 * S - st.width / 2), int(420 * S - st.height / 2))); im = im.convert("RGB"); d = ImageDraw.Draw(im)
sub(d, [("liquidation,", RED)], cy=1310)
c = finish(im, "/tmp/flat3.jpg")

# 4. Retournement + fin
im, d = canvas()
d.rectangle(P(0, 0, W / 2, H), fill=(30, 30, 36))
text(d, (270, 250), "1999", F("Inter-Black.otf", 90), (150, 150, 160))
text(d, (750, 250), "2026", F("Inter-Black.otf", 90), YEL)
crt(d, 270, 470, 320, screen=(70, 70, 78), gray=True)
d.rounded_rectangle(P(670, 320, 830, 620), radius=32 * S, fill=INK)
d.rounded_rectangle(P(682, 338, 818, 602), radius=22 * S, fill=CREAM)
jacket(d, 750, 460, 0.5); rot_arrows(d, 750, 505, 58, col=GRN)
text(d, (480, 740), "AVOIR RAISON", F("Inter-Black.otf", 96), CREAM, stroke=10)
text(d, (480, 855), "TROP TÔT", F("Inter-Black.otf", 120), RED, stroke=10)
character(d, 760, 1230, 0.6, "ok", look=-1)
character(d, 210, 1230, 0.6, "sad", tie=RED, look=1)
signature_curve(d, [(80, 1700), (240, 1660), (400, 1600), (520, 1580), (580, 1720), (640, 1760), (720, 1680), (800, 1590), (860, 1510)], 1.0, label="AUJOURD'HUI")
sub(d, [("d'avance.", GRN)], cy=1310)
e = finish(im, "/tmp/flat4.jpg")

# planche
sheet = Image.new("RGB", (4 * 540 + 5 * 30, 960 + 150), (245, 242, 236))
ds = ImageDraw.Draw(sheet)
labels = ["1 · Ouverture : image choc dessinée", "2 · Le Fondateur + le fil qui monte", "3 · La chute : le fil plonge", "4 · Retournement : 1999 vs 2026"]
for i, (img, lab) in enumerate(zip([a, b, c, e], labels)):
    x = 30 + i * 570
    sheet.paste(img.resize((540, 960), Image.LANCZOS), (x, 120))
    ds.text((x + 270, 80), lab, font=ImageFont.truetype(FD + "Inter-Bold.otf", 24), fill=INK, anchor="mm")
ds.text((30, 30), "Revers « flat » : croquis de direction artistique (épisode exemple : Boo.com)", font=ImageFont.truetype(FD + "Inter-ExtraBold.otf", 30), fill=INK)
sheet.save("/tmp/planche_flat.jpg", quality=92)
print("ok")
