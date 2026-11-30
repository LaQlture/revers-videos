import math
import os
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers03_petscom.mp4"
TOTAL = 93.0
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
W, H = R.W, R.H

FIXES = [("soutenu", "soutenue"), ("bourse", "Bourse…"), ("1998,", "1998 :"), ("internet", "Internet"),
         ("litières,", "litière,"), ("jouets,", "jouets…"), ("livrez", "livrés"),
         ("chaussettes,", "chaussette,"), ("télé", "télé,"), ("Thanksgiving", "Thanksgiving,"),
         ("2000,", "2000 :", 0), ("2000,", "2000 :", 1), ("million", "million de"), ("bourse.", "Bourse."),
         ("levé.", "levés."), ("millions", "millions de", 1), ("cher", "cher…"), ("produits,", "produits…"),
         ("vend,", "vend…"), ("fou,", "fou ?"), ("vendre", "Vendre", 1), ("rachetée.", "rachetée…"),
         ("Plus", "plus", 1)]


# ------------------------------------------------------------------ petits outils
def _fade(t, out_t, d=0.3):
    return 1 - (R.clamp((t - out_t) / d) if out_t is not None else 0)


def _alpha(im, f):
    if f >= 1:
        return im
    im = im.copy()
    im.putalpha(im.split()[3].point(lambda a: int(a * f)))
    return im


def pop(canvas, im, cx, cy, t0, t, out_t=None):
    dt = t - t0
    if dt < 0 or (out_t is not None and t > out_t + 0.25):
        return
    p = R.ease_out_back(dt / 0.4)
    fade = _fade(t, out_t, 0.25)
    if p <= 0.02 or fade <= 0:
        return
    s = im.resize((max(1, int(im.width * p)), max(1, int(im.height * p))), Image.BILINEAR)
    canvas.alpha_composite(_alpha(s, fade), (int(cx - s.width / 2), int(cy - s.height / 2)))


def word_pop(canvas, txt, t0, t, y, color=R.WHITE, out_t=None, font=None):
    spr = R.text_sprite(txt, font or R.F("Inter-Black.otf", 120), color, stroke=10)
    pop(canvas, spr, W / 2, y, t0, t, out_t)


def _star(d, cx, cy, r1, r2, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill)


def tv_icon():
    """Vieille télé générique avec une étoile à l'écran (aucun personnage)."""
    S = 2
    w, h = 520, 460
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((200 * S, 40 * S, 260 * S, 110 * S), fill=(230, 230, 235, 255), width=10 * S)
    d.line((330 * S, 30 * S, 260 * S, 110 * S), fill=(230, 230, 235, 255), width=10 * S)
    d.rounded_rectangle((20 * S, 100 * S, 500 * S, 420 * S), radius=40 * S, fill=(60, 44, 34, 255),
                        outline=(240, 240, 245, 255), width=8 * S)
    d.rounded_rectangle((55 * S, 135 * S, 390 * S, 385 * S), radius=30 * S, fill=(20, 40, 80, 255))
    _star(d, 222 * S, 262 * S, 95 * S, 40 * S, R.YELLOW + (255,))
    for k in range(2):
        d.ellipse((420 * S, (170 + k * 90) * S, 470 * S, (220 + k * 90) * S), fill=(230, 230, 235, 255))
    d.rectangle((110 * S, 420 * S, 150 * S, 455 * S), fill=(230, 230, 235, 255))
    d.rectangle((370 * S, 420 * S, 410 * S, 455 * S), fill=(230, 230, 235, 255))
    return im.resize((w, h), Image.LANCZOS)


_TV = tv_icon()


def ring(canvas, t0, t, value=0.54, y=760, out_t=None):
    """Anneau qui se remplit : la part achetée par Amazon."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    p = R.ease_out((t - t0) / 1.0)
    S = 2
    r = 250
    im = Image.new("RGBA", (2 * r * S + 40, 2 * r * S + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    box = (20, 20, 20 + 2 * r * S, 20 + 2 * r * S)
    d.ellipse(box, fill=(0, 0, 0, 120))
    d.arc(box, 0, 360, fill=(255, 255, 255, 90), width=48 * S)
    d.arc(box, -90, -90 + 360 * value * p, fill=R.YELLOW + (255,), width=48 * S)
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    canvas.alpha_composite(_alpha(im, fade), (int(W / 2 - im.width / 2), int(y - im.height / 2)))
    num = R.text_sprite(f"{int(round(54 * p))} %", R.F_BIG, R.WHITE, stroke=10)
    canvas.alpha_composite(_alpha(num, fade), (int(W / 2 - num.width / 2), int(y - num.height / 2)))
    lab = R.text_sprite("pour Amazon", R.F_MED, R.YELLOW, stroke=7)
    canvas.alpha_composite(_alpha(lab, fade * R.clamp((t - t0 - 0.3) / 0.3)),
                           (int(W / 2 - lab.width / 2), int(y + r + 30)))


def bars(canvas, t, out_t=None):
    """Ventes 7,6 M$ vs coût 12,5 M$."""
    if t < 56.3 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    d = ImageDraw.Draw(canvas)
    base = 1140
    scale = 46
    for k, (val, col, lab, start) in enumerate([(7.6, R.GREEN, "VENDU", 56.3), (12.5, R.RED, "COÛT", 59.4)]):
        if t < start:
            continue
        p = R.ease_out((t - start) / 0.9)
        x = W / 2 - 250 + k * 300
        h = val * scale * p
        d.rounded_rectangle((x, base - h, x + 200, base), radius=18, fill=col + (int(255 * fade),))
        num = R.text_sprite(f"{val * p:.1f} M$".replace(".", ","), R.F_MED, R.WHITE, stroke=7)
        canvas.alpha_composite(_alpha(num, fade), (int(x + 100 - num.width / 2), int(base - h - 110)))
        lb = R.text_sprite(lab, R.F_SMALL, (230, 230, 235), stroke=5)
        canvas.alpha_composite(_alpha(lb, fade), (int(x + 100 - lb.width / 2), base + 12))


def stock_drop(canvas, t0, t, out_t=None):
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    R.falling_chart(canvas, t0, t, y=820, out_t=out_t)
    a = R.text_sprite("11 $", R.F_BIG, R.GREEN, stroke=10)
    canvas.alpha_composite(_alpha(a, fade), (140, 430))
    if t >= 76.3:
        p = R.ease_out_back((t - 76.3) / 0.4)
        b = R.text_sprite("0,19 $", R.F_BIG, R.RED, stroke=10)
        b = b.resize((max(1, int(b.width * p)), max(1, int(b.height * p))))
        canvas.alpha_composite(_alpha(b, fade), (int(W - 120 - b.width), 1000))


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


BACKGROUNDS = {
    "office_open": img("office.jpg", pan=(0.62, 0.55), zoom=(1.05, 1.25), dark=0.35),
    "trading": img("trading.jpg", pan=(0.25, 0.4), zoom=(1.05, 1.2), dark=0.3, pan_y=0.6),
    "office_g": img("office.jpg", pan=(0.85, 0.82), zoom=(1.3, 1.45), dark=0.45, gray=0.9),
    "crt_screen": img("crt.jpg", pan=(0.28, 0.28), zoom=(1.6, 1.8), dark=0.2, pan_y=0.25),
    "crt": img("crt.jpg", pan=(0.2, 0.35), zoom=(1.05, 1.15), dark=0.3),
    "crt_dog": img("crt.jpg", pan=(0.62, 0.6), zoom=(1.25, 1.1), dark=0.3),
    "warehouse": img("warehouse.jpg", pan=(0.5, 0.5), zoom=(1.0, 1.3), dark=0.3),
    "delivery": img("delivery.jpg", pan=(0.42, 0.42), zoom=(1.2, 1.4), dark=0.25, pan_y=0.45),
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.4),
    "money2": img("money.jpg", pan=(0.7, 0.45), zoom=(1.3, 1.1), dark=0.4),
    "parade_dark": img("parade.jpg", pan=(0.1, 0.18), zoom=(1.05, 1.2), dark=0.45),
    "stadium_screen": img("stadium_clean.jpg", pan=(0.5, 0.5), zoom=(2.2, 2.5), dark=0.25, pan_y=0.5),
    "parade": img("parade.jpg", pan=(0.58, 0.52), zoom=(1.1, 1.25), dark=0.25, pan_y=0.35),
    "stadium": img("stadium_clean.jpg", pan=(0.42, 0.58), zoom=(1.0, 1.1), dark=0.3),
    "stadium_fire": img("stadium_clean.jpg", pan=(0.5, 0.52), zoom=(1.5, 1.3), dark=0.3, pan_y=0.15),
    "trading2": img("trading.jpg", pan=(0.75, 0.6), zoom=(1.25, 1.1), dark=0.4, pan_y=0.6),
    "money_big": img("money.jpg", pan=(0.5, 0.5), zoom=(1.15, 1.35), dark=0.4),
    "office_dark": img("office.jpg", pan=(0.35, 0.45), zoom=(1.1, 1.25), dark=0.5, gray=0.7),
    "trading_red": img("trading.jpg", pan=(0.45, 0.55), zoom=(1.1, 1.3), dark=0.6, gray=0.9),
    "warehouse2": img("warehouse.jpg", pan=(0.85, 0.75), zoom=(1.2, 1.05), dark=0.35),
    "warehouse_g": img("warehouse.jpg", pan=(0.2, 0.3), zoom=(1.1, 1.25), dark=0.55, gray=0.8),
    "money_g": img("money.jpg", pan=(0.5, 0.5), zoom=(1.15, 1.3), dark=0.6, gray=0.7),
    "delivery2": img("delivery.jpg", pan=(0.45, 0.5), zoom=(1.0, 1.1), dark=0.3),
    "warehouse_g2": img("warehouse.jpg", pan=(0.5, 0.5), zoom=(1.4, 1.2), dark=0.6, gray=0.9),
    "office": img("office.jpg", pan=(0.5, 0.62), zoom=(1.0, 1.15), dark=0.35, gray=0.4),
    "trading_red2": img("trading.jpg", pan=(0.85, 0.75), zoom=(1.05, 1.2), dark=0.62, gray=0.95),
    "today": img("today.jpg", pan=(0.3, 0.36), zoom=(1.05, 1.15), dark=0.25),
    "today_box": img("today.jpg", pan=(0.62, 0.64), zoom=(1.35, 1.55), dark=0.25, pan_y=0.6),
    "money_last": img("money.jpg", pan=(0.3, 0.55), zoom=(1.25, 1.05), dark=0.4),
    "today_end": img("today.jpg", pan=(0.36, 0.3), zoom=(1.2, 1.3), dark=0.55),
}

SCENES = [
    (0.0, 4.1, "office_open"),
    (4.1, 7.6, "trading"),
    (7.6, 8.9, "office_g"),
    (8.9, 11.1, "crt_screen"),
    (11.1, 13.7, "crt"),
    (13.7, 16.8, "crt_dog"),
    (16.8, 19.3, "warehouse"),
    (19.3, 20.4, "delivery"),
    (20.4, 24.4, "money"),
    (24.4, 27.3, "money2"),
    (27.3, 31.0, "parade_dark"),
    (31.0, 32.9, "stadium_screen"),
    (32.9, 36.7, "parade"),
    (36.7, 39.8, "stadium"),
    (39.8, 41.9, "stadium_fire"),
    (41.9, 44.4, "trading2"),
    (44.4, 47.2, "money_big"),
    (47.2, 49.4, "office_dark"),
    (49.4, 51.3, "trading_red"),
    (51.3, 54.8, "warehouse2"),
    (54.8, 58.0, "warehouse_g"),
    (58.0, 60.9, "money_g"),
    (60.9, 64.0, "delivery2"),
    (64.0, 67.0, "delivery"),
    (67.0, 69.6, "warehouse_g2"),
    (69.6, 73.6, "office"),
    (73.6, 77.8, "trading_red2"),
    (77.8, 81.8, "today"),
    (81.8, 84.6, "today_box"),
    (84.6, 87.4, "money_last"),
    (87.4, 93.0, "today_end"),
]

SFX = [("hit", 7.7), ("hit", 49.6), ("hit", 72.7)]


def overlays(c, t):
    # accroche
    R.big_number(c, 0.5, t, 268, lambda v: str(int(round(v))), "JOURS", color=R.YELLOW, y=680, dur=1.0,
                 out_t=3.9)
    R.pill(c, "SOUTENUE PAR AMAZON", 4.6, t, y=420, color=R.YELLOW, out_t=7.4)
    R.big_number(c, 6.1, t, 1, lambda v: "LA BOURSE…", None, color=R.GREEN, y=760, dur=0.01, out_t=7.4)
    if 7.6 <= t < 8.9:
        R.stamp(c, "FERMETURE", 7.7, t, y=800, size=120)
    # Pets.com
    R.big_number(c, 9.3, t, 1, lambda v: "PETS.COM", None, color=R.WHITE, y=720, dur=0.01, out_t=10.9)
    R.pill(c, "1998 · L'ANIMALERIE EN LIGNE", 11.2, t, y=420, color=R.YELLOW, out_t=16.6)
    word_pop(c, "CROQUETTES", 17.0, t, 600, out_t=19.1)
    word_pop(c, "LITIÈRE", 17.8, t, 760, out_t=19.1)
    word_pop(c, "JOUETS", 18.6, t, 920, out_t=19.1)
    R.pill(c, "LIVRÉS CHEZ TOI", 19.4, t, y=420, color=R.YELLOW, out_t=20.2)
    # Amazon
    ring(c, 20.8, t, out_t=24.2)
    R.pill(c, "1999 · AMAZON ACHÈTE", 20.5, t, y=380, out_t=24.2)
    R.pill(c, "DES DÉPENSES SANS LIMITE", 25.3, t, y=420,
           color=(255, 150, 150), bg=(20, 0, 0, 180), out_t=27.1)
    R.big_number(c, 25.5, t, 1, lambda v: "$ $ $", None, color=R.GREEN, y=760, dur=0.01, out_t=27.1)
    # mascotte
    pop(c, _TV, W / 2, 760, 27.6, t, out_t=30.8)
    R.pill(c, "SA MASCOTTE DEVIENT UNE STAR", 28.4, t, y=420, color=R.YELLOW, out_t=30.8)
    R.pill(c, "À LA TÉLÉ", 31.1, t, y=420, out_t=32.7)
    R.pill(c, "SON BALLON GÉANT", 33.0, t, y=420, color=R.YELLOW, out_t=36.5)
    R.pill(c, "THANKSGIVING · NEW YORK", 34.4, t, y=1060, out_t=36.5)
    # Super Bowl
    R.pill(c, "JANVIER 2000 · SUPER BOWL", 36.9, t, y=420, color=R.YELLOW, out_t=41.7)
    R.big_number(c, 40.0, t, 1.2, lambda v: f"{v:.1f} M$".replace(".", ","), "pour une seule pub",
                 color=R.YELLOW, y=760, dur=0.7, out_t=41.7)
    # Bourse
    R.pill(c, "FÉVRIER 2000 · ENTRÉE EN BOURSE", 42.2, t, y=420, color=R.GREEN, out_t=47.0)
    R.big_number(c, 44.6, t, 82.5, lambda v: f"{v:.1f} M$".replace(".", ","), "levés", color=R.GREEN,
                 y=760, dur=0.9, out_t=47.0)
    # le problème
    R.big_number(c, 48.6, t, 1, lambda v: "PROBLÈME", None, color=R.RED, y=740, dur=0.01, out_t=49.3)
    if 49.4 <= t < 51.3:
        R.stamp(c, "ÉNORME", 49.6, t, y=780, size=140)
    R.big_number(c, 52.3, t, 1, lambda v: "À PERTE", "elle revend moins cher", color=R.RED, y=740, dur=0.01, out_t=54.6)
    R.pill(c, "EN 3 MOIS", 55.0, t, y=420, color=R.YELLOW, out_t=60.7)
    bars(c, t, out_t=60.7)
    # la livraison
    R.big_number(c, 63.1, t, 20, lambda v: f"{int(round(v))} KG", "le sac de croquettes", color=R.YELLOW,
                 y=740, dur=0.6, out_t=63.9)
    R.pill(c, "PARTOUT", 64.1, t, y=420, out_t=66.8)
    R.pill(c, "LIVRAISON OFFERTE", 65.6, t, y=1060, color=R.YELLOW, bg=(0, 0, 0, 190), out_t=66.8)
    word_pop(c, "+ DE VENTES", 67.1, t, 640, color=R.GREEN, out_t=69.4)
    word_pop(c, "+ DE PERTES", 68.3, t, 840, color=R.RED, out_t=69.4)
    # la fin
    R.big_number(c, 69.8, t, 1, lambda v: "7 NOV. 2000", None, color=R.WHITE, y=560, dur=0.01, out_t=73.4)
    if 72.7 <= t < 73.6:
        R.stamp(c, "FERMETURE", 72.7, t, y=820, size=120)
    R.pill(c, "L'ACTION", 73.8, t, y=380, out_t=77.6)
    stock_drop(c, 74.0, t, out_t=77.6)
    # le twist
    R.big_number(c, 78.0, t, 1, lambda v: "LE PLUS FOU ?", None, color=R.YELLOW, y=680, dur=0.01, out_t=80.3)
    R.pill(c, "C'ÉTAIT UNE BONNE IDÉE", 80.6, t, y=420, color=R.GREEN, bg=(0, 0, 0, 180), out_t=81.6)
    R.pill(c, "2017 · CHEWY EST RACHETÉE", 82.0, t, y=420, color=R.YELLOW, out_t=87.2)
    R.big_number(c, 85.5, t, 3.35, lambda v: f"{v:.2f} Mds $".replace(".", ","), "le prix de Chewy",
                 color=R.GREEN, y=760, dur=0.9, out_t=87.2)
    # appel + nom
    if t >= 87.6:
        p = R.ease_out_back((t - 87.6) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(620 - s2.height / 2)))
        R.pill(c, "Tu commandes ses croquettes en ligne ?", 88.3, t, y=800, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 90.4:
        p = R.ease_out_back((t - 90.4) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(1000 - s2.height / 2)))
    R.arrow_down(c, 90.6, t, y=1480)
