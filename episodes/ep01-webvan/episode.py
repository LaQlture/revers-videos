import math
import os
import random
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers02_webvan.mp4"
TOTAL = 84.0
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
W, H = R.W, R.H

FIXES = [("startup", "start-up"), ("librairie.", "librairies."), ("idée ?", "idée :"), ("bourse.", "Bourse :"),
         ("Objectif ?", "Objectif :"), ("Problème ?", "Problème :"), ("entrepots", "entrepôts"),
         ("dépense,", "dépense"), ("2000", "2 000")]


# ------------------------------------------------------------------ petits outils
def pop(canvas, im, cx, cy, t0, t, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.25):
        return
    p = R.ease_out_back(dt / 0.4)
    fade = 1 - (R.clamp((t - out_t) / 0.25) if out_t is not None else 0)
    if p <= 0.02 or fade <= 0:
        return
    s = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
    if fade < 1:
        s.putalpha(s.split()[3].point(lambda a: int(a * fade)))
    canvas.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def person_card(name, role, scale=1.0):
    S = 2
    w, h = 520, 640
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S, h * S), radius=48 * S, fill=(255, 255, 255, 240))
    cx = w * S / 2
    d.ellipse((cx - 170 * S, 50 * S, cx + 170 * S, 390 * S), fill=(225, 230, 238, 255))
    d.ellipse((cx - 70 * S, 110 * S, cx + 70 * S, 250 * S), fill=(70, 80, 100, 255))
    d.chord((cx - 135 * S, 255 * S, cx + 135 * S, 520 * S), 180, 360, fill=(70, 80, 100, 255))
    d.text((cx, 470 * S), name, font=R.F("Inter-Black.otf", 64 * S), fill=(20, 22, 30, 255), anchor="mm")
    d.text((cx, 550 * S), role, font=R.F("Inter-Bold.otf", 38 * S), fill=(110, 115, 130, 255), anchor="mm")
    return im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)


_BORDERS = person_card("Louis Borders", "fondateur de Webvan", 0.85)


def cities(canvas, t0, t, n=26, out_t=None):
    """26 points qui s'allument un par un, façon carte."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (R.clamp((t - out_t) / 0.3) if out_t is not None else 0)
    rnd = random.Random(11)
    d = ImageDraw.Draw(canvas)
    pts = []
    while len(pts) < n:
        x, y = rnd.uniform(140, W - 140), rnd.uniform(560, 1080)
        if all((x - a) ** 2 + (y - b) ** 2 > 90 ** 2 for a, b in pts):
            pts.append((x, y))
    shown = int(R.clamp((t - t0) / 1.6) * n)
    for i, (x, y) in enumerate(pts[:shown]):
        age = t - (t0 + i * 1.6 / n)
        r = 16 + 10 * math.exp(-age * 4)
        a = int(255 * fade)
        d.ellipse((x - r - 10, y - r - 10, x + r + 10, y + r + 10), fill=(255, 214, 10, int(60 * fade)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 214, 10, a))
    num = R.text_sprite(f"{shown} VILLES", R.F_BIG, R.WHITE, stroke=10)
    num = num.copy()
    num.putalpha(num.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(num, (int(W / 2 - num.width / 2), 380))


def bars(canvas, t0, t, out_t=None):
    """Ventes 178 M$ vs dépenses 525 M$."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (R.clamp((t - out_t) / 0.3) if out_t is not None else 0)
    d = ImageDraw.Draw(canvas)
    base = 1120
    scale = 1.1
    for k, (val, col, lab, start) in enumerate([(178, R.GREEN, "VENTES", t0), (525, R.RED, "DÉPENSES", t0 + 2.6)]):
        if t < start:
            continue
        p = R.ease_out((t - start) / 0.9)
        x = W / 2 - 230 + k * 260
        h = val * scale * p
        d.rounded_rectangle((x, base - h, x + 200, base), radius=18, fill=col + (int(255 * fade),))
        num = R.text_sprite(f"{int(val * p)} M$", R.F_MED, R.WHITE, stroke=7).copy()
        num.putalpha(num.split()[3].point(lambda v: int(v * fade)))
        canvas.alpha_composite(num, (int(x + 100 - num.width / 2), int(base - h - 110)))
        lb = R.text_sprite(lab, R.F_SMALL, (220, 220, 230), stroke=5).copy()
        lb.putalpha(lb.split()[3].point(lambda v: int(v * fade)))
        canvas.alpha_composite(lb, (int(x + 100 - lb.width / 2), base + 10))


def gauge(canvas, t0, t, value=1 / 3, out_t=None):
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = 1 - (R.clamp((t - out_t) / 0.3) if out_t is not None else 0)
    p = R.ease_out((t - t0) / 1.0)
    d = ImageDraw.Draw(canvas)
    x0, x1, y = 160, W - 160, 760
    d.rounded_rectangle((x0, y - 40, x1, y + 40), radius=40, fill=(255, 255, 255, int(60 * fade)),
                        outline=(255, 255, 255, int(200 * fade)), width=4)
    d.rounded_rectangle((x0 + 8, y - 32, x0 + 8 + (x1 - x0 - 16) * value * p, y + 32), radius=32,
                        fill=R.YELLOW + (int(255 * fade),))
    lab = R.text_sprite("1/3 DE LA CAPACITÉ", R.F_MED, R.YELLOW, stroke=7).copy()
    lab.putalpha(lab.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(lab, (int(W / 2 - lab.width / 2), y - 190))


def stock_drop(canvas, t0, t, out_t=None):
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    R.falling_chart(canvas, t0, t, y=820, out_t=out_t)
    a = R.text_sprite("30 $", R.F_BIG, R.GREEN, stroke=10)
    canvas.alpha_composite(a, (130, 420))
    if t >= t0 + 2.0:
        p = R.ease_out_back((t - t0 - 2.0) / 0.4)
        b = R.text_sprite("0,06 $", R.F_BIG, R.RED, stroke=10)
        b = b.resize((max(1, int(b.width * p)), max(1, int(b.height * p))))
        canvas.alpha_composite(b, (int(W - 120 - b.width), 1000))


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


_HAS_TUBS = False
try:
    Image.open(A + "tubs.png")
    _HAS_TUBS = True
except Exception:
    pass

BACKGROUNDS = {
    "kitchen": img("kitchen.jpg", pan=(0.35, 0.3), zoom=(1.05, 1.2), dark=0.25),
    "kitchen_screen": img("kitchen.jpg", pan=(0.25, 0.27), zoom=(1.6, 1.8), dark=0.2, pan_y=0.35),
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.35),
    "money2": img("money.jpg", pan=(0.7, 0.4), zoom=(1.3, 1.1), dark=0.45),
    "door": img("door.jpg", pan=(0.75, 0.8), zoom=(1.05, 1.2), dark=0.25),
    "door2": img("door.jpg", pan=(0.85, 0.7), zoom=(1.2, 1.05), dark=0.3),
    "vans": img("vans.jpg", pan=(0.75, 0.45), zoom=(1.0, 1.15), dark=0.25),
    "vans2": img("vans.jpg", pan=(0.3, 0.6), zoom=(1.2, 1.05), dark=0.3),
    "books": img("bookstore.jpg", pan=(0.3, 0.6), zoom=(1.05, 1.2), dark=0.35),
    "trading": img("trading.jpg", pan=(0.2, 0.45), zoom=(1.05, 1.2), dark=0.3, pan_y=0.65),
    "warehouse": img("warehouse.jpg", pan=(0.5, 0.5), zoom=(1.0, 1.35), dark=0.25),
    "warehouse2": img("warehouse.jpg", pan=(0.2, 0.75), zoom=(1.15, 1.05), dark=0.35),
    "warehouse_g": img("warehouse.jpg", pan=(0.8, 0.6), zoom=(1.1, 1.2), dark=0.55, gray=0.8),
    "dead": img("warehouse_dead.jpg", pan=(0.45, 0.55), zoom=(1.05, 1.2), dark=0.35),
    "tubs": (img("tubs.png", pan=(0.5, 0.5), zoom=(1.0, 1.1), dark=0.3) if _HAS_TUBS
             else (lambda: R.GradBG((10, 12, 22), (26, 34, 52)))),
    "trading2": img("trading.jpg", pan=(0.7, 0.5), zoom=(1.25, 1.1), dark=0.55, pan_y=0.6),
    "trading_red": img("trading.jpg", pan=(0.45, 0.55), zoom=(1.1, 1.3), dark=0.6, gray=0.9),
    "kitchen_dark": img("kitchen.jpg", pan=(0.6, 0.4), zoom=(1.1, 1.25), dark=0.55, gray=0.6),
    "money_g": img("money.jpg", pan=(0.5, 0.5), zoom=(1.15, 1.3), dark=0.65, gray=0.7),
    "vans_g": img("vans.jpg", pan=(0.6, 0.4), zoom=(1.05, 1.2), dark=0.6, gray=0.9),
    "vans_dark": img("vans.jpg", pan=(0.2, 0.5), zoom=(1.3, 1.1), dark=0.5),
    "grad_dark": lambda: R.GradBG((10, 12, 22), (26, 34, 52)),
    "grad_red": lambda: R.GradBG((22, 6, 10), (70, 8, 16)),
    "grad_blue": lambda: R.GradBG((8, 14, 34), (20, 30, 70)),
}

SCENES = [
    (0.0, 4.2, "kitchen"),
    (4.2, 8.8, "money"),
    (8.8, 11.0, "door"),
    (11.0, 12.7, "vans"),
    (12.7, 17.1, "books"),
    (17.1, 19.5, "kitchen_screen"),
    (19.5, 22.5, "vans2"),
    (22.5, 25.4, "money2"),
    (25.4, 30.2, "trading"),
    (30.2, 33.0, "trading2"),
    (33.0, 35.8, "warehouse"),
    (35.8, 40.9, "warehouse2"),
    (40.9, 45.5, "warehouse_g"),
    (45.5, 49.5, "kitchen_dark"),
    (49.5, 53.6, "money_g"),
    (53.6, 56.7, "warehouse_g"),
    (56.7, 60.3, "trading_red"),
    (60.3, 65.0, "dead"),
    (65.0, 68.9, "vans_g"),
    (68.9, 72.9, "vans_dark"),
    (72.9, 79.6, "door2"),
    (79.6, 84.0, "grad_blue"),
]

SFX = [("hit", 7.3), ("hit", 61.9)]


def overlays(c, t):
    # accroche
    R.pill(c, "1999 · LA LIVRAISON DE COURSES EN LIGNE", 0.15, t, y=420, color=R.YELLOW, out_t=4.0)
    R.big_number(c, 4.5, t, 800_000_000, R.fmt_int, "levés", suffix=" $", y=700, dur=1.0, out_t=8.6)
    if 7.3 <= t < 8.8:
        R.stamp(c, "DISPARUE EN 2 ANS", 7.3, t, y=1040, size=90)
    R.big_number(c, 9.0, t, 1, lambda v: "Pourtant…", "elle avait raison", color=R.YELLOW, y=720, dur=0.01,
                 out_t=10.8)
    # Webvan / fondateur
    R.big_number(c, 11.1, t, 1, lambda v: "WEBVAN", None, color=R.WHITE, y=720, dur=0.01, out_t=12.5)
    if 12.7 <= t < 17.1:
        pop(c, _BORDERS, W / 2, 760, 12.9, t, out_t=16.9)
    R.pill(c, "A CRÉÉ UNE GRANDE CHAÎNE DE LIBRAIRIES", 14.8, t, y=420, out_t=16.9)
    # l'idée
    R.pill(c, "TU COMMANDES EN LIGNE…", 17.2, t, y=420, out_t=19.3)
    R.pill(c, "… UN CAMION LIVRE À L'HEURE CHOISIE", 19.6, t, y=420, color=R.YELLOW, out_t=22.3)
    # investisseurs + Bourse
    R.pill(c, "SEQUOIA · BENCHMARK · SOFTBANK…", 22.6, t, y=420, out_t=25.2)
    R.pill(c, "NOVEMBRE 1999 · ENTRÉE EN BOURSE", 25.6, t, y=420, out_t=30.0)
    R.big_number(c, 30.3, t, 375, lambda v: f"+{int(round(v))} M$", "en Bourse", color=R.GREEN, y=760, dur=0.8,
                 out_t=32.8)
    # la folie des grandeurs
    R.big_number(c, 33.1, t, 1, lambda v: "TRÈS GRAND", None, color=R.YELLOW, y=720, dur=0.01, out_t=35.6)
    R.big_number(c, 36.7, t, 1_000_000_000, R.fmt_int, "pour les entrepôts", suffix=" $", y=720, dur=1.0,
                 out_t=40.7)
    cities(c, 43.2, t, out_t=45.3)
    R.pill(c, "DES KILOMÈTRES DE TAPIS ROULANTS", 41.0, t, y=1000, out_t=43.1)
    # ventes vs dépenses
    R.big_number(c, 45.7, t, 1, lambda v: "PROBLÈME", "les clients ne suivent pas", color=R.RED, y=720, dur=0.01, out_t=49.3)
    bars(c, 49.6, t, out_t=53.4)
    # capacité
    gauge(c, 54.0, t, out_t=56.5)
    # l'action
    stock_drop(c, 56.9, t, out_t=60.1)
    # faillite
    R.big_number(c, 60.4, t, 2001, lambda v: "JUILLET 2001", None, color=R.WHITE, y=560, dur=0.01, out_t=64.8)
    if 61.9 <= t < 65.0:
        R.stamp(c, "FAILLITE", 61.9, t, y=800)
    R.pill(c, "2 000 EMPLOIS SUPPRIMÉS", 62.9, t, y=1030, color=(255, 140, 140), bg=(20, 0, 0, 190), out_t=64.8)
    # Amazon
    R.big_number(c, 65.2, t, 1, lambda v: "MAIS…", "l'histoire ne s'arrête pas là", color=R.YELLOW, y=640,
                 dur=0.01, out_t=66.8)
    R.pill(c, "Des anciens de Webvan partent chez Amazon", 67.0, t, y=760, color=R.WHITE, out_t=68.7)
    R.pill(c, "2009 · AMAZON RACHÈTE LA MARQUE", 69.2, t, y=420, color=R.YELLOW, out_t=72.7)
    if _HAS_TUBS:
        R.pill(c, "Les vrais bacs de livraison Webvan", 69.6, t, y=1000, out_t=72.7)
    # conclusion
    R.pill(c, "AUJOURD'HUI : BANAL", 73.1, t, y=420, out_t=79.4)
    R.big_number(c, 77.6, t, 20, lambda v: f"{int(round(v))} ANS", "d'avance", color=R.YELLOW, y=720, dur=0.6,
                 out_t=79.4)
    # appel + nom
    if t >= 79.8:
        p = R.ease_out_back((t - 79.8) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(640 - s2.height / 2)))
        R.pill(c, "Tu te fais livrer tes courses ?", 80.3, t, y=820, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 81.6:
        p = R.ease_out_back((t - 81.6) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(1000 - s2.height / 2)))
    R.arrow_down(c, 81.8, t, y=1480)
