# Boo.com, style « Papier » enrichi (ligne claire : trait noir + aplats doux) — test sur les plans 1 à 8
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slides_mini as M
from slides_mini import Pen, CX, CY, INK, BG, RED, GRN, rot, F, LORA

SAND, SAND2 = (226, 206, 172), (205, 180, 140)
BLUE, BLUE2 = (183, 202, 219), (140, 166, 192)
PINK, YEL = (243, 196, 192), (246, 205, 96)
LGRN, MGRN = (186, 216, 190), (120, 170, 130)
GREY, GREY2 = (214, 208, 197), (188, 181, 168)
BLOB, SHAD = (231, 225, 213), (222, 215, 201)

def blob(p, cx, cy, r):  # grand disque doux derrière le sujet
    p.circle(cx, cy, r, None, 0, fill=BLOB)

def shadow(p, cx, cy, rx, ry=18):
    x, y = p.T(cx, cy); rx, ry = rx * p.k * 2, ry * p.k * 2
    p.d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=SHAD)

def bill(p, cx, cy, s=1.0, ang=0):
    w, h = 170 * s, 84 * s
    box = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    p.poly(rot(box, cx, cy, ang), fill=LGRN, c=INK, w=5)
    q = rot([(cx - w / 2 + 14 * s, cy - h / 2 + 12 * s), (cx + w / 2 - 14 * s, cy - h / 2 + 12 * s),
             (cx + w / 2 - 14 * s, cy + h / 2 - 12 * s), (cx - w / 2 + 14 * s, cy + h / 2 - 12 * s)], cx, cy, ang)
    p.line(q, MGRN, 3, closed=True)
    p.circle(cx, cy, 21 * s, INK, 4, fill=(225, 240, 226))
    p.text((cx, cy + 1), "$", p.F("InterDisplay-Bold.otf", 25 * s), INK)

def flame(p, cx, base, h, w):
    def shape(k, col, out=True):
        pts = []
        for i in range(61):
            t = i / 60
            y = base - h * k * t
            ww = w * k / 2 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - t) ** 0.35
            pts.append((cx + ww + 6 * math.sin(t * 9) * k, y))
        for i in range(60, -1, -1):
            t = i / 60
            y = base - h * k * t
            ww = w * k / 2 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - t) ** 0.35
            pts.append((cx - ww + 6 * math.sin(t * 7 + 1) * k, y))
        p.poly(pts, fill=col, c=INK if out else None, w=5)
    shape(1.0, RED); shape(0.68, (240, 120, 80), False); shape(0.4, YEL, False)

def crt(p, cx, cy, w=420, screen=BLUE):
    h = w * 0.78
    p.poly([(cx - 70, cy + h / 2 - 5), (cx - 95, cy + h / 2 + 55), (cx + 95, cy + h / 2 + 55), (cx + 70, cy + h / 2 - 5)], fill=SAND2)
    p.rect(cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 + 14, cy + h / 2 + 14, 36, None, 0, fill=SAND2)
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 36, INK, fill=SAND)
    p.rect(cx - w / 2 + 32, cy - h / 2 + 32, cx + w / 2 - 32, cy + h / 2 - 72, 20, INK, 5, fill=screen)
    p.line([(cx - w / 2 + 52, cy - h / 2 + 60), (cx - w / 2 + 52, cy - h / 2 + 110)], (235, 242, 248), 6)  # reflet
    p.circle(cx + w / 2 - 60, cy + h / 2 - 38, 10, INK, 4, fill=GRN)
    for k in range(3): p.line([(cx - w / 2 + 50 + k * 22, cy + h / 2 - 46), (cx - w / 2 + 50 + k * 22, cy + h / 2 - 30)], INK, 3)
    return (cx - w / 2 + 32, cy - h / 2 + 32, cx + w / 2 - 32, cy + h / 2 - 72)

def desk(p, y, x0=140, x1=940):
    p.rect(x0, y, x1, y + 34, 8, INK, 5, fill=SAND2)
    p.line([(x0 + 40, y + 34), (x0 + 40, y + 200)], INK, 5); p.line([(x1 - 40, y + 34), (x1 - 40, y + 200)], INK, 5)

def keyboard(p, cx, y, w=300):
    p.poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2 - 20, y - 40), (cx - w / 2 + 20, y - 40)], fill=GREY)
    for r in range(2):
        for k in range(8):
            x = cx - w / 2 + 40 + k * (w - 80) / 7
            p.line([(x - 8, y - 28 + r * 16), (x + 8, y - 28 + r * 16)], INK, 3)

def jacket(p, cx, cy, s=1.0, col=SAND):
    pts = [(-70, -90), (-25, -105), (0, -80), (25, -105), (70, -90), (120, -20), (95, 0), (70, -30), (70, 100), (-70, 100), (-70, -30), (-95, 0), (-120, -20)]
    p.poly([(cx + x * s, cy + y * s) for x, y in pts], fill=col, c=INK, w=5)
    p.poly([(cx - 25 * s, cy - 105 * s), (cx, cy - 80 * s), (cx - 18 * s, cy - 40 * s), (cx - 45 * s, cy - 92 * s)], fill=SAND2, c=INK, w=3)
    p.poly([(cx + 25 * s, cy - 105 * s), (cx, cy - 80 * s), (cx + 18 * s, cy - 40 * s), (cx + 45 * s, cy - 92 * s)], fill=SAND2, c=INK, w=3)
    p.line([(cx, cy - 80 * s), (cx, cy + 100 * s)], INK, 3)
    for k in range(3): p.circle(cx + 10 * s, cy - 20 * s + k * 38 * s, 5 * s, INK, 0, fill=INK)
    p.line([(cx - 55 * s, cy + 30 * s), (cx - 25 * s, cy + 30 * s)], INK, 3)

def tshirt(p, cx, cy, s=1.0, col=PINK):
    pts = [(-40, -80), (-15, -70), (15, -70), (40, -80), (100, -45), (80, -5), (55, -20), (55, 90), (-55, 90), (-55, -20), (-80, -5), (-100, -45)]
    p.poly([(cx + x * s, cy + y * s) for x, y in pts], fill=col, c=INK, w=5)
    p.arc(cx, cy - 72 * s, 16 * s, 12 * s, 0, 180, INK, 4)

def hanger(p, cx, cy, s=1.0):
    p.arc(cx, cy - 26 * s, 13 * s, 13 * s, 180, 400, INK, 4)
    p.line([(cx, cy - 13 * s), (cx - 80 * s, cy + 32 * s), (cx + 80 * s, cy + 32 * s), (cx, cy - 13 * s)], INK, 4)

def person(p, cx, base, s=1.0, top=BLUE, hair=INK, pants=GREY2):
    p.rect(cx - 52 * s, base - 120 * s, cx - 6 * s, base, 16 * s, INK, 5, fill=pants)
    p.rect(cx + 6 * s, base - 120 * s, cx + 52 * s, base, 16 * s, INK, 5, fill=pants)
    p.poly([(cx - 85 * s, base - 110 * s), (cx - 80 * s, base - 260 * s), (cx - 40 * s, base - 300 * s), (cx + 40 * s, base - 300 * s),
            (cx + 80 * s, base - 260 * s), (cx + 85 * s, base - 110 * s)], fill=top)
    p.rect(cx - 16 * s, base - 330 * s, cx + 16 * s, base - 296 * s, 6, INK, 4, fill=(240, 214, 190))
    p.circle(cx, base - 380 * s, 54 * s, INK, 5, fill=(240, 214, 190))
    p.d.pieslice(tuple(v for v in (*p.T(cx - 58 * s, base - 440 * s), *p.T(cx + 58 * s, base - 350 * s))), 180, 360, fill=hair)

def coin(p, cx, cy, r, sym, col=YEL):
    p.circle(cx + 6, cy + 6, r, None, 0, fill=(214, 170, 70))
    p.circle(cx, cy, r, INK, 5, fill=col)
    p.circle(cx, cy, r - 12, (214, 170, 70), 3)
    p.text((cx, cy + 2), sym, p.F("InterDisplay-Bold.otf", 46 if sym != "kr" else 36), INK)

def bubble(p, x, y, w, col, dots=INK):
    p.rect(x - w / 2 + 8, y - 60 + 8, x + w / 2 + 8, y + 60 + 8, 40, None, 0, fill=SHAD)
    p.rect(x - w / 2, y - 60, x + w / 2, y + 60, 40, INK, 5, fill=col)
    p.poly([(x - 34, y + 55), (x - 44, y + 100), (x - 4, y + 55)], fill=col, c=None)
    p.line([(x - 34, y + 60), (x - 44, y + 100), (x - 4, y + 60)], INK, 5)
    for k in range(3): p.circle(x - 40 + k * 40, y, 8, None, 0, fill=dots)

def sparkle(p, x, y, r=18, col=INK):
    p.line([(x - r, y), (x + r, y)], col, 4); p.line([(x, y - r), (x, y + r)], col, 4)

# ------------------------------------------------------------------ plans 1 à 8
def r01(p):
    f = F("InterDisplay-Black.otf", 124)  # titre d'ouverture = sous-titre du début
    w1, w2 = p.d.textlength("135 ", font=f) / 2, p.d.textlength("135 millions", font=f) / 2
    p.text((CX - w2 / 2, 290), "135", f, RED, "lm"); p.text((CX - w2 / 2 + w1, 290), "millions", f, INK, "lm")
    p.text((CX, 425), "de dollars", f, INK)
    blob(p, CX, 860, 250)
    shadow(p, CX, 1030, 260)
    for dx, dy, a in [(-130, 990, -8), (110, 995, 6), (0, 1000, -2), (-60, 945, 9), (70, 940, -6), (10, 895, 3)]:
        bill(p, CX + dx, dy, 1.1, a)
    flame(p, CX - 10, 900, 300, 240); flame(p, CX + 130, 930, 170, 130); flame(p, CX - 150, 940, 150, 120)
    for k, (x, y) in enumerate([(CX - 60, 600), (CX + 40, 560), (CX + 120, 620)]):  # fumée
        p.arc(x, y, 26, 26, 200, 340, GREY2, 5); p.arc(x + 20, y - 40, 20, 20, 20, 160, GREY2, 5)
    bill(p, CX + 250, 660, 0.55, 28); bill(p, CX - 260, 700, 0.5, -24)
    p.line([(CX + 300, 620), (CX + 320, 590)], RED, 4); p.line([(CX - 300, 650), (CX - 320, 625)], RED, 4)

def r02(p):
    blob(p, CX, CY, 300)
    x0, x1, y0, y1 = CX - 170, CX + 170, 430, 1030
    for y in (y0 - 10, y1 - 10):
        p.rect(x0 - 60, y, x1 + 60, y + 44, 12, INK, 5, fill=SAND2)
    for x in (x0 - 40, x1 + 40):
        p.line([(x, y0 + 30), (x, y1 - 10)], INK, 8)
    glass = [(x0, y0 + 34), (x1, y0 + 34), (CX + 20, 730), (x1, y1 - 10), (x0, y1 - 10), (CX - 20, 730)]
    p.poly(glass, fill=(244, 241, 236), c=INK, w=5)
    p.poly([(x0 + 40, 520), (x1 - 40, 520), (CX + 16, 712), (CX - 16, 712)], fill=LGRN, c=None)
    for k in range(6):
        bx, by = CX - 90 + (k % 3) * 70, 560 + (k // 3) * 50
        p.rect(bx - 24, by - 12, bx + 24, by + 12, 3, MGRN, 3)
    for k in range(4):
        p.rect(CX - 10, 760 + k * 50, CX + 10, 772 + k * 50, 2, None, 0, fill=RED)
    p.poly([(CX - 150, 1015), (CX + 150, 1015), (CX + 40, 950), (CX - 40, 950)], fill=RED, c=INK, w=4)
    p.line([(x0 + 26, 470), (x0 + 60, 470)], (255, 255, 255), 6)
    for k, (x, y, a) in enumerate([(CX + 300, 520, 12), (CX - 310, 860, -10)]):  # pages de calendrier qui s'envolent
        pg = rot([(x - 50, y - 60), (x + 50, y - 60), (x + 50, y + 60), (x - 50, y + 60)], x, y, a)
        p.poly(pg, fill=(250, 248, 244), c=INK, w=4)
        p.line(rot([(x - 50, y - 30), (x + 50, y - 30)], x, y, a), RED, 8)

def r03(p):
    blob(p, CX, CY - 20, 330)
    desk(p, 940)
    sx0, sy0, sx1, sy1 = crt(p, CX, 690, 560)
    keyboard(p, CX - 10, 938, 320)
    p.rect(CX + 230, 905, CX + 280, 938, 20, INK, 4, fill=GREY)
    p.rect(sx0 + 8, sy0 + 8, sx1 - 8, sy0 + 44, 10, None, 0, fill=BLUE2)  # barre du site
    for k in range(3): p.circle(sx0 + 30 + k * 22, sy0 + 26, 6, None, 0, fill=(240, 240, 240))
    hx, hy = (sx0 + sx1) / 2, sy0 + 120
    hanger(p, hx, hy, 1.1)
    for k in range(3):
        p.rect(sx0 + 30 + k * 130, sy0 + 190, sx0 + 140 + k * 130, sy0 + 240, 8, (240, 244, 248), 3)
    cx2, cy2 = hx, sy1 - 40
    for i in range(12):
        a = math.radians(i * 30)
        col = RED if i < 3 else (236, 240, 245)
        p.line([(cx2 + 22 * math.cos(a), cy2 + 22 * math.sin(a)), (cx2 + 36 * math.cos(a), cy2 + 36 * math.sin(a))], col, 6)
    for k in range(3): p.arc(CX + 330, 520, 20 + k * 16, 20 + k * 16, 200, 330, GREY2, 4)

def r04(p):
    p.circle(800, 520, 70, INK, 5, fill=(246, 170, 150))
    for x, y, w in [(250, 470, 120), (380, 430, 90)]:
        p.rect(x, y, x + w, y + 36, 18, None, 0, fill=(250, 248, 244))
    back = [(90, 960), (90, 760), (180, 760), (180, 700), (260, 700), (260, 790), (340, 790), (340, 640), (420, 640), (420, 960)]
    p.poly(back + [(1000, 960), (1000, 720), (900, 720), (900, 960)], fill=GREY, c=None)
    blds = [(110, 800, 210, 960, SAND), (220, 740, 300, 960, BLUE), (600, 790, 690, 960, PINK), (700, 720, 800, 960, SAND), (810, 820, 940, 960, BLUE)]
    for x0, y0, x1, y1, col in blds:
        p.rect(x0, y0, x1, y1, 0, INK, 5, fill=col)
        for yy in range(int(y0) + 24, int(y1) - 30, 44):
            for xx in range(int(x0) + 16, int(x1) - 24, 30):
                p.rect(xx, yy, xx + 14, yy + 20, 2, None, 0, fill=(250, 248, 244))
    p.rect(440, 600, 540, 960, 0, INK, 5, fill=SAND2)
    p.poly([(430, 600), (550, 600), (490, 470)], fill=SAND, c=INK, w=5)
    p.line([(490, 470), (490, 430)], INK, 5)
    p.circle(490, 650, 34, INK, 5, fill=(250, 248, 244)); p.line([(490, 650), (490, 628)], INK, 4); p.line([(490, 650), (506, 658)], INK, 4)
    for yy in range(710, 940, 60): p.rect(470, yy, 510, yy + 34, 4, INK, 3, fill=(250, 248, 244))
    p.rect(310, 880, 560, 970, 18, INK, 5, fill=RED)  # bus à impériale générique
    p.line([(310, 924), (560, 924)], INK, 4)
    for k in range(5): p.rect(325 + k * 46, 892, 360 + k * 46, 916, 4, None, 0, fill=(250, 240, 230))
    p.circle(360, 975, 18, INK, 5, fill=GREY2); p.circle(510, 975, 18, INK, 5, fill=GREY2)
    p.line([(70, 990), (1010, 990)], INK, 6)

def r05(p):
    blob(p, CX, CY - 60, 300)
    p.rect(CX - 330, 370, CX + 330, 940, 10, INK, 5, fill=SAND2)  # bibliothèque
    for y in (500, 640, 780):
        p.rect(CX - 330, y, CX + 330, y + 16, 0, INK, 4, fill=SAND)
    cols = [RED, BLUE, PINK, LGRN, SAND, BLUE2, YEL]
    for r, y in enumerate((500, 640, 780)):
        x = CX - 310
        for k in range(12):
            w = 30 + (k * 7 + r * 5) % 22; h = 100 + (k * 13 + r * 7) % 30
            p.rect(x, y - h, x + w, y, 3, INK, 3, fill=cols[(k + r) % len(cols)])
            x += w + 6
            if x > CX + 300: break
    shadow(p, CX, 1145, 300)
    person(p, CX - 120, 1140, 0.95, top=BLUE, hair=INK)
    person(p, CX + 120, 1140, 0.95, top=PINK, hair=(200, 160, 90))

def r06(p):
    for k in range(14):
        a = k * 2.4; r = 360 + (k % 3) * 40
        sparkle(p, CX + r * math.cos(a), CY + r * 0.9 * math.sin(a), 12, GREY2)
    p.circle(CX + 10, CY + 10, 210, None, 0, fill=BLUE2)
    p.circle(CX, CY, 210, INK, 6, fill=BLUE)
    for x, y, rx, ry in [(-80, -70, 80, 55), (60, 20, 70, 95), (-60, 100, 50, 40), (110, -110, 45, 30)]:
        a, b = p.T(CX + x - rx, CY + y - ry); c, d = p.T(CX + x + rx, CY + y + ry)
        p.d.ellipse((a, b, c, d), fill=LGRN, outline=INK, width=8)
    p.arc(CX, CY, 210, 75, 0, 360, (150, 175, 200), 3)
    p.arc(CX, CY, 360, 120, 195, 345, RED, 6)
    tshirt(p, CX - 350, CY - 10, 0.6, PINK); jacket(p, CX + 350, CY + 20, 0.55, SAND)
    p.arc(CX, CY, 360, 120, 15, 165, RED, 6)

def r07(p):
    bubble(p, CX - 170, CY - 250, 240, BLUE)
    bubble(p, CX + 130, CY - 300, 210, PINK, RED)
    bubble(p, CX - 20, CY - 110, 270, LGRN)
    shadow(p, CX, CY + 300, 330, 22)
    for i, (sym, dx) in enumerate(zip(["£", "$", "€", "¥", "kr"], [-260, -130, 0, 130, 260])):
        coin(p, CX + dx, CY + 200 + (34 if i % 2 else 0), 60, sym, YEL if sym != "€" else (246, 175, 160))

def r08(p):
    blob(p, CX, CY - 20, 330)
    desk(p, 940)
    sx0, sy0, sx1, sy1 = crt(p, CX, 690, 560)
    keyboard(p, CX - 10, 938, 320)
    cy2 = (sy0 + sy1) / 2
    p.arc(CX, cy2 + 60, 170, 46, 180, 360, (130, 155, 180), 5)
    jacket(p, CX, cy2 - 10, 0.95, SAND)
    p.arc(CX, cy2 + 60, 170, 46, 15, 165, RED, 6)
    a = math.radians(165); x, y = CX + 170 * math.cos(a), cy2 + 60 + 46 * math.sin(a)
    p.poly([(x - 18, y - 2), (x + 10, y - 18), (x + 8, y + 14)], fill=RED, c=RED, w=2)
    sparkle(p, sx1 - 40, sy0 + 40, 14, (240, 244, 248)); sparkle(p, sx0 + 50, sy1 - 40, 10, (240, 244, 248))

WHITE = (250, 248, 244)

def cursor(p, x, y, s=1.0):
    pts = [(0, 0), (0, 70), (18, 54), (32, 84), (44, 78), (30, 50), (54, 50)]
    p.poly([(x + a * s, y + b * s) for a, b in pts], fill=WHITE, c=INK, w=4)

def phone(p, cx, cy, h=600, screen=WHITE):
    w = h * 0.5
    p.rect(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 + 12, cy + h / 2 + 12, 44, None, 0, fill=SHAD)
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 44, INK, 5, fill=(60, 64, 78))
    p.rect(cx - w / 2 + 16, cy - h / 2 + 16, cx + w / 2 - 16, cy + h / 2 - 16, 32, None, 0, fill=screen)
    p.rect(cx - 40, cy - h / 2 + 26, cx + 40, cy - h / 2 + 44, 9, None, 0, fill=(60, 64, 78))
    return (cx - w / 2 + 16, cy - h / 2 + 60, cx + w / 2 - 16, cy + h / 2 - 30)

def r09(p):
    blob(p, CX, CY - 20, 330); desk(p, 940)
    sx0, sy0, sx1, sy1 = crt(p, CX, 690, 560); keyboard(p, CX - 10, 938, 320)
    p.rect(sx0 + 8, sy0 + 8, sx1 - 8, sy0 + 44, 10, None, 0, fill=BLUE2)
    p.rect(sx0 + 30, sy0 + 70, sx0 + 250, sy0 + 160, 30, INK, 4, fill=PINK)
    p.poly([(sx0 + 70, sy0 + 156), (sx0 + 60, sy0 + 190), (sx0 + 100, sy0 + 156)], fill=PINK, c=None)
    p.line([(sx0 + 70, sy0 + 160), (sx0 + 60, sy0 + 190), (sx0 + 100, sy0 + 160)], INK, 4)
    for k in range(3): p.circle(sx0 + 95 + k * 40, sy0 + 115, 8, None, 0, fill=RED)
    tshirt(p, sx1 - 120, sy1 - 95, 0.62, YEL)
    cursor(p, sx1 - 80, sy1 - 50, 1.0)
    for k in range(3):
        a = math.radians(200 + k * 35)
        p.line([(sx1 - 82 + 26 * math.cos(a), sy1 - 52 + 26 * math.sin(a)), (sx1 - 82 + 46 * math.cos(a), sy1 - 52 + 46 * math.sin(a))], INK, 4)

def r10(p):
    blob(p, CX, CY - 40, 300)
    p.line([(CX - 280, 400), (CX + 280, 400)], INK, 10)
    for x in (CX - 280, CX + 280): p.rect(x - 14, 380, x + 14, 420, 6, INK, 4, fill=GREY2)
    hanger(p, CX, 450, 1.0); tshirt(p, CX, 600, 1.55, PINK)
    p.line([(CX + 80, 520), (CX + 175, 600)], INK, 3)
    p.poly([(CX + 150, 590), (CX + 250, 590), (CX + 275, 632), (CX + 250, 674), (CX + 150, 674)], fill=YEL, c=INK, w=5)
    p.circle(CX + 172, 632, 9, INK, 4, fill=WHITE)
    shadow(p, CX, 1075, 230)
    p.poly([(CX - 200, 1070), (CX + 200, 1070), (CX + 170, 930), (CX - 170, 930)], fill=SAND, c=INK, w=5)
    p.rect(CX - 120, 860, CX + 120, 925, 10, INK, 5, fill=(60, 70, 64))
    p.text((CX + 96, 893), "0", p.F("InterDisplay-Bold.otf", 46), (255, 120, 120), "rm")
    for r in range(2):
        for k in range(5): p.rect(CX - 140 + k * 58, 960 + r * 46, CX - 100 + k * 58, 990 + r * 46, 6, INK, 3, fill=WHITE)

def r11(p):
    blob(p, CX - 60, CY, 280)
    mx, my = CX - 170, CY
    p.poly([(mx - 90, my - 50), (mx, my - 60), (mx + 200, my - 170), (mx + 200, my + 170), (mx, my + 60), (mx - 90, my + 50)], fill=RED)
    p.arc(mx + 200, my, 28, 170, 0, 360, INK, 5)
    p.rect(mx - 140, my - 52, mx - 90, my + 52, 12, INK, 5, fill=GREY)
    p.poly([(mx - 40, my + 55), (mx - 20, my + 165), (mx + 30, my + 165), (mx + 20, my + 60)], fill=GREY2)
    for dx, dy, a in [(330, -200, -18), (370, 0, 6), (310, 190, 20), (480, -110, -8), (460, 130, 14)]:
        bill(p, mx + dx, my + dy, 0.72, a)
    for k in range(3): p.arc(mx + 230, my, 30 + k * 26, 70 + k * 44, -40, 40, INK, 4)

def r12(p):
    p.circle(CX, CY - 20, 330, None, 0, fill=(214, 226, 236))
    for x, y, w in [(250, 560, 160), (700, 900, 200), (420, 960, 120)]:
        p.rect(x, y, x + w, y + 44, 22, None, 0, fill=WHITE)
    pts = [(200, 760), (300, 730), (740, 700), (900, 690), (960, 705), (900, 720), (740, 740), (340, 790), (220, 800)]
    p.poly(pts, fill=WHITE)
    p.poly([(420, 735), (640, 710), (760, 860), (720, 870)], fill=GREY)
    p.poly([(280, 735), (340, 600), (380, 600), (370, 730)], fill=GREY)
    p.line([(420, 728), (820, 704)], BLUE2, 6)
    for k in range(3): p.line([(180, 750 + k * 18), (100, 750 + k * 18)], RED, 4)

def r13(p):
    blob(p, CX, CY, 320)
    shadow(p, CX, 995, 330)
    p.rect(CX - 300, 640, CX - 250, 990, 12, INK, 5, fill=SAND2)
    p.rect(CX - 300, 640, CX - 140, 840, 30, INK, 5, fill=SAND)
    p.rect(CX - 250, 820, CX + 300, 900, 14, INK, 5, fill=WHITE)
    p.poly([(CX - 120, 830), (CX + 300, 830), (CX + 300, 935), (CX - 80, 935)], fill=BLUE)
    p.rect(CX - 230, 770, CX - 110, 830, 26, INK, 5, fill=WHITE)
    p.rect(CX + 260, 760, CX + 300, 990, 10, INK, 5, fill=SAND2)
    for k in range(5): star(p, CX - 220 + k * 110, 520, 44, YEL)
    p.line([(CX, 380), (CX, 430)], INK, 4)
    for k in range(3): p.arc(CX - 60 + k * 60, 440, 28, 18, 0, 180, YEL, 6)

def star(p, cx, cy, r, fill):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + i * 36)),
            cy + (r if i % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
    p.poly(pts, fill=fill, c=INK, w=4)

def r14(p):
    blob(p, CX, CY - 80, 300)
    sx0, sy0, sx1, sy1 = crt(p, CX, CY - 80, 460, screen=LGRN)
    p.rect(sx0 + 60, (sy0 + sy1) / 2 - 30, sx1 - 60, (sy0 + sy1) / 2 + 30, 30, INK, 4, fill=WHITE)
    p.line([(CX - 20, (sy0 + sy1) / 2), (CX - 4, (sy0 + sy1) / 2 + 14), (CX + 24, (sy0 + sy1) / 2 - 14)], GRN, 6)
    ry = CY + 250
    p.line([(CX - 340, ry), (CX - 26, ry - 6)], RED, 14); p.line([(CX - 26, ry - 6), (CX - 50, ry + 44)], RED, 10)
    p.line([(CX + 26, ry + 6), (CX + 340, ry)], RED, 14); p.line([(CX + 26, ry + 6), (CX + 56, ry + 48)], RED, 10)
    sx_, sy_ = CX, ry + 10
    p.line([(sx_ - 70, sy_ - 70), (sx_ + 20, sy_ + 20)], GREY2, 10); p.line([(sx_ + 70, sy_ - 70), (sx_ - 20, sy_ + 20)], GREY2, 10)
    p.circle(sx_ - 40, sy_ + 52, 26, INK, 5, fill=YEL); p.circle(sx_ + 40, sy_ + 52, 26, INK, 5, fill=YEL)
    cx2, cy2 = sx1 + 60, sy0 - 10
    p.rect(cx2 - 65, cy2 - 55, cx2 + 65, cy2 + 65, 14, INK, 4, fill=WHITE)
    p.rect(cx2 - 65, cy2 - 55, cx2 + 65, cy2 - 20, 14, None, 0, fill=RED)
    p.line([(cx2 - 40, cy2 + 45), (cx2 + 40, cy2 - 5)], INK, 4)

def r15(p):
    blob(p, CX, CY + 20, 320)
    p.poly([(CX + 12, CY - 218), (CX + 272, CY + 222), (CX - 248, CY + 222)], fill=SHAD, c=None)
    p.poly([(CX, CY - 230), (CX + 260, CY + 210), (CX - 260, CY + 210)], fill=YEL, c=INK, w=8)
    p.line([(CX, CY - 80), (CX, CY + 70)], INK, 24); p.circle(CX, CY + 135, 17, None, 0, fill=INK)

def r16(p):
    blob(p, CX, CY + 20, 330)
    p.line([(120, 900), (960, 900)], INK, 5)
    p.poly([(170, 900), (410, 900), (380, 790), (200, 790)], fill=RED)
    p.circle(290, 848, 34, INK, 5, fill=WHITE); p.circle(290, 848, 8, None, 0, fill=INK)
    p.arc(290, 780, 120, 46, 180, 360, INK, 18)
    p.rect(150, 760, 210, 796, 14, None, 0, fill=INK); p.rect(370, 760, 430, 796, 14, None, 0, fill=INK)
    p.rect(470, 840, 700, 900, 16, INK, 5, fill=GREY)
    for k in range(4): p.circle(510 + k * 34, 870, 7, None, 0, fill=GRN if k < 2 else GREY2)
    for k in range(3): p.arc(585, 820, 24 + k * 22, 24 + k * 22, 220, 320, RED, 4)
    sx = crt(p, 800, 620, 300)
    p.line([(410, 880), (470, 875)], INK, 4)
    p.line([(700, 870), (800, 870), (800, 785)], INK, 4)

def r17(p):
    blob(p, CX, CY + 40, 320)
    cx, cy = CX - 60, CY + 60
    p.poly([(cx - 150, cy + 150), (cx + 250, cy + 150), (cx + 290, cy + 110), (cx + 240, cy + 50), (cx + 160, cy + 60), (cx - 150, cy + 80)], fill=LGRN)
    p.circle(cx, cy, 155, INK, 6, fill=SAND)
    for k in range(3): p.arc(cx, cy, 120 - k * 36, 120 - k * 36, 180 + k * 40, 540 - k * 10, SAND2, 8)
    p.line([(cx + 220, cy + 70), (cx + 230, cy - 40)], INK, 5); p.line([(cx + 250, cy + 70), (cx + 290, cy - 30)], INK, 5)
    p.circle(cx + 230, cy - 46, 10, None, 0, fill=INK); p.circle(cx + 293, cy - 36, 10, None, 0, fill=INK)
    p.line([(cx - 400, cy + 152), (cx + 420, cy + 152)], INK, 4)
    p.dashed([(cx - 360, cy + 130), (cx - 170, cy + 130)], RED, 5)

def r18(p):
    blob(p, CX, CY, 320)
    desk(p, 1000, 240, 840)
    sx0, sy0, sx1, sy1 = crt(p, CX, 870, 300)
    p.poly([(CX - 170, 700), (CX + 170, 700), (CX + 130, 480), (CX - 130, 480)], fill=(70, 74, 86))
    p.arc(CX, 470, 80, 70, 180, 360, INK, 10)
    p.text((CX, 600), "3D", p.F("InterDisplay-Black.otf", 92), YEL)
    for k in (-1, 1): p.line([(CX + k * 190, 740), (CX + k * 215, 780)], INK, 5)

def r19(p):
    blob(p, CX, CY - 20, 330); desk(p, 940)
    sx0, sy0, sx1, sy1 = crt(p, CX, 690, 560); keyboard(p, CX - 10, 938, 320)
    my = (sy0 + sy1) / 2
    p.rect(sx0 + 40, my - 24, sx1 - 40, my + 24, 24, INK, 4, fill=WHITE)
    p.rect(sx0 + 47, my - 17, sx0 + 47 + (sx1 - sx0 - 94) * 0.14, my + 17, 17, None, 0, fill=RED)
    hx, hy = CX, sy0 - 120
    p.rect(hx - 55, hy - 75, hx + 55, hy - 60, 6, INK, 4, fill=SAND2); p.rect(hx - 55, hy + 60, hx + 55, hy + 75, 6, INK, 4, fill=SAND2)
    p.poly([(hx - 40, hy - 60), (hx + 40, hy - 60), (hx + 4, hy), (hx + 40, hy + 60), (hx - 40, hy + 60), (hx - 4, hy)], fill=WHITE, c=INK, w=4)
    p.poly([(hx - 30, hy - 52), (hx + 30, hy - 52), (hx, hy - 12)], fill=SAND, c=None)
    p.poly([(hx - 12, hy + 50), (hx + 12, hy + 50), (hx, hy + 38)], fill=SAND, c=None)

def r20(p):
    blob(p, CX, CY, 320)
    shadow(p, CX, CY + 225, 200)
    p.rect(CX - 230, CY - 230, CX + 230, CY + 130, 40, INK, 6, fill=WHITE)
    p.rect(CX - 195, CY - 195, CX + 195, CY + 60, 18, INK, 4, fill=(70, 76, 92))
    p.poly([(CX - 50, CY + 130), (CX - 80, CY + 220), (CX + 80, CY + 220), (CX + 50, CY + 130)], fill=GREY)
    p.line([(CX - 70, CY - 140), (CX + 70, CY)], RED, 16); p.line([(CX + 70, CY - 140), (CX - 70, CY)], RED, 16)

def r21(p):
    blob(p, CX - 40, CY, 300)
    cx, cy = CX - 60, CY + 20
    for k, (dx, col) in enumerate([(-60, BLUE), (10, PINK), (80, YEL)]):
        p.rect(cx + dx - 40, cy - 140, cx + dx + 30, cy - 70, 6, INK, 4, fill=col)
    p.poly([(cx - 125, cy - 70), (cx + 170, cy - 70), (cx + 140, cy + 20), (cx - 100, cy + 20)], fill=GREY)
    p.line([(cx - 190, cy - 120), (cx - 140, cy - 120), (cx - 90, cy + 60), (cx + 130, cy + 60)], INK, 6)
    p.circle(cx - 70, cy + 105, 22, INK, 6, fill=WHITE); p.circle(cx + 110, cy + 105, 22, INK, 6, fill=WHITE)
    shadow(p, cx + 20, cy + 135, 170, 14)
    p.dashed([(cx + 170, cy + 130), (cx + 290, cy + 120), (cx + 390, cy + 80)], RED, 5)
    p.line([(cx + 360, cy + 65), (cx + 395, cy + 78), (cx + 378, cy + 112)], RED, 5)

def r22(p):
    blob(p, CX, CY, 320)
    p.poly([(CX - 170, 520), (CX + 170, 520), (CX + 130, 880), (CX - 130, 880)], fill=GREY)
    p.line([(CX - 150, 600), (CX + 160, 600)], GREY2, 6); p.line([(CX - 140, 760), (CX + 145, 760)], GREY2, 6)
    p.arc(CX, 520, 170, 150, 180, 360, INK, 6)
    bill(p, CX - 40, 500, 0.7, -14); bill(p, CX + 70, 510, 0.7, 10)
    p.arc(CX, 520, 170, 34, 0, 180, INK, 5)
    for k, (dx, a) in enumerate([(-80, -10), (40, 16), (-10, 4)]):
        p.circle(CX + dx, 860, 10, None, 0, fill=RED)
        bill(p, CX + dx + k * 10, 960 + k * 60, 0.6, a)

def r23(p):
    p.rect(110, 500, 970, 1130, 30, INK, 5, fill=WHITE)
    for k in range(5): p.line([(150, 580 + k * 120), (930, 580 + k * 120)], (232, 228, 220), 3)
    pts = [(150, 980), (280, 930), (400, 860), (520, 760), (610, 700), (660, 690), (710, 760), (770, 930), (830, 1060)]
    p.poly(pts[:6] + [(660, 1080), (150, 1080)], fill=(218, 236, 222), c=None)
    p.line(pts[:6], INK, 7); p.line(pts[5:], RED, 7)
    p.circle(830, 1060, 16, None, 0, fill=RED)

def r24(p):
    blob(p, CX, CY, 320)
    p.rect(CX - 300, 470, CX + 300, 1020, 10, INK, 6, fill=GREY)
    for k in range(9): p.line([(CX - 290, 520 + k * 55), (CX + 290, 520 + k * 55)], GREY2, 5)
    for k in range(6):
        p.poly([(CX - 340 + k * 113, 410), (CX - 340 + (k + 1) * 113, 410), (CX - 340 + (k + 1) * 113, 470), (CX - 340 + k * 113, 470)],
               fill=RED if k % 2 == 0 else WHITE, c=None)
    p.rect(CX - 340, 410, CX + 340, 470, 4, INK, 5)
    p.rect(CX - 80, 740, CX + 80, 870, 16, INK, 6, fill=YEL)
    p.arc(CX, 740, 55, 70, 180, 360, INK, 10)
    p.circle(CX, 795, 12, None, 0, fill=INK); p.line([(CX, 800), (CX, 835)], INK, 6)

def r25(p):
    p.rect(150, 400, 930, 1110, 30, INK, 5, fill=WHITE)
    p.line([(220, 1040), (860, 1040)], INK, 5)
    p.rect(300, 470, 480, 1040, 14, INK, 5, fill=BLUE)
    p.rect(620, 1022, 800, 1040, 6, INK, 4, fill=RED)
    p.dashed([(480, 470), (700, 470), (710, 1000)], GREY2, 4)

def r26(p):
    blob(p, CX, CY, 320)
    for col, w in ((INK, 46), (YEL, 30)):
        p.arc(CX, CY, 190, 190, 180, 360, col, w)
        p.line([(CX - 190, CY), (CX - 190, CY + 230)], col, w)
        p.line([(CX + 190, CY), (CX + 190, CY + 120)], col, w)
    p.poly([(CX + 110, CY + 120), (CX + 270, CY + 120), (CX + 190, CY + 250)], fill=RED, c=INK, w=6)

def r27(p):
    blob(p, CX, CY, 320)
    sx0, sy0, sx1, sy1 = phone(p, CX, CY, 620)
    p.rect(sx0 + 20, sy0 + 10, sx1 - 20, sy0 + 230, 20, None, 0, fill=(244, 236, 226))
    tshirt(p, CX, sy0 + 125, 0.85, PINK)
    p.line([(sx0 + 24, sy0 + 270), (sx0 + 170, sy0 + 270)], INK, 6); p.line([(sx0 + 24, sy0 + 305), (sx0 + 110, sy0 + 305)], GREY2, 6)
    p.rect(sx0 + 24, sy1 - 90, sx1 - 24, sy1 - 30, 30, INK, 4, fill=GRN)
    p.line([(CX - 18, sy1 - 60), (CX - 4, sy1 - 46), (CX + 22, sy1 - 74)], WHITE, 6)
    cursor(p, sx1 - 50, sy1 - 70, 0.9)

def r28(p):
    blob(p, CX, CY, 320)
    sx0, sy0, sx1, sy1 = phone(p, CX, CY, 620)
    p.arc(CX, sy0 + 250, 120, 34, 180, 360, GREY2, 5)
    jacket(p, CX, sy0 + 190, 0.85, SAND)
    p.arc(CX, sy0 + 250, 120, 34, 15, 165, GRN, 6)
    p.circle(sx1 + 40, sy0 - 10, 48, INK, 5, fill=LGRN)
    p.line([(sx1 + 18, sy0 - 10), (sx1 + 34, sy0 + 8), (sx1 + 64, sy0 - 28)], INK, 7)

def r29(p):
    blob(p, CX, CY, 330)
    crt(p, CX - 210, CY, 300, screen=GREY)
    sx0, sy0, sx1, sy1 = phone(p, CX + 250, CY, 420)
    jacket(p, CX + 250, CY - 20, 0.55, SAND)
    p.arc(CX + 250, CY + 30, 80, 22, 15, 165, GRN, 5)
    p.dashed([(CX - 30, CY), (CX + 120, CY)], RED, 6)
    p.line([(CX + 100, CY - 22), (CX + 125, CY), (CX + 100, CY + 22)], RED, 6)

def r30(p):
    blob(p, CX - 40, CY, 320)
    p.rect(CX - 95, CY - 270, CX - 25, CY - 225, 10, INK, 5, fill=GREY2)
    p.circle(CX - 50, CY + 10, 215, None, 0, fill=SHAD)
    p.circle(CX - 60, CY, 215, INK, 7, fill=GREY)
    p.circle(CX - 60, CY, 180, INK, 4, fill=WHITE)
    for k in range(12):
        a = math.radians(k * 30)
        p.line([(CX - 60 + 150 * math.cos(a), CY + 150 * math.sin(a)), (CX - 60 + 168 * math.cos(a), CY + 168 * math.sin(a))], INK, 4)
    p.pie(CX - 60, CY, 140, -90, -20, PINK)
    p.line([(CX - 60, CY), (CX - 60 + 140 * math.cos(math.radians(-20)), CY + 140 * math.sin(math.radians(-20)))], RED, 8)
    p.circle(CX - 60, CY, 12, None, 0, fill=INK)
    bubble(p, CX + 230, CY + 220, 210, BLUE)

def r31(p):
    p.circle(CX, 690, 230, None, 0, fill=BLOB)
    p.text((CX, 690), "REVERS", F("InterDisplay-Black.otf", 110))
    p.line([(CX - 60, 770), (CX + 60, 770)], RED, 6)
    pts = [(520 + 380 * (i / 40), 1215 - 117 * math.sin((i / 40) * math.pi / 2) ** 0.7) for i in range(41)]
    for i in range(0, 40, 3): p.line(pts[i:i + 2], RED, 8)
    p.line([(860, 1072), (897, 1098), (860, 1124)], RED, 8)

FUNCS = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12, r13, r14, r15, r16, r17, r18, r19, r20, r21, r22,
         r23, r24, r25, r26, r27, r28, r29, r30, r31]
SCALE = {"r01": 1.0, "r04": 1.0, "r05": 1.0, "r06": 1.05, "r07": 1.15, "r12": 1.0, "r16": 1.0, "r23": 1.0, "r25": 1.0,
         "r31": 1.0, "r29": 1.1, "r10": 1.05, "r11": 1.05, "r13": 1.1, "r24": 1.05, "r22": 1.1, "r18": 1.05}

PLANS = [(t0, t1, f) for (t0, t1, _), f in zip(M.PLANS, FUNCS)]

def draw_plan(fn):
    p = Pen(); p.k = SCALE.get(fn.__name__, 1.1); fn(p); p.k = 1.0
    return p

if __name__ == "__main__":
    HERE = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(HERE, "work_riche"); os.makedirs(out, exist_ok=True)
    SUBS = M.R.chunk_from_phrases(M.R.load_words(os.path.join(HERE, "words.json"), M.ep.FIXES), M.ep.SUB_PHRASES)
    base = {}
    for n, (t0, t1, fn) in enumerate(PLANS, 1):
        base[n] = draw_plan(fn).im.copy()
    frames = []
    for k, (s0, e0, ph) in enumerate(SUBS, 1):  # une image par sous-titre, sur le plan où il apparaît
        if k == 1 and getattr(M.ep, "SUB_TITLE_FIRST", False):
            continue
        mid = (s0 + e0) / 2
        n = next(i for i, (t0, t1, _) in enumerate(PLANS, 1) if t0 <= mid < t1)
        p = Pen(); p.im = base[n].copy(); p.d = ImageDraw.Draw(p.im); M.subtitle(p, ph)
        im = p.im.resize((M.W, M.H), Image.LANCZOS)
        im.save(os.path.join(out, f"st_{k:02d}_plan{n:02d}.jpg"), quality=90)
        frames.append((k, n, s0, e0, ph, im))
    tw, th, cols, rows = 300, 533, 4, 3
    for b in range(0, len(frames), cols * rows):
        grp = frames[b:b + cols * rows]
        sh = Image.new("RGB", (cols * tw + (cols + 1) * 18, rows * (th + 64) + 18), (250, 249, 246)); d = ImageDraw.Draw(sh)
        for i, (k, n, s0, e0, ph, im) in enumerate(grp):
            x, y = 18 + (i % cols) * (tw + 18), 18 + (i // cols) * (th + 64)
            d.text((x, y + 6), f"Sous-titre {k} · plan {n}", font=ImageFont.truetype(M.FI + "Inter-Bold.otf", 20), fill=INK)
            d.text((x, y + 30), f"{s0:.1f}–{e0:.1f} s", font=ImageFont.truetype(M.FI + "Inter-Regular.otf", 18), fill=(120, 116, 108))
            sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 56))
            d.rectangle((x, y + 56, x + tw - 1, y + 56 + th - 1), outline=(205, 198, 186))
        sh.save(os.path.join(out, f"planche_st_{b // (cols * rows) + 1}.jpg"), quality=90)
    print("ok", len(frames))
