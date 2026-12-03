# Netflix / Qwikster — DA illustrée « ligne claire » (briques reprises de l'épisode Boo.com)
import math, os, sys, importlib.util
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ep07"))
import slides_riche as K
import slides_mini as M
from slides_riche import (Pen, CX, CY, INK, RED, GRN, SAND, SAND2, BLUE, BLUE2, PINK, YEL, LGRN, MGRN, GREY, GREY2,
                          WHITE, SHAD, blob, shadow, crt, desk, keyboard, person, bubble, sparkle, phone, cursor, star, F)

spec = importlib.util.spec_from_file_location("ep08_episode", os.path.join(HERE, "episode.py"))
ep = importlib.util.module_from_spec(spec); spec.loader.exec_module(ep)
M.SUBCOL.update({k: (RED if v == "red" else GRN) for k, v in ep.SUB_KEYWORDS.items()})

ENV = (205, 48, 58)  # rouge enveloppe générique (pas de logo)

# ------------------------------------------------------------------ objets
def envelope(p, cx, cy, w=300, col=ENV):
    h = w * 0.6
    p.rect(cx - w / 2 + 10, cy - h / 2 + 10, cx + w / 2 + 10, cy + h / 2 + 10, 14, None, 0, fill=SHAD)
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 14, INK, 5, fill=col)
    p.line([(cx - w / 2 + 8, cy - h / 2 + 8), (cx, cy + 10), (cx + w / 2 - 8, cy - h / 2 + 8)], INK, 5)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def disc(p, cx, cy, r):
    p.circle(cx, cy, r, INK, 5, fill=(226, 232, 238))
    p.arc(cx, cy, r * 0.75, r * 0.75, 200, 260, WHITE, 6)
    p.circle(cx, cy, r * 0.32, INK, 4, fill=WHITE)
    p.circle(cx, cy, r * 0.1, INK, 3, fill=GREY2)

def play(p, cx, cy, r, col=RED):
    p.poly([(cx - r * 0.45, cy - r * 0.6), (cx + r * 0.65, cy), (cx - r * 0.45, cy + r * 0.6)], fill=col, c=INK, w=4)

def tv(p, cx, cy, w=520, screen=(52, 58, 76)):
    h = w * 0.6
    p.rect(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 + 12, cy + h / 2 + 12, 20, None, 0, fill=SHAD)
    p.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 20, INK, 6, fill=(60, 64, 78))
    p.rect(cx - w / 2 + 18, cy - h / 2 + 18, cx + w / 2 - 18, cy + h / 2 - 18, 12, None, 0, fill=screen)
    p.line([(cx - 60, cy + h / 2), (cx - 90, cy + h / 2 + 50)], INK, 6); p.line([(cx + 60, cy + h / 2), (cx + 90, cy + h / 2 + 50)], INK, 6)
    return (cx - w / 2 + 18, cy - h / 2 + 18, cx + w / 2 - 18, cy + h / 2 - 18)

def user(p, cx, cy, s=1.0, col=BLUE, ok=True):
    p.circle(cx, cy - 38 * s, 26 * s, INK, 4, fill=col)
    p.d.pieslice(tuple(v for v in (*p.T(cx - 48 * s, cy - 8 * s), *p.T(cx + 48 * s, cy + 80 * s))), 180, 360, fill=col)
    p.arc(cx, cy + 36 * s, 48 * s, 44 * s, 180, 360, INK, 4)
    p.line([(cx - 48 * s, cy + 36 * s), (cx + 48 * s, cy + 36 * s)], INK, 4)

def tag(p, cx, cy, s=1.0, col=YEL, ang=0):
    pts = [(-90, -50), (60, -50), (100, 0), (60, 50), (-90, 50)]
    pts = K.rot([(cx + x * s, cy + y * s) for x, y in pts], cx, cy, ang)
    p.poly(pts, fill=col, c=INK, w=5)
    hx, hy = K.rot([(cx + 55 * s, cy)], cx, cy, ang)[0]
    p.circle(hx, hy, 10 * s, INK, 4, fill=WHITE)

def arrow_up(p, cx, top, h, col=RED, w=46):
    p.rect(cx - w / 2, top + 60, cx + w / 2, top + h, 6, INK, 4, fill=col)
    p.poly([(cx - w * 1.4, top + 70), (cx, top - 20), (cx + w * 1.4, top + 70)], fill=col, c=INK, w=4)

def storefront(p, cx, base, w=520, h=420, closed=False):
    x0, x1, y0 = cx - w / 2, cx + w / 2, base - h
    p.rect(x0 + 12, y0 + 12, x1 + 12, base + 12, 10, None, 0, fill=SHAD)
    p.rect(x0, y0, x1, base, 10, INK, 6, fill=SAND)
    for k in range(6):
        p.poly([(x0 - 30 + k * (w + 60) / 6, y0), (x0 - 30 + (k + 1) * (w + 60) / 6, y0), (x0 - 30 + (k + 1) * (w + 60) / 6, y0 + 70),
                (x0 - 30 + k * (w + 60) / 6, y0 + 70)], fill=BLUE if k % 2 == 0 else WHITE, c=None)
    p.rect(x0 - 30, y0, x1 + 30, y0 + 70, 4, INK, 5)
    p.rect(x0 + 40, y0 + 120, cx - 20, base - 120, 8, INK, 5, fill=(220, 232, 240))
    p.rect(cx + 40, y0 + 120, x1 - 40, base, 8, INK, 5, fill=SAND2)
    p.circle(cx + 70, base - 140, 8, None, 0, fill=INK)
    if closed:
        for (a, b) in [((x0 + 30, y0 + 140), (cx - 10, base - 140)), ((x0 + 30, base - 140), (cx - 10, y0 + 140))]:
            p.line([a, b], RED, 16)

def gauge(p, cx, cy, r, val, col=RED):
    p.d.pieslice(tuple(v for v in (*p.T(cx - r, cy - r), *p.T(cx + r, cy + r))), 180, 360, fill=WHITE)
    p.d.pieslice(tuple(v for v in (*p.T(cx - r, cy - r), *p.T(cx + r, cy + r))), 300, 360, fill=(246, 190, 190))
    p.arc(cx, cy, r, r, 180, 360, INK, 8)
    p.line([(cx - r, cy), (cx + r, cy)], INK, 6)
    for k in range(9):
        a = math.radians(180 + k * 22.5)
        p.line([(cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)), (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))], INK, 4)
    a = math.radians(180 + 180 * val)
    p.line([(cx, cy), (cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a))], col, 10)
    p.circle(cx, cy, 18, INK, 4, fill=GREY2)

def calendar(p, cx, cy, s=1.0, head=RED):
    p.rect(cx - 140 * s + 10, cy - 120 * s + 10, cx + 140 * s + 10, cy + 140 * s + 10, 20, None, 0, fill=SHAD)
    p.rect(cx - 140 * s, cy - 120 * s, cx + 140 * s, cy + 140 * s, 20, INK, 5, fill=WHITE)
    p.rect(cx - 140 * s, cy - 120 * s, cx + 140 * s, cy - 50 * s, 20, INK, 5, fill=head)
    for k in (-1, 1): p.rect(cx + k * 70 * s - 10, cy - 150 * s, cx + k * 70 * s + 10, cy - 95 * s, 8, INK, 4, fill=GREY)
    return (cx - 140 * s, cy - 50 * s, cx + 140 * s, cy + 140 * s)

# ------------------------------------------------------------------ plans
def t01(p):  # 0.0 titre d'ouverture = sous-titre du début
    f = F("InterDisplay-Black.otf", 112)
    w1 = p.d.textlength("800 000 ", font=f) / 2; wt = p.d.textlength("800 000 abonnés", font=f) / 2
    p.text((CX - wt / 2, 290), "800 000", f, RED, "lm"); p.text((CX - wt / 2 + w1, 290), "abonnés", f, INK, "lm")
    p.text((CX, 420), "perdus en 3 mois", f, INK)
    blob(p, CX, 820, 260)
    for r in range(3):
        for c in range(5):
            x, y = CX - 240 + c * 120, 680 + r * 130
            gone = (r * 5 + c) % 3 != 1
            user(p, x, y, 0.85, GREY if gone else BLUE)
            if gone:
                p.line([(x + 30, y - 40), (x + 80, y - 70)], RED, 5); p.line([(x + 62, y - 74), (x + 80, y - 70), (x + 74, y - 52)], RED, 5)

def t02(p):  # une seule décision : dominos
    blob(p, CX, CY, 320)
    p.line([(140, 960), (940, 960)], INK, 5)
    for k in range(6):
        x = 220 + k * 120; ang = 30 if k == 0 else (14 if k == 1 else 0)
        pts = K.rot([(x - 30, 960), (x + 30, 960), (x + 30, 700), (x - 30, 700)], x + 30, 960, ang)
        p.poly(pts, fill=RED if k == 0 else WHITE, c=INK, w=5)
        for dy in (780, 880):
            cxp, cyp = K.rot([(x, dy)], x + 30, 960, ang)[0]
            p.circle(cxp, cyp, 9, None, 0, fill=INK if k else WHITE)


def t03(p):  # Juillet 2011 : calendrier d'été
    blob(p, CX, CY, 300)
    x0, y0, x1, y1 = calendar(p, CX, CY, 1.3, head=YEL)
    for r in range(4):
        for c in range(6):
            p.circle(x0 + 50 + c * 52, y0 + 45 + r * 52, 8, None, 0, fill=GREY)
    p.circle(x1 - 10, y0 - 230, 70, INK, 5, fill=YEL)
    for k in range(8):
        a = math.radians(k * 45)
        p.line([(x1 - 10 + 90 * math.cos(a), y0 - 230 + 90 * math.sin(a)), (x1 - 10 + 120 * math.cos(a), y0 - 230 + 120 * math.sin(a))], INK, 5)

def t04(p):  # Netflix va très bien : courbe verte qui monte
    p.rect(150, 450, 930, 1080, 30, INK, 5, fill=WHITE)
    for k in range(4): p.line([(190, 560 + k * 120), (890, 560 + k * 120)], (232, 228, 220), 3)
    for k, h in enumerate([120, 180, 240, 320, 400, 480]):
        p.rect(220 + k * 110, 1030 - h, 300 + k * 110, 1030, 8, INK, 4, fill=LGRN if k < 5 else GRN)
    p.line([(230, 880), (380, 820), (520, 740), (660, 650), (800, 540)], INK, 6)
    p.poly([(770, 520), (830, 520), (815, 575)], fill=INK, c=INK, w=3)
    star(p, 850, 470, 40, YEL)

def t05(p):  # DVD par la poste pour 10 $ : enveloppe rouge + disque + boîte aux lettres
    blob(p, CX, CY, 320)
    p.rect(CX + 150, 820, CX + 190, 1060, 6, INK, 5, fill=GREY2)
    p.rect(CX + 60, 690, CX + 290, 830, 60, INK, 6, fill=BLUE)
    p.rect(CX + 270, 610, CX + 290, 700, 4, INK, 4, fill=RED); p.rect(CX + 270, 610, CX + 330, 640, 4, INK, 4, fill=RED)
    x0, y0, x1, y1 = envelope(p, CX - 110, 760, 320)
    disc(p, CX - 110, y0 - 40, 90)
    envelope(p, CX - 110, 760, 320)
    p.line([(CX - 110 - 140, 980), (CX - 110 + 140, 980)], INK, 0)

def t06(p):  # films en streaming : écran + lecture + pop-corn
    blob(p, CX, CY, 320)
    x0, y0, x1, y1 = tv(p, CX, CY - 40, 600)
    play(p, CX, (y0 + y1) / 2, 90)
    for k in range(4): p.rect(x0 + 30 + k * 130, y1 - 40, x0 + 140 + k * 130, y1 - 20, 6, None, 0, fill=(90, 96, 116))
    bx = CX + 250; by = CY + 230
    p.poly([(bx - 70, by - 60), (bx + 70, by - 60), (bx + 50, by + 90), (bx - 50, by + 90)], fill=WHITE, c=INK, w=5)
    for k in range(3): p.line([(bx - 45 + k * 45, by - 60), (bx - 33 + k * 40, by + 90)], RED, 10)
    for k, (dx, dy) in enumerate([(-50, -80), (-10, -95), (30, -85), (60, -70), (-30, -60), (15, -65)]):
        p.circle(bx + dx, by + dy, 24, INK, 4, fill=(250, 236, 200))

def t07(p):  # le patron est sûr : silhouette générique + bulle de pensée avec lecture
    blob(p, CX, CY + 20, 320)
    shadow(p, CX - 120, 1145, 160)
    person(p, CX - 120, 1140, 1.0, top=(70, 76, 96))
    for r, (x, y) in zip((14, 22), [(CX - 30, 640), (CX + 20, 590)]): p.circle(x, y, r, INK, 4, fill=WHITE)
    p.circle(CX + 180, 470, 150, INK, 5, fill=WHITE)
    for a in range(0, 360, 40):
        p.circle(CX + 180 + 140 * math.cos(math.radians(a)), 470 + 140 * math.sin(math.radians(a)), 40, None, 0, fill=WHITE)
    p.circle(CX + 180, 470, 145, None, 0, fill=WHITE)
    x0, y0, x1, y1 = tv(p, CX + 180, 460, 200)
    play(p, CX + 180, (y0 + y1) / 2, 40)

def t08(p):  # il sépare les deux offres : boîte coupée en deux
    blob(p, CX, CY, 330)
    p.rect(CX - 330, 520, CX - 30, 920, 24, INK, 6, fill=WHITE)
    p.rect(CX + 30, 520, CX + 330, 920, 24, INK, 6, fill=WHITE)
    envelope(p, CX - 180, 720, 200)
    x0, y0, x1, y1 = tv(p, CX + 180, 700, 220); play(p, CX + 180, (y0 + y1) / 2, 40)
    p.dashed([(CX, 450), (CX, 990)], RED, 6)
    p.line([(CX - 60, 430), (CX, 470), (CX + 60, 430)], INK, 0)
    p.circle(CX - 26, 420, 22, INK, 5, fill=YEL); p.circle(CX + 26, 420, 22, INK, 5, fill=YEL)
    p.line([(CX - 10, 440), (CX + 30, 500)], GREY2, 8); p.line([(CX + 10, 440), (CX - 30, 500)], GREY2, 8)

def t09(p):  # garder les deux = payer deux fois : deux étiquettes qui s'additionnent
    blob(p, CX, CY, 320)
    tag(p, CX - 200, 560, 1.0, WHITE, -8); envelope(p, CX - 230, 560, 90)
    tag(p, CX + 200, 560, 1.0, WHITE, 8)
    x0, y0, x1, y1 = tv(p, CX + 170, 555, 90)
    p.text((CX, 560), "+", F("InterDisplay-Black.otf", 110), INK)
    p.line([(CX - 200, 700), (CX - 200, 760), (CX, 820)], INK, 5); p.line([(CX + 200, 700), (CX + 200, 760), (CX, 820)], INK, 5)
    tag(p, CX, 930, 1.6, YEL)

def t10(p):  # 60 % plus cher du jour au lendemain : jauge dans le rouge
    blob(p, CX, CY + 40, 320)
    gauge(p, CX, 900, 300, 0.9)
    tag(p, CX + 230, 520, 0.8, YEL, -12); arrow_up(p, CX + 330, 400, 200)

def t11(p):  # les clients sont furieux : bulles de colère
    for (x, y, w, col) in [(CX - 170, 560, 260, PINK), (CX + 150, 620, 220, (246, 175, 160)), (CX - 30, 830, 300, PINK)]:
        p.rect(x - w / 2 + 8, y - 70 + 8, x + w / 2 + 8, y + 70 + 8, 40, None, 0, fill=SHAD)
        p.rect(x - w / 2, y - 70, x + w / 2, y + 70, 40, INK, 5, fill=col)
        p.poly([(x - 30, y + 66), (x - 50, y + 110), (x, y + 66)], fill=col, c=None)
        p.line([(x - 30, y + 70), (x - 50, y + 110), (x, y + 70)], INK, 5)
        zz = [(x - w / 2 + 40 + k * 30, y + (-18 if k % 2 else 18)) for k in range(int((w - 80) / 30) + 1)]
        p.line(zz, RED, 7)
    for k in range(3): p.line([(CX + 300 + k * 20, 430 + k * 10), (CX + 330 + k * 20, 400 + k * 10)], RED, 6)

def t12(p):  # 18 septembre, il s'excuse… : e-mail d'excuses + goutte de sueur
    blob(p, CX, CY, 320)
    x0, y0, x1, y1 = (CX - 280, 470, CX + 280, 1000)
    p.rect(x0 + 12, y0 + 12, x1 + 12, y1 + 12, 26, None, 0, fill=SHAD)
    p.rect(x0, y0, x1, y1, 26, INK, 6, fill=WHITE)
    p.rect(x0, y0, x1, y0 + 70, 26, INK, 6, fill=BLUE2)
    for k in range(3): p.circle(x0 + 40 + k * 32, y0 + 35, 9, None, 0, fill=WHITE)
    for k, w in enumerate([380, 440, 300, 420, 360, 260]):
        p.line([(x0 + 50, y0 + 140 + k * 60), (x0 + 50 + w, y0 + 140 + k * 60)], GREY2 if k else INK, 10 if k == 0 else 7)
    cx2, cy2 = x1 - 20, y0 - 20
    p.poly([(cx2, cy2 - 70), (cx2 + 40, cy2 + 10), (cx2 - 40, cy2 + 10)], fill=(150, 200, 240), c=None)
    p.circle(cx2, cy2 + 20, 42, INK, 0, fill=(150, 200, 240))
    p.arc(cx2, cy2 + 20, 42, 42, 20, 160, INK, 4)

def t13(p):  # les DVD partent dans une nouvelle entreprise (Qwikster)
    blob(p, CX, CY, 330)
    storefront(p, CX + 150, 1000, 400, 380)
    envelope(p, CX - 250, 700, 220)
    disc(p, CX - 250, 600, 60); envelope(p, CX - 250, 700, 220)
    p.dashed([(CX - 120, 700), (CX - 60, 700)], RED, 6)
    p.line([(CX - 80, 680), (CX - 55, 700), (CX - 80, 720)], RED, 6)
    sparkle(p, CX + 330, 560, 18); sparkle(p, CX + 380, 610, 12)

def t14(p):  # un autre site, un autre compte, une autre facture : tout en double
    def browser(x, y):
        p.rect(x - 110, y - 80, x + 110, y + 80, 14, INK, 5, fill=WHITE); p.rect(x - 110, y - 80, x + 110, y - 50, 14, INK, 5, fill=BLUE2)
        p.line([(x - 80, y - 10), (x + 60, y - 10)], GREY2, 6); p.line([(x - 80, y + 25), (x + 20, y + 25)], GREY2, 6)
    def account(x, y):
        p.rect(x - 110, y - 80, x + 110, y + 80, 14, INK, 5, fill=WHITE); user(p, x - 50, y + 5, 0.7, PINK)
        p.line([(x + 10, y - 15), (x + 80, y - 15)], GREY2, 6); p.line([(x + 10, y + 20), (x + 70, y + 20)], GREY2, 6)
    def bill_(x, y):
        pts = [(x - 90, y - 100), (x + 90, y - 100), (x + 90, y + 90)] + [(x + 90 - k * 30, y + 100 - (k % 2) * 20) for k in range(7)]
        p.poly(pts, fill=WHITE, c=INK, w=5)
        for k in range(3): p.line([(x - 60, y - 60 + k * 40), (x + 60, y - 60 + k * 40)], GREY2, 6)
        p.line([(x + 10, y + 60), (x + 60, y + 60)], RED, 8)
    for row, fn in enumerate([browser, account, bill_]):
        y = 470 + row * 230
        fn(CX - 150, y); fn(CX + 150, y)
        p.text((CX, y), "×2", F("InterDisplay-Black.otf", 52), RED)

def t15(p):  # c'est la goutte d'eau : verre qui déborde
    blob(p, CX, CY, 300)
    p.poly([(CX - 150, 520), (CX + 150, 520), (CX + 120, 1000), (CX - 120, 1000)], fill=(214, 232, 246), c=None)
    p.line([(CX - 150, 520), (CX - 120, 1000), (CX + 120, 1000), (CX + 150, 520)], INK, 6)
    p.line([(CX - 175, 520), (CX - 175, 620)], (150, 200, 240), 10); p.line([(CX + 175, 520), (CX + 178, 660)], (150, 200, 240), 10)
    p.poly([(CX, 330), (CX + 34, 400), (CX - 34, 400)], fill=(150, 200, 240), c=None)
    p.circle(CX, 410, 36, INK, 0, fill=(150, 200, 240)); p.arc(CX, 410, 36, 36, 20, 160, INK, 4)
    shadow(p, CX, 1010, 180)

def t16(p):  # les abonnés partent : porte de sortie
    blob(p, CX, CY, 320)
    p.rect(CX + 150, 470, CX + 380, 1000, 10, INK, 6, fill=SAND2)
    p.poly([(CX + 150, 470), (CX + 280, 520), (CX + 280, 1040), (CX + 150, 1000)], fill=SAND, c=INK, w=5)
    p.circle(CX + 255, 770, 9, None, 0, fill=INK)
    for k in range(4):
        user(p, CX - 300 + k * 120, 820 - k * 8, 0.9, GREY if k < 3 else BLUE)
        p.dashed([(CX - 260 + k * 120, 900), (CX - 170 + k * 120, 900)], RED, 4)

def t17(p):  # l'action s'effondre de plus de 70 %
    K.r23(p)

def t18(p):  # Qwikster abandonné : la boutique condamnée
    blob(p, CX, CY, 330)
    storefront(p, CX, 1020, 520, 460, closed=True)
    for k, (x, y, a) in enumerate([(CX - 200, 540, -10), (CX + 190, 560, 12)]):
        pts = K.rot([(x - 90, y - 18), (x + 90, y - 18), (x + 90, y + 18), (x - 90, y + 18)], x, y, a)
        p.poly(pts, fill=SAND2, c=INK, w=4)

def t19(p):  # 23 jours après, sans avoir ouvert : calendrier barré + écriteau fermé
    blob(p, CX, CY, 320)
    x0, y0, x1, y1 = calendar(p, CX - 110, CY - 40, 1.1)
    for r in range(4):
        for c in range(6):
            n = r * 6 + c
            xx, yy = x0 + 40 + c * 46, y0 + 40 + r * 46
            if n < 23:
                p.line([(xx - 12, yy - 12), (xx + 12, yy + 12)], RED, 5); p.line([(xx + 12, yy - 12), (xx - 12, yy + 12)], RED, 5)
            else:
                p.circle(xx, yy, 7, None, 0, fill=GREY)
    sx, sy = CX + 220, CY + 180
    p.line([(sx - 60, sy - 70), (sx, sy - 130), (sx + 60, sy - 70)], INK, 4)
    p.rect(sx - 110, sy - 70, sx + 110, sy + 60, 16, INK, 5, fill=WHITE)
    p.rect(sx - 30, sy - 20, sx + 30, sy + 35, 8, INK, 4, fill=YEL); p.arc(sx, sy - 20, 22, 30, 180, 360, INK, 6)

def t20(p):  # le plus fou ? (retournement)
    K.r26(p)

def t21(p):  # aujourd'hui, plus de 325 millions d'abonnés : globe + écrans
    for k in range(12):
        a = k * 2.4; r = 380 + (k % 3) * 30
        sparkle(p, CX + r * math.cos(a), CY + r * 0.9 * math.sin(a), 12, GREY2)
    p.circle(CX + 10, CY + 10, 210, None, 0, fill=BLUE2)
    p.circle(CX, CY, 210, INK, 6, fill=BLUE)
    for x, y, rx, ry in [(-80, -70, 80, 55), (60, 20, 70, 95), (-60, 100, 50, 40), (110, -110, 45, 30)]:
        a, b = p.T(CX + x - rx, CY + y - ry); c, d = p.T(CX + x + rx, CY + y + ry)
        p.d.ellipse((a, b, c, d), fill=LGRN, outline=INK, width=8)
    for a in range(0, 360, 60):
        x, y = CX + 320 * math.cos(math.radians(a + 30)), CY + 300 * math.sin(math.radians(a + 30))
        x0, y0, x1, y1 = tv(p, x, y, 130); play(p, x, (y0 + y1) / 2, 22, GRN)

def t22(p):  # il voulait aller trop vite : compteur à fond
    blob(p, CX, CY + 40, 320)
    gauge(p, CX, 880, 300, 0.94)
    for k in range(4): p.line([(CX - 360 - k * 10, 560 + k * 50), (CX - 260 - k * 10, 560 + k * 50)], RED, 6)

def t23(p):  # et toi, tu resterais abonné si +60 % ? : interrupteur + étiquette qui monte
    blob(p, CX, CY, 320)
    p.rect(CX - 230, 640, CX + 110, 820, 90, INK, 6, fill=LGRN)
    p.circle(CX + 20, 730, 78, INK, 6, fill=WHITE)
    tag(p, CX + 230, 540, 0.75, YEL, -10); arrow_up(p, CX + 320, 410, 190)
    bubble(p, CX - 60, 1000, 240, BLUE)

def t24(p):  # fin
    K.r31(p)

PLANS_TURBO = [  # minutage d'origine (voix Turbo de test), recalé ci-dessous sur la voix v4
    (0.0, 2.4, t01), (2.4, 4.1, t02), (4.1, 5.9, t03), (5.9, 7.2, t04), (7.2, 10.9, t05), (10.9, 13.5, t06),
    (13.5, 17.4, t07), (17.4, 20.2, t08), (20.2, 23.2, t09), (23.2, 26.8, t10), (26.8, 28.0, t11), (28.0, 32.7, t12),
    (32.7, 37.4, t13), (37.4, 40.3, t14), (40.3, 42.6, t15), (42.6, 44.2, t16), (44.2, 48.6, t17), (48.6, 51.5, t18),
    (51.5, 54.9, t19), (54.9, 57.5, t20), (57.5, 62.3, t21), (62.3, 65.4, t22), (65.4, 69.4, t23), (69.4, 74.0, t24),
]
SCALE = {"t01": 1.0, "t04": 1.0, "t14": 1.0, "t17": 1.0, "t20": 1.0, "t21": 1.0, "t24": 1.0, "t11": 1.0, "t16": 1.0,
         "t13": 1.0, "t07": 1.0, "t12": 1.0}

def _phr(words_file):
    return M.R.chunk_from_phrases(M.R.load_words(os.path.join(HERE, words_file), ep.FIXES), ep.SUB_PHRASES)

def _retime():
    import numpy as np
    old = [s for s, _, _ in _phr("words_turbo.json")] + [74.0]
    new = [s for s, _, _ in _phr("words.json")] + [ep.TOTAL]
    w = lambda t: float(np.interp(t, old, new))
    return [(round(w(a), 2), round(w(b), 2) if b < 74.0 else ep.TOTAL, fn) for a, b, fn in PLANS_TURBO]

PLANS = _retime()

def draw_plan(fn):
    p = Pen(); p.k = SCALE.get(fn.__name__, 1.1); fn(p); p.k = 1.0
    return p

def subs():
    s = M.R.chunk_from_phrases(M.R.load_words(os.path.join(HERE, "words.json"), ep.FIXES), ep.SUB_PHRASES)
    return s[1:] if ep.SUB_TITLE_FIRST else s

if __name__ == "__main__":
    out = os.path.join(HERE, "work_ill"); os.makedirs(out, exist_ok=True)
    S = subs()
    ims = []
    for n, (t0, t1, fn) in enumerate(PLANS, 1):
        p = draw_plan(fn)
        best = None
        for s0, e0, ph in S:
            ov = min(e0, t1) - max(s0, t0)
            if ov > 0 and (best is None or ov > best[0]): best = (ov, ph)
        if best and n > 1: M.subtitle(p, best[1])
        im = p.im.resize((M.W, M.H), Image.LANCZOS); im.save(os.path.join(out, f"plan_{n:02d}.jpg"), quality=90)
        ims.append((n, t0, t1, im))
    tw, th, cols = 300, 533, 4
    for b in range(0, len(ims), 12):
        grp = ims[b:b + 12]; rows = (len(grp) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw + (cols + 1) * 18, rows * (th + 50) + 18), (250, 249, 246)); d = ImageDraw.Draw(sh)
        for i, (n, t0, t1, im) in enumerate(grp):
            x, y = 18 + (i % cols) * (tw + 18), 18 + (i // cols) * (th + 50)
            d.text((x, y + 6), f"Plan {n} · {t0:.1f}–{t1:.1f} s", font=ImageFont.truetype(M.FI + "Inter-Bold.otf", 20), fill=INK)
            sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 42))
            d.rectangle((x, y + 42, x + tw - 1, y + 42 + th - 1), outline=(205, 198, 186))
        sh.save(os.path.join(out, f"planche_{b // 12 + 1}.jpg"), quality=90)
    print("ok", len(ims), len(S))
