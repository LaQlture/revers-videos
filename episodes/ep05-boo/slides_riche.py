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
    p.text((CX, 380), "250 000 $", F("InterDisplay-Black.otf", 150))
    p.text((CX, 490), "par jour", ImageFont.truetype(LORA, 58 * 2), RED)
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

PLANS = [(t0, t1, f) for (t0, t1, _), f in zip(M.PLANS[:8], [r01, r02, r03, r04, r05, r06, r07, r08])]

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work_riche"); os.makedirs(out, exist_ok=True)
    ims = []
    for n, (t0, t1, fn) in enumerate(PLANS, 1):
        p = Pen(); p.k = {"r01": 1.0, "r04": 1.0, "r05": 1.0, "r06": 1.05, "r07": 1.15}.get(fn.__name__, 1.1)
        fn(p); p.k = 1.0; M.subtitle(p, M.sub_at(t0, t1))
        im = p.im.resize((M.W, M.H), Image.LANCZOS); im.save(os.path.join(out, f"plan_{n:02d}.jpg"), quality=92)
        ims.append((n, t0, t1, im))
    tw, th = 360, 640
    sh = Image.new("RGB", (4 * tw + 5 * 20, 2 * (th + 60) + 20), (250, 249, 246)); d = ImageDraw.Draw(sh)
    for i, (n, t0, t1, im) in enumerate(ims):
        x, y = 20 + (i % 4) * (tw + 20), 20 + (i // 4) * (th + 60)
        d.text((x, y + 8), f"Plan {n}  ·  {t0:.1f}–{t1:.1f} s", font=ImageFont.truetype(M.FI + "Inter-Bold.otf", 22), fill=INK)
        sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 44))
        d.rectangle((x, y + 44, x + tw - 1, y + 44 + th - 1), outline=(205, 198, 186))
    sh.save(os.path.join(out, "planche_riche_1.jpg"), quality=92)
    print("ok")
