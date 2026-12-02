# Boo.com en style minimaliste « Papier » : une illustration au trait par plan (planches à valider avant montage)
import math, os, sys, importlib.util, re
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "/home/claude/business")
import render_story as R
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ep", os.path.join(HERE, "episode.py"))
ep = importlib.util.module_from_spec(spec); sys.modules["render_story"] = R; spec.loader.exec_module(ep)
SUBS = R.chunk_from_phrases(R.load_words(os.path.join(HERE, "words.json"), ep.FIXES), ep.SUB_PHRASES)

W, H, S = 1080, 1920, 2
BG, INK, MUTE, SOFT = (239, 235, 227), (20, 20, 20), (150, 144, 134), (226, 220, 208)
RED, GRN = (214, 38, 61), (30, 140, 90)
FI = "/usr/share/fonts/opentype/inter/"
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
def F(n, s): return ImageFont.truetype(FI + n, int(s * S))
CX, CY = 540, 720   # centre des illustrations (zone libre de l'interface TikTok)
SUB_CX = 540        # sous-titres centrés, mais limités à 680 px pour ne pas toucher la colonne d'icônes TikTok
SUB_MAXW = 680
LW = 6              # épaisseur du trait

class Pen:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), BG); self.d = ImageDraw.Draw(self.im); self.k = 1.0
    def T(self, x, y):
        return (CX + (x - CX) * self.k) * S, (CY + (y - CY) * self.k) * S
    def F(self, n, s):
        return F(n, s * self.k)
    def line(self, pts, c=INK, w=LW, closed=False):
        pts = [self.T(x, y) for x, y in pts]
        if closed: pts = pts + [pts[0]]
        self.d.line(pts, fill=c, width=int(w * S), joint="curve")
        r = w * S / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    def poly(self, pts, fill=None, c=INK, w=LW):
        q = [self.T(x, y) for x, y in pts]
        if fill: self.d.polygon(q, fill=fill)
        if c: self.line(pts, c, w, closed=True)
    def rect(self, x0, y0, x1, y1, r=0, c=INK, w=LW, fill=None):
        a, b = self.T(x0, y0); c2, d2 = self.T(x1, y1)
        self.d.rounded_rectangle((a, b, c2, d2), radius=int(r * S * self.k), outline=c, width=int(w * S) if c else 0, fill=fill)
    def circle(self, cx, cy, r, c=INK, w=LW, fill=None):
        x, y = self.T(cx, cy); r = r * self.k * S
        self.d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=int(w * S) if c else 0, fill=fill)
    def arc(self, cx, cy, rx, ry, a0, a1, c=INK, w=LW):
        x, y = self.T(cx, cy); rx, ry = rx * self.k * S, ry * self.k * S
        self.d.arc((x - rx, y - ry, x + rx, y + ry), a0, a1, fill=c, width=int(w * S))
    def pie(self, cx, cy, r, a0, a1, fill):
        x, y = self.T(cx, cy); r = r * self.k * S
        self.d.pieslice((x - r, y - r, x + r, y + r), a0, a1, fill=fill)
    def text(self, xy, s, f, c=INK, a="mm"):
        self.d.text(self.T(*xy), s, font=f, fill=c, anchor=a)
    def dashed(self, pts, c=INK, w=LW, dash=18, gap=14):
        seg = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / 4))
            seg += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        acc, on, cur = 0, True, []
        for a, b in zip(seg, seg[1:]):
            acc += math.hypot(b[0] - a[0], b[1] - a[1]); cur.append(a)
            if acc >= (dash if on else gap):
                if on and len(cur) > 1: self.line(cur + [b], c, w)
                on, acc, cur = not on, 0, []

def rot(pts, cx, cy, ang):
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

# ------------------------------------------------------------------ objets
def bill(p, cx, cy, s=1.0, ang=0, c=INK):
    w, h = 170 * s, 84 * s
    box = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    p.poly(rot(box, cx, cy, ang), fill=BG, c=c, w=5)
    q = rot([(cx - w / 2 + 16 * s, cy - h / 2 + 14 * s), (cx + w / 2 - 16 * s, cy - h / 2 + 14 * s), (cx + w / 2 - 16 * s, cy + h / 2 - 14 * s), (cx - w / 2 + 16 * s, cy + h / 2 - 14 * s)], cx, cy, ang)
    p.line(q, c, 2.5, closed=True)
    p.circle(cx, cy, 20 * s, c, 4)
    p.text((cx, cy + 1), "$", p.F("InterDisplay-Bold.otf", 24 * s), c)

def flame(p, cx, base, h, w, c=RED):
    for k in (1.0, 0.55):
        pts = []
        for i in range(41):
            t = i / 40 * math.pi * 2
            x = math.sin(t) * w / 2 * k
            y = -(1 - math.cos(t)) / 2 * h * k
            x *= (1 - (-y / (h * k)) ** 1.6) if y < 0 else 1
            pts.append((cx + x, base + y * 1.0 - 0 if True else 0))
        p.line(pts, c, 5, closed=True)

def crt(p, cx, cy, w=420, c=INK):
    h = w * 0.78
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 36, c, fill=BG)
    p.rect(cx - w / 2 + 32, cy - h / 2 + 32, cx + w / 2 - 32, cy + h / 2 - 72, 20, c, 5)
    p.circle(cx + w / 2 - 60, cy + h / 2 - 38, 9, c, 4)
    p.line([(cx - 55, cy + h / 2), (cx - 75, cy + h / 2 + 50), (cx + 75, cy + h / 2 + 50), (cx + 55, cy + h / 2)], c)
    return (cx - w / 2 + 32, cy - h / 2 + 32, cx + w / 2 - 32, cy + h / 2 - 72)

def phone(p, cx, cy, h=520, c=INK):
    w = h * 0.5
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 44, c, fill=BG)
    p.rect(cx - 34, cy - h / 2 + 20, cx + 34, cy - h / 2 + 36, 8, c, 3)
    return (cx - w / 2 + 22, cy - h / 2 + 56, cx + w / 2 - 22, cy + h / 2 - 40)

def jacket(p, cx, cy, s=1.0, c=INK):
    pts = [(-70, -90), (-25, -105), (0, -80), (25, -105), (70, -90), (120, -20), (95, 0), (70, -30), (70, 100), (-70, 100), (-70, -30), (-95, 0), (-120, -20)]
    p.line([(cx + x * s, cy + y * s) for x, y in pts], c, 5, closed=True)
    p.line([(cx, cy - 80 * s), (cx, cy + 100 * s)], c, 3)

def tshirt(p, cx, cy, s=1.0, c=INK):
    pts = [(-40, -80), (-15, -70), (15, -70), (40, -80), (100, -45), (80, -5), (55, -20), (55, 90), (-55, 90), (-55, -20), (-80, -5), (-100, -45)]
    p.line([(cx + x * s, cy + y * s) for x, y in pts], c, 5, closed=True)
    p.arc(cx, cy - 72 * s, 16 * s, 12 * s, 0, 180, c, 4)

def orbit(p, cx, cy, r, c=RED):
    p.arc(cx, cy, r, r * 0.28, 15, 165, c, 5)
    a = math.radians(165); x, y = cx + r * math.cos(a), cy + r * 0.28 * math.sin(a)
    p.poly([(x - 18, y - 2), (x + 10, y - 18), (x + 8, y + 14)], fill=c, c=c, w=2)

def person(p, cx, base, s=1.0, c=INK):
    p.circle(cx, base - 250 * s, 46 * s, c, 5, fill=BG)
    p.line([(cx - 80 * s, base), (cx - 80 * s, base - 110 * s)], c, 5)
    p.arc(cx, base - 110 * s, 80 * s, 80 * s, 180, 360, c, 5)
    p.line([(cx + 80 * s, base - 110 * s), (cx + 80 * s, base)], c, 5)

def star(p, cx, cy, r, c=INK, fill=None):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + i * 36)),
            cy + (r if i % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
    p.poly(pts, fill=fill, c=c, w=4)

def cursor(p, x, y, s=1.0, c=INK):
    pts = [(0, 0), (0, 70), (18, 54), (32, 84), (44, 78), (30, 50), (54, 50)]
    p.poly([(x + a * s, y + b * s) for a, b in pts], fill=BG, c=c, w=4)

def cart(p, cx, cy, s=1.0, c=INK):
    p.line([(cx - 190 * s, cy - 120 * s), (cx - 140 * s, cy - 120 * s), (cx - 90 * s, cy + 60 * s), (cx + 130 * s, cy + 60 * s)], c, 6)
    p.line([(cx - 125 * s, cy - 70 * s), (cx + 170 * s, cy - 70 * s), (cx + 140 * s, cy + 20 * s), (cx - 100 * s, cy + 20 * s)], c, 6)
    p.circle(cx - 70 * s, cy + 105 * s, 22 * s, c, 6); p.circle(cx + 110 * s, cy + 105 * s, 22 * s, c, 6)

def calendar(p, cx, cy, s=1.0, c=INK):
    p.rect(cx - 130 * s, cy - 110 * s, cx + 130 * s, cy + 130 * s, 22, c, fill=BG)
    p.line([(cx - 130 * s, cy - 50 * s), (cx + 130 * s, cy - 50 * s)], c, 5)
    for k in (-1, 1): p.line([(cx + k * 60 * s, cy - 135 * s), (cx + k * 60 * s, cy - 85 * s)], c, 6)

# ------------------------------------------------------------------ plans
def s01(p):  # 0.0 accroche : billets qui brûlent + le rythme de dépense
    p.text((CX, 380), "250 000 $", F("InterDisplay-Black.otf", 150))
    p.text((CX, 490), "par jour", ImageFont.truetype(LORA, 58 * S), RED)
    for i, (dx, dy, a) in enumerate([(-110, 900, -8), (90, 905, 6), (0, 860, -2), (-50, 815, 9), (60, 790, -6)]):
        bill(p, CX + dx, dy, 1.15, a)
    flame(p, CX - 10, 760, 230, 170)
    flame(p, CX + 120, 790, 140, 100)
    flame(p, CX - 140, 800, 120, 90)

def s02(p):  # 2.2 dépensés en 18 mois : sablier qui se vide de billets
    x0, x1, y0, y1 = CX - 170, CX + 170, 430, 1030
    p.line([(x0 - 30, y0), (x1 + 30, y0)], INK, 8); p.line([(x0 - 30, y1), (x1 + 30, y1)], INK, 8)
    p.line([(x0, y0), (CX - 18, 730), (x0, y1)], INK, 6); p.line([(x1, y0), (CX + 18, 730), (x1, y1)], INK, 6)
    p.poly([(x0 + 40, 470), (x1 - 40, 470), (CX + 14, 700), (CX - 14, 700)], fill=SOFT, c=None)
    for k in range(5): p.line([(CX, 740 + k * 30), (CX, 752 + k * 30)], RED, 5)
    p.poly([(CX - 120, 1000), (CX + 120, 1000), (CX, 930)], fill=RED, c=RED, w=3)

def s03(p):  # 4.2 un site de vêtements presque impossible à ouvrir : écran + cintre + attente
    sx0, sy0, sx1, sy1 = crt(p, CX, CY, 520)
    hx, hy = (sx0 + sx1) / 2, (sy0 + sy1) / 2 - 20
    p.arc(hx, hy - 62, 18, 18, 180, 400, INK, 5)
    p.line([(hx, hy - 44), (hx, hy - 30), (hx - 110, hy + 40), (hx + 110, hy + 40), (hx, hy - 30)], INK, 5)
    for i in range(12):
        a = math.radians(i * 30); r0, r1 = 30, 48
        col = RED if i < 3 else (205, 198, 186)
        p.line([(hx + r0 * math.cos(a), hy + 110 + r0 * math.sin(a)), (hx + r1 * math.cos(a), hy + 110 + r1 * math.sin(a))], col, 7)

def s04(p):  # 8.3 Londres, 1999 : ligne d'horizon
    base = 960
    pts = [(120, base), (120, 820), (200, 820), (200, 760), (270, 760), (270, base - 100), (330, base - 100), (330, 700),
           (400, 700), (400, 880), (470, 880), (470, 620), (490, 520), (510, 470), (530, 520), (550, 620), (550, 880),
           (610, 880), (610, 780), (700, 780), (700, 840), (760, 840), (760, 720), (840, 720), (840, 860), (960, 860), (960, base)]
    p.line(pts, INK, 5)
    p.circle(510, 590, 26, INK, 4); p.line([(510, 590), (510, 572)], INK, 3); p.line([(510, 590), (524, 596)], INK, 3)
    p.line([(80, base), (1000, base)], INK, 5)
    p.circle(820, 520, 46, RED, 5)  # soleil couchant, seule couleur

def s05(p):  # 10.7 deux jeunes Suédois : deux silhouettes + les livres de leur 1re boîte
    person(p, CX - 110, 1000, 1.1); person(p, CX + 110, 1000, 1.1)
    for i, (w, col) in enumerate([(200, INK), (180, INK), (210, RED), (170, INK)]):
        y = 640 - i * 46
        p.rect(CX - w / 2, y - 40, CX + w / 2, y, 6, col, 5, fill=BG)
        p.line([(CX - w / 2 + 20, y - 20), (CX - w / 2 + 60, y - 20)], col, 3)

def s06(p):  # 13.5 le site de mode le plus ambitieux de la planète : globe + vêtements en orbite
    p.circle(CX, CY, 200, INK, 6)
    p.arc(CX, CY, 200, 70, 0, 360, INK, 4); p.arc(CX, CY, 80, 200, 0, 360, INK, 4)
    p.line([(CX, CY - 200), (CX, CY + 200)], INK, 4)
    p.arc(CX, CY, 340, 120, 195, 345, RED, 5); p.arc(CX, CY, 340, 120, 15, 165, RED, 5)
    tshirt(p, CX - 330, CY - 20, 0.55); jacket(p, CX + 330, CY + 20, 0.5)
    hx, hy = CX + 30, CY - 300
    p.arc(hx, hy - 26, 12, 12, 180, 400, INK, 4)
    p.line([(hx, hy - 14), (hx - 70, hy + 30), (hx + 70, hy + 30), (hx, hy - 14)], INK, 4)

def s07(p):  # 16.2 7 langues, 18 monnaies : bulles + pièces
    for i, (dx, dy, w) in enumerate([(-170, -230, 230), (110, -280, 200), (-40, -110, 260)]):
        x, y = CX + dx, CY + dy
        p.rect(x - w / 2, y - 60, x + w / 2, y + 60, 40, INK, 5, fill=BG)
        p.poly([(x - 30, y + 58), (x - 6, y + 58), (x - 40, y + 95)], fill=BG, c=None)
        p.line([(x - 30, y + 60), (x - 40, y + 95), (x - 6, y + 60)], INK, 5)
        for k in range(3): p.circle(x - 40 + k * 40, y, 7, INK if i != 1 else RED, 0, fill=INK if i != 1 else RED)
    for i, (sym, dx) in enumerate(zip(["£", "$", "€", "¥", "kr"], [-260, -130, 0, 130, 260])):
        y = CY + 200 + (30 if i % 2 else 0)
        p.circle(CX + dx, y, 56, INK, 5, fill=BG)
        p.text((CX + dx, y + 2), sym, p.F("InterDisplay-Bold.otf", 46 if sym != "kr" else 38), RED if sym == "€" else INK)

def s08(p):  # 18.4 vêtements en 3D (le plan validé)
    sx0, sy0, sx1, sy1 = crt(p, CX, CY, 520)
    jacket(p, CX, (sy0 + sy1) / 2 - 10, 0.9); orbit(p, CX, (sy0 + sy1) / 2 + 50, 160)

def s09(p):  # 20.2 assistante virtuelle qui conseille à chaque clic : écran + bulle + curseur
    sx0, sy0, sx1, sy1 = crt(p, CX, CY, 520)
    p.rect(sx0 + 40, sy0 + 40, sx0 + 250, sy0 + 130, 30, RED, 5)
    for k in range(3): p.circle(sx0 + 100 + k * 45, sy0 + 85, 7, RED, 0, fill=RED)
    p.line([(sx0 + 70, sy0 + 130), (sx0 + 60, sy0 + 165), (sx0 + 100, sy0 + 130)], RED, 5)
    tshirt(p, sx1 - 110, sy1 - 90, 0.6)
    cursor(p, sx1 - 70, sy1 - 40, 1.1)
    for k in range(3):
        a = math.radians(200 + k * 35)
        p.line([(sx1 - 80 + 30 * math.cos(a), sy1 - 50 + 30 * math.sin(a)), (sx1 - 80 + 55 * math.cos(a), sy1 - 50 + 55 * math.sin(a))], INK, 4)

def s10(p):  # 24.6 avant d'avoir vendu un seul t-shirt : t-shirt sur cintre, étiquette, caisse à 0
    p.line([(CX - 260, 420), (CX + 260, 420)], INK, 6)
    p.arc(CX, 460, 16, 16, 180, 400, INK, 5)
    tshirt(p, CX, 640, 1.6)
    p.line([(CX + 80, 560), (CX + 170, 640)], INK, 3)
    p.poly([(CX + 150, 630), (CX + 240, 630), (CX + 260, 670), (CX + 240, 710), (CX + 150, 710)], fill=BG, c=RED, w=5)
    p.circle(CX + 168, 670, 8, RED, 4)
    p.rect(CX - 160, 920, CX + 160, 1040, 18, INK, 5, fill=BG)
    p.rect(CX - 120, 940, CX + 120, 990, 10, INK, 4)
    p.text((CX + 100, 966), "0", p.F("InterDisplay-Bold.otf", 40), RED, "rm")

def s11(p):  # 27.6 25 M$ en publicité : mégaphone qui crache des billets
    mx, my = CX - 160, CY
    p.poly([(mx - 90, my - 50), (mx, my - 60), (mx + 200, my - 170), (mx + 200, my + 170), (mx, my + 60), (mx - 90, my + 50)], fill=BG)
    p.rect(mx - 130, my - 50, mx - 90, my + 50, 10, INK, 5, fill=BG)
    p.line([(mx - 40, my + 55), (mx - 20, my + 160), (mx + 30, my + 160), (mx + 20, my + 60)], INK, 5)
    for k, (dx, dy, a) in enumerate([(320, -200, -18), (360, 0, 6), (300, 190, 20), (470, -110, -8), (450, 120, 14)]):
        bill(p, mx + dx, my + dy, 0.72, a)
    for k in range(3):
        p.arc(mx + 210, my, 40 + k * 30, 80 + k * 50, -40, 40, RED, 4)

def s12(p):  # 30.8 Concorde (silhouette générique d'avion supersonique)
    pts = [(200, 760), (300, 730), (740, 700), (900, 690), (960, 705), (900, 720), (740, 740), (340, 790), (220, 800)]
    p.poly(pts, fill=BG)
    p.poly([(420, 735), (640, 710), (760, 860), (720, 870)], fill=BG)
    p.poly([(280, 735), (340, 600), (380, 600), (370, 730)], fill=BG)
    for k in range(3): p.line([(180, 750 + k * 18), (110, 750 + k * 18)], RED, 4)

def s13(p):  # 32.7 palaces : lit + 5 étoiles
    p.rect(CX - 300, 820, CX + 300, 920, 16, INK, 6, fill=BG)
    p.rect(CX - 300, 700, CX - 260, 980, 10, INK, 6, fill=BG)
    p.rect(CX + 260, 760, CX + 300, 980, 10, INK, 6, fill=BG)
    p.rect(CX - 240, 760, CX - 100, 815, 24, INK, 5, fill=BG)
    p.arc(CX + 60, 830, 200, 40, 180, 360, INK, 5)
    for k in range(5): star(p, CX - 220 + k * 110, 520, 42, RED if k == 4 else INK, fill=RED if k == 4 else None)

def s14(p):  # 34.6 le site ouvre enfin (avec 6 mois de retard) : ruban coupé devant l'écran
    sx0, sy0, sx1, sy1 = crt(p, CX, CY - 60, 440)
    ry = CY + 250
    p.line([(CX - 330, ry), (CX - 26, ry - 6)], RED, 10); p.line([(CX - 26, ry - 6), (CX - 50, ry + 40)], RED, 8)
    p.line([(CX + 26, ry + 6), (CX + 330, ry)], RED, 10); p.line([(CX + 26, ry + 6), (CX + 56, ry + 44)], RED, 8)
    sx_, sy_ = CX, ry + 10
    p.line([(sx_ - 70, sy_ - 70), (sx_ + 20, sy_ + 20)], INK, 6); p.line([(sx_ + 70, sy_ - 70), (sx_ - 20, sy_ + 20)], INK, 6)
    p.circle(sx_ - 40, sy_ + 52, 26, INK, 5); p.circle(sx_ + 40, sy_ + 52, 26, INK, 5)
    calendar(p, sx1 + 40, sy0 + 10, 0.5)
    p.line([(sx1 + 5, sy0 - 15), (sx1 + 75, sy0 + 55)], RED, 5)

def s15(p):  # 38.5 il y a un problème : triangle d'alerte
    p.poly([(CX, CY - 230), (CX + 260, CY + 210), (CX - 260, CY + 210)], fill=BG, c=RED, w=12)
    p.line([(CX, CY - 80), (CX, CY + 70)], RED, 22); p.circle(CX, CY + 135, 16, RED, 0, fill=RED)

def s16(p):  # 40.4 la ligne du téléphone : téléphone + modem + fil jusqu'à l'écran
    p.poly([(170, 880), (410, 880), (380, 770), (200, 770)], fill=BG)
    p.circle(290, 828, 32, INK, 5); p.circle(290, 828, 8, INK, 0, fill=INK)
    p.arc(290, 760, 120, 46, 180, 360, INK, 16)
    p.rect(150, 742, 210, 776, 14, INK, 0, fill=INK); p.rect(370, 742, 430, 776, 14, INK, 0, fill=INK)
    p.rect(470, 830, 700, 900, 16, INK, 6, fill=BG)
    for k in range(4): p.circle(510 + k * 34, 865, 6, GRN if k < 2 else INK, 0, fill=GRN if k < 2 else INK)
    sx = crt(p, 780, 600, 300)
    p.line([(420, 850), (470, 860)], INK, 4)
    p.line([(700, 860), (760, 860), (760, 760)], INK, 4)
    for k in range(3): p.arc(585, 800, 25 + k * 22, 25 + k * 22, 220, 320, RED, 4)

def s17(p):  # 45.1 lente, très lente : escargot
    cx, cy = CX - 60, CY + 60
    for k in range(4): p.arc(cx, cy, 150 - k * 36, 150 - k * 36, 180 + k * 40, 540 - k * 10, INK, 6)
    p.line([(cx - 150, cy + 10), (cx - 150, cy + 150), (cx + 250, cy + 150), (cx + 280, cy + 110), (cx + 230, cy + 60), (cx + 160, cy + 60)], INK, 6)
    p.line([(cx + 220, cy + 70), (cx + 230, cy - 40)], INK, 5); p.line([(cx + 250, cy + 70), (cx + 290, cy - 30)], INK, 5)
    p.circle(cx + 230, cy - 46, 9, INK, 0, fill=INK); p.circle(cx + 293, cy - 36, 9, INK, 0, fill=INK)
    p.dashed([(cx - 330, cy + 150), (cx - 170, cy + 150)], RED, 5)

def s18(p):  # 47.6 site très lourd : poids posé sur l'écran qui ploie
    p.line([(CX - 300, 1010), (CX + 300, 1010)], INK, 6)
    crt(p, CX, 880, 300)
    p.poly([(CX - 170, 700), (CX + 170, 700), (CX + 130, 480), (CX - 130, 480)], fill=BG, c=INK)
    p.arc(CX, 470, 80, 70, 180, 360, INK, 8)
    p.text((CX, 600), "3D", p.F("InterDisplay-Black.otf", 92), RED)
    for k in (-1, 1): p.line([(CX + k * 190, 760), (CX + k * 210, 800)], INK, 4)

def s19(p):  # 50.2 une éternité à charger : écran + barre bloquée + sablier
    sx0, sy0, sx1, sy1 = crt(p, CX, CY, 520)
    p.rect(sx0 + 40, (sy0 + sy1) / 2 - 22, sx1 - 40, (sy0 + sy1) / 2 + 22, 22, INK, 5)
    p.rect(sx0 + 48, (sy0 + sy1) / 2 - 14, sx0 + 48 + (sx1 - sx0 - 96) * 0.14, (sy0 + sy1) / 2 + 14, 14, None, 0, fill=RED)
    hx, hy = CX, sy0 - 150
    p.line([(hx - 40, hy - 60), (hx + 40, hy - 60)], INK, 6); p.line([(hx - 40, hy + 60), (hx + 40, hy + 60)], INK, 6)
    p.line([(hx - 30, hy - 60), (hx, hy), (hx - 30, hy + 60)], INK, 5); p.line([(hx + 30, hy - 60), (hx, hy), (hx + 30, hy + 60)], INK, 5)

def s20(p):  # 52.8 sur Mac ça ne marche pas : ordinateur tout-en-un générique + croix
    p.rect(CX - 230, CY - 230, CX + 230, CY + 130, 40, INK, 6, fill=BG)
    p.rect(CX - 195, CY - 195, CX + 195, CY + 60, 18, INK, 4)
    p.line([(CX - 50, CY + 130), (CX - 70, CY + 220), (CX + 70, CY + 220), (CX + 50, CY + 130)], INK, 6)
    p.line([(CX - 70, CY - 140), (CX + 70, CY)], RED, 14); p.line([(CX + 70, CY - 140), (CX - 70, CY)], RED, 14)

def s21(p):  # 55.5 les clients abandonnent : caddie laissé sur place, traces qui partent
    cart(p, CX - 60, CY + 20, 1.0)
    p.dashed([(CX + 110, CY + 150), (CX + 230, CY + 140), (CX + 330, CY + 100)], RED, 5)
    p.line([(CX + 300, CY + 85), (CX + 335, CY + 98), (CX + 318, CY + 132)], RED, 5)

def s22(p):  # 58.3 l'argent part plus vite qu'il n'arrive : seau percé
    p.poly([(CX - 170, 520), (CX + 170, 520), (CX + 130, 880), (CX - 130, 880)], fill=BG)
    p.arc(CX, 520, 170, 34, 0, 360, INK, 5)
    p.arc(CX, 520, 170, 150, 180, 360, INK, 5)
    bill(p, CX - 40, 470, 0.7, -14); bill(p, CX + 70, 480, 0.7, 10)
    for k, (dx, a) in enumerate([(-80, -10), (40, 16), (-10, 4)]):
        p.circle(CX + dx, 860, 9, RED, 0, fill=RED)
        bill(p, CX + dx + k * 10, 960 + k * 60, 0.6, a, RED)

def s23(p):  # 61.0 placé en liquidation : le fil qui monte puis plonge
    pts = [(110, 980), (250, 930), (380, 860), (500, 760), (600, 700), (650, 690), (700, 760), (760, 940), (820, 1080)]
    p.line(pts[:6], INK, 6); p.line(pts[5:], RED, 6)
    p.circle(820, 1080, 14, RED, 0, fill=RED)
    p.line([(90, 1100), (900, 1100)], (205, 198, 186), 3)

def s24(p):  # 64.5 six mois après l'ouverture : vitrine fermée + cadenas
    p.rect(CX - 300, 470, CX + 300, 1020, 10, INK, 6, fill=BG)
    p.line([(CX - 340, 470), (CX + 340, 470)], INK, 8)
    for k in range(7): p.line([(CX - 300 + k * 100, 470), (CX - 250 + k * 100, 420)], INK, 4)
    p.line([(CX - 340, 420), (CX + 340, 420)], INK, 5)
    for k in range(9): p.line([(CX - 290, 520 + k * 55), (CX + 290, 520 + k * 55)], (205, 198, 186), 4)
    p.rect(CX - 80, 740, CX + 80, 870, 16, RED, 6, fill=BG)
    p.arc(CX, 740, 55, 70, 180, 360, RED, 8)
    p.circle(CX, 800, 12, RED, 0, fill=RED)

def s25(p):  # 66.7 revendu pour moins de 2 M$ : grande barre vide vs minuscule barre rouge
    p.line([(200, 1040), (880, 1040)], INK, 5)
    p.rect(300, 420, 480, 1040, 14, INK, 6)
    p.rect(620, 1028, 800, 1040, 4, None, 0, fill=RED)
    p.dashed([(480, 420), (700, 420)], (205, 198, 186), 4)

def s26(p):  # 71.3 le plus fou ? : flèche demi-tour (le « revers »)
    p.arc(CX, CY, 200, 200, 180, 360, INK, 12)
    p.line([(CX - 200, CY), (CX - 200, CY + 220)], INK, 12)
    p.line([(CX + 200, CY), (CX + 200, CY + 140)], RED, 12)
    p.poly([(CX + 140, CY + 130), (CX + 260, CY + 130), (CX + 200, CY + 230)], fill=RED, c=RED, w=4)

def s27(p):  # 73.0 aujourd'hui, acheter en ligne : smartphone + t-shirt + bouton
    sx0, sy0, sx1, sy1 = phone(p, CX, CY, 600)
    tshirt(p, CX, sy0 + 150, 0.9)
    p.rect(sx0 + 30, sy1 - 90, sx1 - 30, sy1 - 30, 30, None, 0, fill=INK)
    p.line([(CX - 18, sy1 - 60), (CX - 4, sy1 - 46), (CX + 22, sy1 - 74)], BG, 5)
    cursor(p, sx1 - 40, sy1 - 70, 0.9)

def s28(p):  # 75.5 photos à 360°, c'est devenu normal : smartphone + veste qui tourne + validé
    sx0, sy0, sx1, sy1 = phone(p, CX, CY, 600)
    jacket(p, CX, sy0 + 190, 0.85); orbit(p, CX, sy0 + 250, 120, GRN)
    p.circle(sx1 + 30, sy0 + 10, 44, GRN, 6, fill=BG)
    p.line([(sx1 + 10, sy0 + 10), (sx1 + 26, sy0 + 28), (sx1 + 54, sy0 - 10)], GRN, 7)

def s29(p):  # 78.3 20 ans d'avance : l'écran d'hier → le téléphone d'aujourd'hui
    crt(p, CX - 210, CY, 300)
    sx0, sy0, sx1, sy1 = phone(p, CX + 250, CY, 400)
    jacket(p, CX + 250, CY - 30, 0.55); orbit(p, CX + 250, CY + 10, 80)
    p.dashed([(CX - 30, CY), (CX + 130, CY)], RED, 6)
    p.line([(CX + 110, CY - 22), (CX + 135, CY), (CX + 110, CY + 22)], RED, 6)

def s30(p):  # 81.2 et toi, tu attends combien de temps ? : chronomètre + bulle commentaire
    p.circle(CX - 60, CY, 210, INK, 8, fill=BG)
    p.rect(CX - 90, CY - 260, CX - 30, CY - 220, 8, INK, 6)
    for k in range(12):
        a = math.radians(k * 30)
        p.line([(CX - 60 + 175 * math.cos(a), CY + 175 * math.sin(a)), (CX - 60 + 195 * math.cos(a), CY + 195 * math.sin(a))], INK, 4)
    p.pie(CX - 60, CY, 160, -90, -20, (242, 200, 205))
    p.line([(CX - 60, CY), (CX - 60 + 150 * math.cos(math.radians(-20)), CY + 150 * math.sin(math.radians(-20)))], RED, 8)
    p.rect(CX + 130, CY + 150, CX + 330, CY + 270, 34, INK, 5, fill=BG)
    p.line([(CX + 170, CY + 270), (CX + 160, CY + 315), (CX + 210, CY + 270)], INK, 5)
    for k in range(3): p.circle(CX + 190 + k * 40, CY + 210, 8, INK, 0, fill=INK)

def s31(p):  # 85.1 fin : signature + flèche vers l'abonnement
    p.text((CX, 700), "REVERS", F("InterDisplay-Black.otf", 110))
    p.line([(CX - 60, 780), (CX + 60, 780)], RED, 6)
    pts = []
    for i in range(41):
        k = i / 40
        pts.append((520 + 380 * k, 1215 - 117 * math.sin(k * math.pi / 2) ** 0.7))
    for i in range(0, 40, 3): p.line(pts[i:i + 2], RED, 7)
    p.line([(860, 1072), (897, 1098), (860, 1124)], RED, 7)

PLANS = [  # (début, fin, dessin) — un plan toutes les 2 à 5 s
    (0.0, 2.2, s01), (2.2, 4.2, s02), (4.2, 8.3, s03), (8.3, 10.7, s04), (10.7, 13.5, s05), (13.5, 16.2, s06),
    (16.2, 18.4, s07), (18.4, 20.2, s08), (20.2, 24.6, s09), (24.6, 27.6, s10), (27.6, 30.8, s11), (30.8, 32.7, s12),
    (32.7, 34.6, s13), (34.6, 38.5, s14), (38.5, 40.4, s15), (40.4, 45.1, s16), (45.1, 47.6, s17), (47.6, 50.2, s18),
    (50.2, 52.8, s19), (52.8, 55.5, s20), (55.5, 58.3, s21), (58.3, 61.0, s22), (61.0, 64.5, s23), (64.5, 66.7, s24),
    (66.7, 71.3, s25), (71.3, 73.0, s26), (73.0, 75.5, s27), (75.5, 78.3, s28), (78.3, 81.2, s29), (81.2, 85.1, s30),
    (85.1, 88.6, s31),
]

SCALE = {"s01": 1.0, "s23": 1.0, "s31": 1.0, "s04": 1.0, "s16": 1.1, "s12": 1.05, "s07": 1.2, "s06": 1.15, "s29": 1.15,
         "s24": 1.15, "s25": 1.15, "s02": 1.15, "s10": 1.15, "s13": 1.2, "s11": 1.15, "s22": 1.15, "s18": 1.15}

SUBCOL = {"dépensés": RED, "impossible": RED, "ambitieux": GRN, "3d": GRN, "problème": RED, "lente": RED,
          "lourd": RED, "éternité": RED, "abandonnent": RED, "liquidation": RED, "revendu": RED, "normal": GRN,
          "davance": GRN}

def subtitle(p, txt, cy=1330):
    size = 80
    f = F("InterDisplay-Bold.otf", size)
    words = txt.split(" ")
    lines, cur = [], []
    for w in words:  # 2 lignes max, coupure équilibrée
        cur.append(w)
    full = " ".join(words)
    if p.d.textlength(full, font=f) / S <= SUB_MAXW:
        lines = [words]
    else:
        best = None
        for k in range(1, len(words)):
            a, b = " ".join(words[:k]), " ".join(words[k:])
            m = max(p.d.textlength(a, font=f), p.d.textlength(b, font=f))
            if best is None or m < best[0]: best = (m, k)
        lines = [words[:best[1]], words[best[1]:]]
    while max(p.d.textlength(" ".join(l), font=f) / S for l in lines) > SUB_MAXW and size > 56:  # jamais hors zone
        size -= 4; f = F("InterDisplay-Bold.otf", size)
    for li, ln in enumerate(lines):
        y = cy + (li - (len(lines) - 1) / 2) * 96
        tw = p.d.textlength(" ".join(ln), font=f) / S
        x = SUB_CX - tw / 2
        for w in ln:
            k = re.sub(r"[^\w]", "", w.lower())
            p.text((x, y), w, f, SUBCOL.get(k, INK), "lm")
            x += p.d.textlength(w + " ", font=f) / S

def sub_at(t0, t1):
    best = None
    for s, e, ph in SUBS:
        ov = min(e, t1) - max(s, t0)
        if ov > 0 and (best is None or ov > best[0]): best = (ov, ph)
    return best[1] if best else ""

if __name__ == "__main__":
    out = os.path.join(HERE, "work_mini"); os.makedirs(out, exist_ok=True)
    thumbs = []
    for n, (t0, t1, fn) in enumerate(PLANS, 1):
        p = Pen(); p.k = SCALE.get(fn.__name__, 1.3); fn(p); p.k = 1.0; subtitle(p, sub_at(t0, t1))
        im = p.im.resize((W, H), Image.LANCZOS)
        path = os.path.join(out, f"plan_{n:02d}.jpg"); im.save(path, quality=92)
        thumbs.append((n, t0, t1, im))
    # planches de 8 plans
    tw, th = 360, 640
    for b in range(0, len(thumbs), 8):
        grp = thumbs[b:b + 8]
        sh = Image.new("RGB", (4 * tw + 5 * 20, 2 * (th + 60) + 20), (250, 249, 246)); d = ImageDraw.Draw(sh)
        for i, (n, t0, t1, im) in enumerate(grp):
            x, y = 20 + (i % 4) * (tw + 20), 20 + (i // 4) * (th + 60)
            d.text((x, y + 8), f"Plan {n}  ·  {t0:.1f}–{t1:.1f} s", font=ImageFont.truetype(FI + "Inter-Bold.otf", 22), fill=INK)
            sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 44))
            d.rectangle((x, y + 44, x + tw - 1, y + 44 + th - 1), outline=(205, 198, 186))
        sh.save(os.path.join(out, f"planche_{b // 8 + 1}.jpg"), quality=92)
    print("ok", len(thumbs))
