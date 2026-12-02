import os
from PIL import Image, ImageDraw
import render_story as R

OUTPUT = "revers06_boo.mp4"
TOTAL = 88.6
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets") + "/"
W, H = R.W, R.H

# version B (--v2) : boîte titre blanche pendant les 3 premières secondes
TITLE = "Boo.com : 135 millions de dollars brûlés en 18 mois"

FIXES = [("dollars,", "dollars.", 0), ("dépensé", "Dépensés"), ("vêtements,", "vêtements…", 0),
         ("suédois", "Suédois"), ("BOU.com,", "Boo.com,"), ("BOU,", "Boo,"), ("BOU.com", "Boo.com"),
         ("concorde,", "Concorde,"), ("1999,", "1999 :", 0), ("A", "À"), ("ils", "il", 1),
         ("marchent", "marche"), ("qu'ils", "qu'il"), ("n'arrivent.", "n'arrive.")]

_G, _Rd, _Y = R.GREEN, R.RED, R.YELLOW
SUB_COLORS = {  # version B : mot-clé coloré selon le sens
    "dépensés": _Rd, "impossible": _Rd, "ambitieux": _G, "3d": _G, "concorde": _Y, "palaces": _Y,
    "publicité": _Y, "problème": _Rd, "lente": _Rd, "lourd": _Rd, "éternité": _Rd, "abandonnent": _Rd,
    "liquidation": _Rd, "revendu": _Rd, "normal": _G, "davance": _G, "abandonner": _Rd,
}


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


def word_pop(canvas, txt, t0, t, y, color=R.WHITE, out_t=None, size=120):
    spr = R.text_sprite(txt, R.F("Inter-Black.otf", size), color, stroke=10)
    if spr.width > 800:
        spr = spr.resize((800, int(spr.height * 800 / spr.width)), Image.LANCZOS)
    pop(canvas, spr, W / 2, y, t0, t, out_t)


def loading_bar(canvas, t0, t, y=760, out_t=None):
    """Barre de chargement qui rampe : 0 % -> 14 % en 2 s, puis presque plus rien."""
    if t < t0 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    dt = t - t0
    pct = 14 * R.ease_out(dt / 2.0) + 0.6 * max(0, dt - 2.0)
    d = ImageDraw.Draw(canvas)
    x0, x1 = 150, W - 150
    d.rounded_rectangle((x0 - 30, y - 150, x1 + 30, y + 130), radius=34, fill=(0, 0, 0, int(170 * fade)))
    s = R.text_sprite("CHARGEMENT…", R.F_SMALL, R.WHITE, stroke=5)
    canvas.alpha_composite(_alpha(s, fade), (int(W / 2 - s.width / 2), y - 125))
    d.rounded_rectangle((x0, y - 28, x1, y + 28), radius=28, outline=(255, 255, 255, int(220 * fade)), width=5)
    xe = x0 + 8 + (x1 - x0 - 16) * pct / 100
    d.rounded_rectangle((x0 + 8, y - 20, max(x0 + 30, xe), y + 20), radius=20, fill=R.YELLOW + (int(255 * fade),))
    n = R.text_sprite(f"{int(pct)} %", R.F_MED, R.YELLOW, stroke=6)
    canvas.alpha_composite(_alpha(n, fade), (int(W / 2 - n.width / 2), y + 40))


def bars(canvas, t, out_t=None):
    """135 M$ dépensés vs moins de 2 M$ à la revente."""
    if t < 67.4 or (out_t is not None and t > out_t + 0.3):
        return
    fade = _fade(t, out_t)
    d = ImageDraw.Draw(canvas)
    base = 1150
    for k, (val, col, lab, txt, start) in enumerate([(135, R.RED, "DÉPENSÉS", "135 M$", 67.4),
                                                     (2, R.YELLOW, "REVENTE", "< 2 M$", 69.4)]):
        if t < start:
            continue
        p = R.ease_out((t - start) / 0.8)
        x = W / 2 - 280 + k * 330
        h = max(10, val * 4.4 * p)
        d.rounded_rectangle((x, base - h, x + 230, base), radius=18, fill=col + (int(255 * fade),))
        num = R.text_sprite(txt, R.F_MED, R.WHITE, stroke=7)
        canvas.alpha_composite(_alpha(num, fade * R.clamp(p * 2)), (int(x + 115 - num.width / 2), int(base - h - 110)))
        lb = R.text_sprite(lab, R.F_SMALL, (230, 230, 235), stroke=5)
        canvas.alpha_composite(_alpha(lb, fade), (int(x + 115 - lb.width / 2), base + 12))


def img(name, **k):
    return lambda: R.ImageBG(A + name, **k)


BACKGROUNDS = {
    "fire": img("fire.jpg", pan=(0.6, 0.66), zoom=(1.0, 1.15), dark=0.3),
    "fire_close": img("fire.jpg", pan=(0.6, 0.64), zoom=(1.6, 1.8), dark=0.3, pan_y=0.72),
    "site": img("site.jpg", pan=(0.5, 0.5), zoom=(1.0, 1.15), dark=0.3),
    "loft": img("loft.jpg", pan=(0.55, 0.65), zoom=(1.0, 1.12), dark=0.3),
    "loft_pcs": img("loft.jpg", pan=(0.7, 0.8), zoom=(1.35, 1.5), dark=0.3, pan_y=0.5),
    "site_screen": img("site.jpg", pan=(0.5, 0.5), zoom=(1.5, 1.7), dark=0.2, pan_y=0.42),
    "site_jacket": img("site.jpg", pan=(0.43, 0.41), zoom=(2.0, 2.25), dark=0.15, pan_y=0.4),
    "site_miss": img("site.jpg", pan=(0.6, 0.62), zoom=(2.0, 2.25), dark=0.15, pan_y=0.42),
    "money": img("money.jpg", pan=(0.35, 0.6), zoom=(1.0, 1.25), dark=0.35),
    "money_close": img("money.jpg", pan=(0.55, 0.45), zoom=(1.6, 1.8), dark=0.35, pan_y=0.7),
    "jet": img("jet.jpg", pan=(0.25, 0.4), zoom=(1.05, 1.2), dark=0.2),
    "suite": img("suite.jpg", pan=(0.5, 0.6), zoom=(1.05, 1.2), dark=0.3),
    "site_warm": img("site.jpg", pan=(0.45, 0.55), zoom=(1.2, 1.3), dark=0.3),
    "site_gray": img("site.jpg", pan=(0.55, 0.5), zoom=(1.3, 1.45), dark=0.5, gray=0.85),
    "modem": img("modem.jpg", pan=(0.3, 0.45), zoom=(1.0, 1.12), dark=0.3),
    "modem_box": img("modem.jpg", pan=(0.2, 0.25), zoom=(1.8, 2.0), dark=0.25, pan_y=0.72),
    "modem_screen": img("modem.jpg", pan=(0.44, 0.44), zoom=(1.9, 2.1), dark=0.25, pan_y=0.32),
    "modem_boy": img("modem.jpg", pan=(0.82, 0.86), zoom=(1.3, 1.4), dark=0.3),
    "site_gray2": img("site.jpg", pan=(0.5, 0.5), zoom=(1.6, 1.8), dark=0.55, gray=0.95, pan_y=0.42),
    "empty": img("empty.jpg", pan=(0.4, 0.55), zoom=(1.0, 1.15), dark=0.35),
    "trading_red": img("trading.jpg", pan=(0.45, 0.55), zoom=(1.1, 1.3), dark=0.6, gray=0.95),
    "empty_rack": img("empty.jpg", pan=(0.18, 0.25), zoom=(1.3, 1.45), dark=0.4, gray=0.5),
    "empty_desk": img("empty.jpg", pan=(0.7, 0.62), zoom=(1.5, 1.65), dark=0.4, gray=0.5),
    "money_gray": img("money.jpg", pan=(0.6, 0.45), zoom=(1.3, 1.15), dark=0.55, gray=0.8),
    "phone_dark": img("phone.jpg", pan=(0.45, 0.52), zoom=(1.1, 1.2), dark=0.55),
    "phone": img("phone.jpg", pan=(0.5, 0.56), zoom=(1.0, 1.12), dark=0.25),
    "phone_close": img("phone.jpg", pan=(0.52, 0.53), zoom=(1.9, 2.1), dark=0.2, pan_y=0.48),
    "site_end": img("site.jpg", pan=(0.5, 0.5), zoom=(1.15, 1.3), dark=0.3, warm=0.3),
    "fire_end": img("fire.jpg", pan=(0.62, 0.7), zoom=(1.25, 1.35), dark=0.6),
}

SCENES = [
    (0.0, 2.2, "fire"),
    (2.2, 4.2, "fire_close"),
    (4.2, 8.3, "site"),
    (8.3, 10.7, "loft"),
    (10.7, 13.5, "loft_pcs"),
    (13.5, 16.2, "site_screen"),
    (16.2, 20.2, "site_jacket"),
    (20.2, 24.6, "site_miss"),
    (24.6, 27.6, "money"),
    (27.6, 30.8, "money_close"),
    (30.8, 32.7, "jet"),
    (32.7, 34.6, "suite"),
    (34.6, 38.5, "site_warm"),
    (38.5, 40.4, "site_gray"),
    (40.4, 45.1, "modem"),
    (45.1, 47.6, "modem_box"),
    (47.6, 50.2, "modem_screen"),
    (50.2, 52.8, "modem_boy"),
    (52.8, 55.5, "site_gray2"),
    (55.5, 58.3, "empty"),
    (58.3, 61.0, "trading_red"),
    (61.0, 64.5, "empty_rack"),
    (64.5, 66.7, "empty_desk"),
    (66.7, 71.3, "money_gray"),
    (71.3, 73.0, "phone_dark"),
    (73.0, 75.5, "phone"),
    (75.5, 78.3, "phone_close"),
    (78.3, 81.2, "site_end"),
    (81.2, 88.6, "fire_end"),
]

SFX = [("hit", 39.6), ("hit", 63.7)]


def overlays(c, t):
    v2 = R.STYLE2
    # accroche : 135 M$ (B : affiché plein dès la 1re image, sous la boîte titre)
    R.big_number(c, 0.0 if v2 else 0.1, t, 135, lambda v: f"{int(round(v))} M$", "brûlés", color=R.RED,
                 y=760 if v2 else 700, dur=0.01 if v2 else 0.8, out_t=2.1)
    R.big_number(c, 2.9, t, 18, lambda v: f"{int(round(v))} MOIS", None, color=R.YELLOW, y=760, dur=0.5,
                 out_t=4.1)
    R.pill(c, "UN SITE DE VÊTEMENTS", 4.6, t, y=420, out_t=6.0)
    word_pop(c, "IMPOSSIBLE À OUVRIR", 6.1, t, 760, color=R.RED, out_t=8.1, size=100)
    # le projet
    R.pin(c, 8.6, t, "LONDRES", "1999", y=720, out_t=10.6)
    R.pill(c, "2 JEUNES SUÉDOIS", 11.0, t, y=420, color=R.YELLOW, out_t=13.3)
    R.big_number(c, 12.3, t, 1, lambda v: "BOO.COM", None, color=R.WHITE, y=740, dur=0.01, out_t=13.3)
    R.pill(c, "LE PLUS AMBITIEUX DE LA PLANÈTE", 13.8, t, y=420, color=R.GREEN, out_t=16.0)
    word_pop(c, "7 LANGUES", 16.4, t, 620, out_t=20.0, size=100)
    word_pop(c, "18 MONNAIES", 17.2, t, 760, color=R.YELLOW, out_t=20.0, size=100)
    word_pop(c, "VÊTEMENTS EN 3D", 19.3, t, 900, color=R.GREEN, out_t=20.0, size=100)
    R.pill(c, "MISS BOO · ASSISTANTE VIRTUELLE", 21.9, t, y=420, color=R.YELLOW, out_t=24.4)
    # les dépenses
    R.pill(c, "AVANT LA 1re VENTE", 24.8, t, y=420, out_t=27.4)
    R.big_number(c, 28.1, t, 25, lambda v: f"{int(round(v))} M$", "en publicité", color=R.RED, y=720,
                 dur=0.7, out_t=30.6)
    word_pop(c, "CONCORDE", 31.9, t, 700, color=R.YELLOW, out_t=32.6)
    word_pop(c, "PALACES", 33.4, t, 700, color=R.YELLOW, out_t=34.4)
    # l'ouverture
    R.pill(c, "NOVEMBRE 1999", 34.9, t, y=420, color=R.YELLOW, out_t=38.3)
    R.big_number(c, 37.4, t, 1, lambda v: "EN LIGNE", None, color=R.GREEN, y=740, dur=0.01, out_t=38.3)
    if 39.6 <= t < 40.4:
        R.stamp(c, "PROBLÈME", 39.6, t, y=820, size=120)
    # la chute
    R.pill(c, "INTERNET = LA LIGNE DU TÉLÉPHONE", 41.0, t, y=420, out_t=44.9)
    word_pop(c, "LENTE", 45.8, t, 640, color=R.RED, out_t=47.4)
    word_pop(c, "TRÈS LENTE", 46.7, t, 800, color=R.RED, out_t=47.4)
    R.pill(c, "UN SITE TRÈS LOURD", 48.0, t, y=420, color=R.RED, out_t=50.0)
    loading_bar(c, 50.4, t, y=760, out_t=52.6)
    word_pop(c, "SUR MAC :", 53.1, t, 640, out_t=55.3, size=100)
    word_pop(c, "NE MARCHE PAS", 54.2, t, 790, color=R.RED, out_t=55.3, size=100)
    R.pill(c, "LES CLIENTS ABANDONNENT", 55.9, t, y=420, color=R.RED, out_t=58.1)
    R.pill(c, "L'ARGENT PART PLUS VITE QU'IL N'ARRIVE", 58.5, t, y=420, out_t=60.8)
    R.falling_chart(c, 58.7, t, y=780, out_t=60.8)
    R.pill(c, "18 MAI 2000", 61.3, t, y=420, color=R.YELLOW, out_t=64.3)
    if 63.7 <= t < 64.5:
        R.stamp(c, "LIQUIDATION", 63.7, t, y=820, size=100)
    R.big_number(c, 64.7, t, 6, lambda v: f"{int(round(v))} MOIS", "après l'ouverture", color=R.RED, y=720,
                 dur=0.5, out_t=66.5)
    # la revente
    R.pill(c, "CE QUI RESTE EST REVENDU", 67.0, t, y=330, out_t=71.1)
    bars(c, t, out_t=71.1)
    # retournement
    word_pop(c, "LE PLUS FOU ?", 71.5, t, 760, color=R.YELLOW, out_t=72.9, size=110)
    R.pill(c, "AUJOURD'HUI", 73.3, t, y=420, color=R.YELLOW, out_t=78.1)
    R.big_number(c, 75.7, t, 1, lambda v: "360°", "photos qui tournent", color=R.YELLOW, y=700, dur=0.01,
                 out_t=77.1)
    word_pop(c, "NORMAL", 77.3, t, 760, color=R.GREEN, out_t=78.1)
    R.big_number(c, 79.6, t, 20, lambda v: f"{int(round(v))} ANS", "d'avance", color=R.GREEN, y=720, dur=0.6,
                 out_t=81.0)
    # appel + nom + flèche abonnement
    if t >= 81.4:
        p = R.ease_out_back((t - 81.4) / 0.4)
        spr = R.text_sprite("Et toi ?", R.F_BIG, R.YELLOW, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(560 - s2.height / 2)))
        R.pill(c, "Tu attends combien de temps ?", 82.1, t, y=740, color=R.WHITE, bg=(0, 0, 0, 170))
    if t >= 85.1:
        p = R.ease_out_back((t - 85.1) / 0.4)
        spr = R.text_sprite("REVERS", R.F("Inter-Black.otf", 120), R.WHITE, stroke=10)
        s2 = spr.resize((max(1, int(spr.width * p)), max(1, int(spr.height * p))))
        c.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(940 - s2.height / 2)))
    R.arrow_follow(c, 85.3, t)
